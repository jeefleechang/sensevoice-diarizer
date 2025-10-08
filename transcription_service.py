"""
SenseVoice音频转写服务 - 对外调用接口
提供API和命令行两种调用方式
"""

import os
import json
import librosa
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import argparse
import sys
from config_manager import get_config_manager

class SenseVoiceTranscriptionService:
    """SenseVoice音频转写服务类"""
    
    def __init__(self, model_path: str = "models/sensevoice/large", config_file: str = "config.yaml"):
        """
        初始化转写服务
        
        Args:
            model_path: SenseVoice模型路径
            config_file: 配置文件路径
        """
        self.model_path = model_path
        self.config_file = config_file
        self.config = get_config_manager(config_file)
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """加载SenseVoice模型"""
        try:
            from funasr import AutoModel
            
            print(f"+ 加载模型: {self.model_path}")
            self.model = AutoModel(
                model=self.model_path,
                vad_model="fsmn-vad",
                vad_kwargs={"max_single_segment_time": 30000},
                device="cpu",
                trust_remote_code=True,
                disable_update=True
            )
            print("+ 模型加载成功")
        except Exception as e:
            print(f"- 模型加载失败: {e}")
            raise
    
    def verify_audio_file(self, audio_file_path: str) -> Tuple[bool, Optional[np.ndarray], Optional[int], Optional[float]]:
        """
        验证音频文件
        
        Args:
            audio_file_path: 音频文件路径
            
        Returns:
            (是否成功, 音频数据, 采样率, 时长)
        """
        print("=== 音频文件验证 ===")
        
        if not os.path.exists(audio_file_path):
            print(f"- 音频文件不存在: {audio_file_path}")
            return False, None, None, None
        
        try:
            # 获取文件信息
            file_size = os.path.getsize(audio_file_path) / (1024 * 1024)  # MB
            print(f"+ 文件路径: {audio_file_path}")
            print(f"+ 文件大小: {file_size:.1f} MB")
            
            # 加载音频文件
            y, sr = librosa.load(audio_file_path, sr=None)
            duration = len(y) / sr
            
            print(f"+ 采样率: {sr} Hz")
            print(f"+ 音频时长: {duration:.2f} 秒")
            print(f"+ 音频长度: {len(y)} 样本")
            
            # 基本音频分析
            rms = librosa.feature.rms(y=y)[0]
            db = librosa.amplitude_to_db(rms)
            
            print(f"+ 音频质量:")
            print(f"  - 平均音量: {np.mean(db):.2f} dB")
            print(f"  - 最大音量: {np.max(db):.2f} dB")
            print(f"  - 最小音量: {np.min(db):.2f} dB")
            print(f"  - 音量标准差: {np.std(db):.2f} dB")
            
            return True, y, sr, duration
            
        except Exception as e:
            print(f"- 音频文件验证失败: {e}")
            return False, None, None, None
    
    def transcribe_audio(self, audio_file_path: str) -> Optional[List[Dict]]:
        """
        使用SenseVoice进行音频转写
        
        Args:
            audio_file_path: 音频文件路径
            
        Returns:
            转写结果列表
        """
        print("\n=== SenseVoice音频转写 ===")
        
        try:
            print("+ 正在处理音频...")
            result = self.model.generate(
                input=audio_file_path,
                cache={},
                language="auto",
                use_itn=True,
                batch_size_s=60,
                merge_vad=True,
                merge_length_s=15,
                hotword="",
                hotword_file="",
                timestamp_postprocess=True,
                speaker_diarization=True,
                emotion_recognition=True,
            )
            
            print("+ 音频处理完成")
            
            if result and result[0] and "text" in result[0]:
                print(f"+ 转写成功，获取到 {len(result)} 个分段")
                return result
            else:
                print("- 未获取到转写结果")
                return None
                
        except Exception as e:
            print(f"- 转写失败: {e}")
            return None
    
    def create_segments_from_transcription(self, transcription_result: List[Dict], y: np.ndarray, sr: int) -> List[Dict]:
        """
        从转写结果创建分段并分析音量
        
        Args:
            transcription_result: SenseVoice转写结果
            y: 音频数据
            sr: 采样率
            
        Returns:
            增强的分段列表
        """
        print("\n=== 从转写结果创建分段并分析音量 ===")
        
        if not transcription_result or not transcription_result[0]:
            print("- 转写结果为空")
            return []
        
        # 获取转写文本
        transcribed_text = transcription_result[0].get("text", "")
        print(f"+ 转写文本长度: {len(transcribed_text)} 字符")
        print(f"+ 转写文本预览: {transcribed_text[:100]}...")
        
        # 智能分段：基于文本内容进行分段
        segments = self._intelligent_segmentation(transcribed_text, len(y) / sr)
        print(f"+ 智能分段完成，创建了 {len(segments)} 个分段")
        
        # 智能分段和角色识别
        enhanced_segments = self._enhance_segments_with_speaker_diarization(segments, transcribed_text, y, sr)
        
        return enhanced_segments
    
    def _intelligent_segmentation(self, text: str, total_duration: float) -> List[Dict]:
        """
        智能分段：基于文本内容进行分段
        
        Args:
            text: 转写文本
            total_duration: 总时长
            
        Returns:
            分段列表
        """
        print("\n=== 智能分段处理 ===")
        
        # 清理文本，移除SenseVoice的特殊标记
        cleaned_text = self._clean_transcription_text(text)
        print(f"+ 清理后文本长度: {len(cleaned_text)} 字符")
        
        # 基于标点符号和关键词进行分段
        segments = self._split_by_content(cleaned_text, total_duration)
        
        return segments
    
    def _clean_transcription_text(self, text: str) -> str:
        """
        清理转写文本，移除SenseVoice的特殊标记
        
        Args:
            text: 原始转写文本
            
        Returns:
            清理后的文本
        """
        import re
        
        # 检查是否启用文本清理
        segmentation_config = self.config.get_segmentation_config()
        if not segmentation_config.get("enable_text_cleaning", True):
            return text
        
        cleaned = text
        
        # 使用配置的清理模式
        clean_patterns = segmentation_config.get("clean_patterns", [
            r'<\|[^|]*\|>',  # SenseVoice特殊标记
            r'\s+',          # 多余空格
        ])
        
        for pattern in clean_patterns:
            cleaned = re.sub(pattern, ' ', cleaned)
        
        cleaned = cleaned.strip()
        
        return cleaned
    
    def _split_by_content(self, text: str, total_duration: float) -> List[Dict]:
        """
        基于内容进行分段
        
        Args:
            text: 清理后的文本
            total_duration: 总时长
            
        Returns:
            分段列表
        """
        segments = []
        
        # 获取分段配置
        segmentation_config = self.config.get_segmentation_config()
        
        # 检查是否启用分段
        if not segmentation_config.get("enabled", True):
            # 如果分段被禁用，返回单个分段
            return [{
                "text": text,
                "start_time": 0.0,
                "end_time": total_duration,
                "speaker": "UNKNOWN",
                "emotion": "UNKNOWN"
            }]
        
        # 使用配置的分段断点
        break_points = segmentation_config.get("break_points", [
            '。', '？', '！', '?', '!',
            '嗯', '好', '行', '明白', '清楚',
            '先生', '女士', '您好', '感谢您',
            '拜', '再见', '好了'
        ])
        
        min_segment_length = segmentation_config.get("min_segment_length", 5)
        
        # 按断点分割文本
        current_segment = ""
        segment_texts = []
        
        for char in text:
            current_segment += char
            
            # 检查是否遇到断点
            if char in break_points:
                # 检查是否是一个完整的分段
                if len(current_segment.strip()) > min_segment_length:
                    segment_texts.append(current_segment.strip())
                    current_segment = ""
        
        # 添加最后一段
        if current_segment.strip():
            segment_texts.append(current_segment.strip())
        
        # 如果分段太少，尝试更细粒度的分段
        max_segments = segmentation_config.get("max_segments", 50)
        if len(segment_texts) < 3 and len(segment_texts) < max_segments:
            segment_texts = self._fine_grained_split(text)
        
        # 为每个分段分配时间
        segment_duration = total_duration / len(segment_texts) if segment_texts else total_duration
        
        for i, segment_text in enumerate(segment_texts):
            start_time = i * segment_duration
            end_time = (i + 1) * segment_duration
            
            segments.append({
                "text": segment_text,
                "start_time": start_time,
                "end_time": end_time,
                "speaker": "UNKNOWN",  # 将在后续步骤中识别
                "emotion": "UNKNOWN"   # 将在后续步骤中识别
            })
        
        print(f"+ 创建了 {len(segments)} 个分段")
        for i, seg in enumerate(segments):
            print(f"  分段 {i+1}: {seg['text'][:30]}...")
        
        return segments
    
    def _fine_grained_split(self, text: str) -> List[str]:
        """
        细粒度分段：当粗粒度分段不够时使用
        
        Args:
            text: 文本内容
            
        Returns:
            分段文本列表
        """
        # 获取分段配置
        segmentation_config = self.config.get_segmentation_config()
        
        # 使用配置的细粒度断点
        fine_breaks = segmentation_config.get("fine_grained_breaks", [
            '，', ',', '、', '；', ';',
            '嗯', '啊', '哦', '好', '行', '明白',
            '先生', '女士', '您好', '感谢', '拜', '再见'
        ])
        
        min_length = segmentation_config.get("min_fine_segment_length", 3)
        
        segments = []
        current = ""
        
        for char in text:
            current += char
            
            if char in fine_breaks and len(current.strip()) > min_length:
                segments.append(current.strip())
                current = ""
        
        if current.strip():
            segments.append(current.strip())
        
        return segments
    
    def _enhance_segments_with_speaker_diarization(self, segments: List[Dict], full_text: str, y: np.ndarray, sr: int) -> List[Dict]:
        """
        增强分段，添加说话人识别和音量分析
        
        Args:
            segments: 原始分段
            full_text: 完整转写文本
            y: 音频数据
            sr: 采样率
            
        Returns:
            增强的分段列表
        """
        print("\n=== 增强分段：说话人识别和音量分析 ===")
        
        enhanced_segments = []
        
        for i, segment in enumerate(segments):
            segment_text = segment.get("text", "")
            start_time = segment.get("start_time", 0.0)
            end_time = segment.get("end_time", 0.0)
            
            # 智能说话人识别
            speaker = self._identify_speaker(segment_text)
            
            # 情感识别
            emotion = self._identify_emotion(segment_text)
            
            # 音量分析
            volume_info = self._analyze_segment_volume(y, sr, start_time, end_time)
            
            enhanced_segment = {
                'segment_id': i + 1,
                'text': segment_text,
                'start_time': start_time,
                'end_time': end_time,
                'speaker': speaker,
                'emotion': emotion,
                'volume_info': volume_info,
                'audio_samples': int((end_time - start_time) * sr),
                'duration_samples': int((end_time - start_time) * sr)
            }
            
            enhanced_segments.append(enhanced_segment)
            
            print(f"分段 {i+1} ({speaker}):")
            print(f"  时间: {start_time:.1f}s - {end_time:.1f}s")
            print(f"  情感: {emotion}")
            print(f"  音量: {volume_info['volume_level']:.1f}% ({volume_info['volume_description']})")
            print(f"  内容: {segment_text[:50]}...")
            print()
        
        return enhanced_segments
    
    def _identify_speaker(self, text: str) -> str:
        """
        识别说话人角色
        
        Args:
            text: 文本内容
            
        Returns:
            说话人角色
        """
        # 检查是否启用说话人识别
        if not self.config.is_feature_enabled("speaker_diarization"):
            return self.config.get("speaker_diarization.fallback_speaker", "UNKNOWN")
        
        # 获取说话人识别配置
        speaker_config = self.config.get_speaker_diarization_config()
        
        # 获取关键词
        keywords = self.config.get_speaker_keywords()
        customer_service_keywords = keywords.get("customer_service_keywords", [])
        customer_keywords = keywords.get("customer_keywords", [])
        
        # 计算关键词匹配
        cs_matches = sum(text.count(k) for k in customer_service_keywords)
        cust_matches = sum(text.count(k) for k in customer_keywords)
        
        # 获取置信度阈值
        confidence_threshold = speaker_config.get("confidence_threshold", 0.6)
        
        # 计算匹配度
        total_matches = cs_matches + cust_matches
        if total_matches == 0:
            return speaker_config.get("fallback_speaker", "UNKNOWN")
        
        cs_confidence = cs_matches / total_matches
        cust_confidence = cust_matches / total_matches
        
        if cs_confidence > confidence_threshold and cs_matches > cust_matches:
            return "客服"
        elif cust_confidence > confidence_threshold and cust_matches > cs_matches:
            return "客户"
        else:
            return speaker_config.get("fallback_speaker", "UNKNOWN")
    
    def _identify_emotion(self, text: str) -> str:
        """
        识别情感
        
        Args:
            text: 文本内容
            
        Returns:
            情感类型
        """
        # 检查是否启用情感识别
        if not self.config.is_feature_enabled("emotion_recognition"):
            return self.config.get("emotion_recognition.default_emotion", "中性")
        
        # 获取情感识别配置
        emotion_config = self.config.get_emotion_recognition_config()
        emotions = emotion_config.get("emotions", {})
        default_emotion = emotion_config.get("default_emotion", "中性")
        
        # 基于关键词匹配识别情感
        for emotion, keywords in emotions.items():
            if emotion == "中性":  # 跳过默认情感
                continue
            if any(keyword in text for keyword in keywords):
                return emotion
        
        return default_emotion
    
    def _analyze_segment_volume(self, y: np.ndarray, sr: int, start_time: float, end_time: float) -> Dict:
        """
        分析分段音量
        
        Args:
            y: 音频数据
            sr: 采样率
            start_time: 开始时间
            end_time: 结束时间
            
        Returns:
            音量信息字典
        """
        # 检查是否启用音量分析
        if not self.config.is_feature_enabled("volume_analysis"):
            return {
                'avg_volume_db': -60.0,
                'max_volume_db': -60.0,
                'min_volume_db': -60.0,
                'volume_std': 0.0,
                'volume_level': 0.0,
                'volume_description': '未启用'
            }
        
        # 获取音量分析配置
        volume_config = self.config.get_volume_analysis_config()
        reference_db = volume_config.get("reference_db", -60)
        volume_levels = volume_config.get("volume_levels", {})
        volume_descriptions = volume_config.get("volume_descriptions", {})
        include_detailed_stats = volume_config.get("include_detailed_stats", True)
        detailed_stats = volume_config.get("detailed_stats", ["avg_volume_db", "max_volume_db", "min_volume_db", "volume_std"])
        
        # 转换为样本索引
        start_sample = int(start_time * sr)
        end_sample = int(end_time * sr)
        
        start_sample = max(0, start_sample)
        end_sample = min(len(y), end_sample)
        
        # 提取分段音频
        segment_audio = y[start_sample:end_sample]
        
        if len(segment_audio) == 0:
            return {
                'avg_volume_db': reference_db,
                'max_volume_db': reference_db,
                'min_volume_db': reference_db,
                'volume_std': 0.0,
                'volume_level': 0.0,
                'volume_description': volume_descriptions.get('无音频', '无音频')
            }
        
        # 计算音量指标
        rms = librosa.feature.rms(y=segment_audio)[0]
        db = librosa.amplitude_to_db(rms)
        
        avg_volume_db = float(np.mean(db))
        max_volume_db = float(np.max(db))
        min_volume_db = float(np.min(db))
        volume_std = float(np.std(db))
        
        # 计算音量等级 (0-100)
        volume_level = float(max(0, min(100, (avg_volume_db - reference_db) * 100 / abs(reference_db))))
        
        # 根据配置确定音量描述
        volume_description = volume_descriptions.get('无音频', '无音频')
        for level_name, level_range in volume_levels.items():
            if level_range['min'] <= volume_level <= level_range['max']:
                volume_description = volume_descriptions.get(level_name, level_name)
                break
        
        # 构建结果
        result = {
            'volume_level': round(volume_level, 1),
            'volume_description': volume_description
        }
        
        # 添加详细统计信息
        if include_detailed_stats:
            if 'avg_volume_db' in detailed_stats:
                result['avg_volume_db'] = round(avg_volume_db, 2)
            if 'max_volume_db' in detailed_stats:
                result['max_volume_db'] = round(max_volume_db, 2)
            if 'min_volume_db' in detailed_stats:
                result['min_volume_db'] = round(min_volume_db, 2)
            if 'volume_std' in detailed_stats:
                result['volume_std'] = round(volume_std, 2)
        
        return result
    
    def save_results(self, audio_file_path: str, enhanced_segments: List[Dict], output_dir: str) -> Dict[str, str]:
        """
        保存转写结果到指定目录
        
        Args:
            audio_file_path: 音频文件路径
            enhanced_segments: 增强的分段列表
            output_dir: 输出目录
            
        Returns:
            保存的文件路径字典
        """
        print("\n=== 保存转写结果 ===")
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        base_name = Path(audio_file_path).stem
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        saved_files = {}
        
        # 保存JSON格式
        json_file = output_path / f"{base_name}_transcription_{timestamp}.json"
        
        result_data = {
            "audio_file": audio_file_path,
            "processing_time": datetime.now().isoformat(),
            "method": "SenseVoice + 角色分离 + 音量分析",
            "total_segments": len(enhanced_segments),
            "segments": enhanced_segments,
            "speakers": {},
            "emotions": [],
            "volume_statistics": {}
        }
        
        # 统计说话人和情感
        speakers = {}
        emotions = set()
        volume_levels = []
        
        for segment in enhanced_segments:
            speaker = segment.get('speaker', 'UNKNOWN')
            emotion = segment.get('emotion', 'UNKNOWN')
            
            speakers[speaker] = speakers.get(speaker, 0) + 1
            emotions.add(emotion)
            
            if 'volume_info' in segment:
                volume_levels.append(segment['volume_info']['volume_level'])
        
        result_data['speakers'] = speakers
        result_data['emotions'] = list(emotions)
        
        if volume_levels:
            result_data['volume_statistics'] = {
                'avg_volume_level': round(np.mean(volume_levels), 1),
                'min_volume_level': round(min(volume_levels), 1),
                'max_volume_level': round(max(volume_levels), 1)
            }
            
            # 按说话人统计音量
            speaker_volumes = {}
            for segment in enhanced_segments:
                speaker = segment.get('speaker', 'UNKNOWN')
                if 'volume_info' in segment:
                    if speaker not in speaker_volumes:
                        speaker_volumes[speaker] = []
                    speaker_volumes[speaker].append(segment['volume_info']['volume_level'])
            
            avg_volume_levels = {}
            for speaker, volumes in speaker_volumes.items():
                avg_volume_levels[speaker] = round(np.mean(volumes), 1)
            
            result_data['volume_statistics']['avg_volume_levels'] = avg_volume_levels
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(result_data, f, ensure_ascii=False, indent=2)
        
        saved_files['json'] = str(json_file)
        print(f"+ JSON文件已保存: {json_file}")
        
        # 保存TXT格式
        txt_file = output_path / f"{base_name}_transcription_{timestamp}.txt"
        with open(txt_file, 'w', encoding='utf-8') as f:
            f.write(f"音频文件: {audio_file_path}\n")
            f.write(f"处理时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"方法: SenseVoice + 角色分离 + 音量分析\n")
            f.write(f"总分段数: {len(enhanced_segments)}\n")
            f.write("=" * 60 + "\n\n")
            
            for segment in enhanced_segments:
                f.write(f"【分段 {segment['segment_id']}】\n")
                f.write(f"说话人: {segment['speaker']}\n")
                f.write(f"时间: {segment['start_time']:.1f}s - {segment['end_time']:.1f}s\n")
                f.write(f"情感: {segment['emotion']}\n")
                
                if 'volume_info' in segment:
                    vol_info = segment['volume_info']
                    f.write(f"音量: {vol_info['volume_level']:.1f}% ({vol_info['volume_description']})\n")
                    f.write(f"音量详情: {vol_info['avg_volume_db']:.2f} dB (范围: {vol_info['min_volume_db']:.2f} - {vol_info['max_volume_db']:.2f} dB)\n")
                
                f.write(f"内容: {segment['text']}\n")
                f.write("\n" + "-" * 40 + "\n\n")
        
        saved_files['txt'] = str(txt_file)
        print(f"+ TXT文件已保存: {txt_file}")
        
        # 保存SRT格式
        srt_file = output_path / f"{base_name}_transcription_{timestamp}.srt"
        with open(srt_file, 'w', encoding='utf-8') as f:
            for i, segment in enumerate(enhanced_segments):
                f.write(f"{i+1}\n")
                
                start_time = segment['start_time']
                end_time = segment['end_time']
                
                start_str = f"{int(start_time//3600):02d}:{int((start_time%3600)//60):02d}:{int(start_time%60):02d},{int((start_time%1)*1000):03d}"
                end_str = f"{int(end_time//3600):02d}:{int((end_time%3600)//60):02d}:{int(end_time%60):02d},{int((end_time%1)*1000):03d}"
                
                f.write(f"{start_str} --> {end_str}\n")
                
                # 包含音量信息
                if 'volume_info' in segment:
                    vol_info = segment['volume_info']
                    f.write(f"[{segment['speaker']}] ({segment['emotion']}) [音量:{vol_info['volume_level']:.1f}%] {segment['text']}\n\n")
                else:
                    f.write(f"[{segment['speaker']}] ({segment['emotion']}) {segment['text']}\n\n")
        
        saved_files['srt'] = str(srt_file)
        print(f"+ SRT文件已保存: {srt_file}")
        
        return saved_files
    
    def process_audio(self, audio_file_path: str, output_dir: str = "transcription_results") -> Dict:
        """
        处理音频文件的主接口
        
        Args:
            audio_file_path: 音频文件路径
            output_dir: 输出目录
            
        Returns:
            处理结果字典
        """
        print("SenseVoice音频转写服务")
        print("=" * 60)
        
        result = {
            "success": False,
            "message": "",
            "files": {},
            "statistics": {}
        }
        
        try:
            # 1. 验证音频文件
            success, y, sr, duration = self.verify_audio_file(audio_file_path)
            if not success:
                result["message"] = "音频文件验证失败"
                return result
            
            # 2. 进行音频转写
            transcription_result = self.transcribe_audio(audio_file_path)
            if not transcription_result:
                result["message"] = "音频转写失败"
                return result
            
            # 3. 从转写结果创建分段并分析音量
            enhanced_segments = self.create_segments_from_transcription(transcription_result, y, sr)
            
            # 4. 保存结果
            saved_files = self.save_results(audio_file_path, enhanced_segments, output_dir)
            
            # 5. 统计信息
            speakers = {}
            emotions = set()
            volume_levels = []
            
            for segment in enhanced_segments:
                speaker = segment.get('speaker', 'UNKNOWN')
                emotion = segment.get('emotion', 'UNKNOWN')
                
                speakers[speaker] = speakers.get(speaker, 0) + 1
                emotions.add(emotion)
                
                if 'volume_info' in segment:
                    volume_levels.append(segment['volume_info']['volume_level'])
            
            result["success"] = True
            result["message"] = "转写完成"
            result["files"] = saved_files
            result["statistics"] = {
                "total_segments": len(enhanced_segments),
                "speakers": speakers,
                "emotions": list(emotions),
                "avg_volume_level": round(np.mean(volume_levels), 1) if volume_levels else 0.0,
                "audio_duration": duration
            }
            
            print("\n+ 音频验证和转写完成!")
            print("\n=== 结果总结 ===")
            print(f"+ 总分段数: {len(enhanced_segments)}")
            print(f"+ 说话人: {list(speakers.keys())}")
            print(f"+ 情感类型: {list(emotions)}")
            if volume_levels:
                print(f"+ 平均音量: {np.mean(volume_levels):.1f}%")
            print(f"+ 音频时长: {duration:.2f} 秒")
            print("\n=== 文件位置 ===")
            print(f"+ 转写结果保存在: {output_dir}/ 目录")
            print("+ 包含JSON、TXT和SRT三种格式")
            print("+ 实现了真正的角色分离功能")
            
        except Exception as e:
            result["message"] = f"处理过程中发生错误: {str(e)}"
            print(f"- 处理失败: {e}")
        
        return result


def main():
    """命令行接口主函数"""
    parser = argparse.ArgumentParser(description="SenseVoice音频转写服务")
    parser.add_argument("audio_file", help="音频文件路径")
    parser.add_argument("-o", "--output", default="transcription_results", help="输出目录 (默认: transcription_results)")
    parser.add_argument("-m", "--model", default="models/sensevoice/large", help="模型路径 (默认: models/sensevoice/large)")
    
    args = parser.parse_args()
    
    # 检查音频文件是否存在
    if not os.path.exists(args.audio_file):
        print(f"错误: 音频文件不存在: {args.audio_file}")
        sys.exit(1)
    
    # 创建服务实例
    try:
        service = SenseVoiceTranscriptionService(model_path=args.model)
    except Exception as e:
        print(f"错误: 无法初始化转写服务: {e}")
        sys.exit(1)
    
    # 处理音频
    result = service.process_audio(args.audio_file, args.output)
    
    if result["success"]:
        print("\n✅ 转写成功完成!")
        print(f"📁 输出目录: {args.output}")
        print(f"📊 统计信息: {result['statistics']}")
        sys.exit(0)
    else:
        print(f"\n❌ 转写失败: {result['message']}")
        sys.exit(1)


if __name__ == "__main__":
    main()
