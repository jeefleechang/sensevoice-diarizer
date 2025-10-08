#!/usr/bin/env python3
"""
改进的高级说话人分离服务
修复转写文本分配问题
"""

import os
import json
import numpy as np
import librosa
import soundfile as sf
from typing import List, Dict, Tuple, Optional, Union
import torch
import torchaudio
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

try:
    from modelscope import AutoModel, AutoTokenizer
    from modelscope.pipelines import pipeline
    from modelscope.utils.constant import Tasks
    MODEL_SCOPE_AVAILABLE = True
except ImportError:
    MODEL_SCOPE_AVAILABLE = False
    print("警告: ModelScope 未安装，将使用备用方案")

try:
    from funasr import AutoModel as FunASRAutoModel
    from funasr.utils.postprocess_utils import rich_transcription_postprocess
    FUNASR_AVAILABLE = True
except ImportError:
    FUNASR_AVAILABLE = False
    print("警告: FunASR 未安装，将使用备用方案")

try:
    import pyannote.audio
    from pyannote.audio import Pipeline
    PYANNOTE_AVAILABLE = True
except ImportError:
    PYANNOTE_AVAILABLE = False
    print("警告: pyannote.audio 未安装，将使用备用方案")


class ImprovedAdvancedSpeakerDiarizationService:
    """改进的高级说话人分离服务"""
    
    def __init__(self, config: Dict = None):
        """
        初始化改进的高级说话人分离服务
        
        Args:
            config: 配置字典
        """
        self.config = config or {}
        self.vad_model = None
        self.diarization_model = None
        self.sensevoice_model = None
        
        # 说话人分离方法配置
        self.diarization_method = self.config.get("diarization_method", "cam_plus")
        self.device = self.config.get("device", "cpu")
        
        # 模型路径配置
        self.model_paths = {
            "vad": self.config.get("vad_model_path", "models/vad"),
            "diarization": self.config.get("diarization_model_path", "models/diarization"),
            "sensevoice": self.config.get("sensevoice_model_path", "models/sensevoice/large")
        }
        
        print(f"+ 初始化改进的高级说话人分离服务")
        print(f"  分离方法: {self.diarization_method}")
        print(f"  设备: {self.device}")
        
    def load_models(self):
        """加载所有必要的模型"""
        print("\n=== 加载模型 ===")
        
        # 1. 加载VAD模型
        self._load_vad_model()
        
        # 2. 加载说话人分离模型
        self._load_diarization_model()
        
        # 3. 加载SenseVoice模型
        self._load_sensevoice_model()
        
        print("+ 所有模型加载完成")
    
    def _load_vad_model(self):
        """加载VAD模型"""
        print("+ 加载VAD模型...")
        
        try:
            if MODEL_SCOPE_AVAILABLE:
                # 使用ModelScope的VAD模型
                self.vad_model = pipeline(
                    task=Tasks.voice_activity_detection,
                    model='damo/speech_fsmn_vad_zh-cn-16k-common-pytorch',
                    device=self.device
                )
                print("  + VAD模型加载成功 (ModelScope)")
            else:
                # 使用FunASR的VAD模型
                if FUNASR_AVAILABLE:
                    self.vad_model = FunASRAutoModel(
                        model="fsmn-vad",
                        device=self.device
                    )
                    print("  + VAD模型加载成功 (FunASR)")
                else:
                    print("  - VAD模型加载失败，将使用简单VAD")
                    self.vad_model = None
        except Exception as e:
            print(f"  - VAD模型加载失败: {e}")
            self.vad_model = None
    
    def _load_diarization_model(self):
        """加载说话人分离模型"""
        print("+ 加载说话人分离模型...")
        
        try:
            if self.diarization_method == "cam_plus":
                self._load_cam_plus_model()
            elif self.diarization_method == "3d_speaker":
                self._load_3d_speaker_model()
            elif self.diarization_method == "pyannote":
                self._load_pyannote_model()
            else:
                print(f"  - 不支持的分离方法: {self.diarization_method}")
                self.diarization_model = None
        except Exception as e:
            print(f"  - 说话人分离模型加载失败: {e}")
            self.diarization_model = None
    
    def _load_cam_plus_model(self):
        """加载CAM++模型"""
        try:
            if MODEL_SCOPE_AVAILABLE:
                # 使用ModelScope的CAM++模型
                self.diarization_model = pipeline(
                    task=Tasks.speaker_diarization,
                    model='damo/speech_campplus_speaker-diarization_common',
                    device=self.device
                )
                print("  + CAM++模型加载成功")
            else:
                print("  - CAM++模型加载失败: ModelScope未安装")
                self.diarization_model = None
        except Exception as e:
            print(f"  - CAM++模型加载失败: {e}")
            self.diarization_model = None
    
    def _load_3d_speaker_model(self):
        """加载3D-Speaker模型"""
        try:
            if MODEL_SCOPE_AVAILABLE:
                # 使用ModelScope的3D-Speaker模型
                self.diarization_model = pipeline(
                    task=Tasks.speaker_diarization,
                    model='damo/speech_3dspeaker_speaker-diarization_common',
                    device=self.device
                )
                print("  + 3D-Speaker模型加载成功")
            else:
                print("  - 3D-Speaker模型加载失败: ModelScope未安装")
                self.diarization_model = None
        except Exception as e:
            print(f"  - 3D-Speaker模型加载失败: {e}")
            self.diarization_model = None
    
    def _load_pyannote_model(self):
        """加载pyannote模型"""
        try:
            if PYANNOTE_AVAILABLE:
                # 使用pyannote的预训练模型
                self.diarization_model = Pipeline.from_pretrained(
                    "pyannote/speaker-diarization-3.1",
                    use_auth_token=True
                )
                print("  + pyannote模型加载成功")
            else:
                print("  - pyannote模型加载失败: pyannote.audio未安装")
                self.diarization_model = None
        except Exception as e:
            print(f"  - pyannote模型加载失败: {e}")
            self.diarization_model = None
    
    def _load_sensevoice_model(self):
        """加载SenseVoice模型"""
        print("+ 加载SenseVoice模型...")
        
        try:
            if FUNASR_AVAILABLE:
                self.sensevoice_model = FunASRAutoModel(
                    model=self.model_paths["sensevoice"],
                    device=self.device,
                    trust_remote_code=True,
                    disable_update=True
                )
                print("  + SenseVoice模型加载成功")
            else:
                print("  - SenseVoice模型加载失败: FunASR未安装")
                self.sensevoice_model = None
        except Exception as e:
            print(f"  - SenseVoice模型加载失败: {e}")
            self.sensevoice_model = None
    
    def process_audio(self, audio_path: str) -> Dict:
        """
        处理音频文件，执行完整的说话人分离流水线
        
        Args:
            audio_path: 音频文件路径
            
        Returns:
            处理结果字典
        """
        print(f"\n=== 处理音频文件: {audio_path} ===")
        
        # 1. 音频预处理
        audio_data, sr = self._load_and_preprocess_audio(audio_path)
        
        # 2. VAD检测
        vad_segments = self._perform_vad(audio_data, sr)
        
        # 3. 说话人分离
        diarization_result = self._perform_speaker_diarization(audio_data, sr)
        
        # 4. SenseVoice转写
        transcription_result = self._perform_transcription(audio_data, sr)
        
        # 5. 结果合并
        final_result = self._merge_results(
            vad_segments, diarization_result, transcription_result, audio_data, sr
        )
        
        return final_result
    
    def _load_and_preprocess_audio(self, audio_path: str) -> Tuple[np.ndarray, int]:
        """加载和预处理音频"""
        print("+ 加载和预处理音频...")
        
        try:
            # 加载音频
            audio_data, sr = librosa.load(audio_path, sr=16000)
            
            # 音频预处理
            audio_data = librosa.util.normalize(audio_data)
            
            print(f"  + 音频时长: {len(audio_data)/sr:.2f}秒")
            print(f"  + 采样率: {sr}Hz")
            print(f"  + 音频形状: {audio_data.shape}")
            
            return audio_data, sr
        except Exception as e:
            print(f"  - 音频加载失败: {e}")
            raise
    
    def _perform_vad(self, audio_data: np.ndarray, sr: int) -> List[Dict]:
        """执行VAD检测"""
        print("+ 执行VAD检测...")
        
        try:
            if self.vad_model is None:
                print("  - VAD模型未加载，使用简单VAD")
                return self._simple_vad(audio_data, sr)
            
            # 使用模型进行VAD检测
            if hasattr(self.vad_model, '__call__'):
                # ModelScope pipeline
                vad_result = self.vad_model(audio_data)
            else:
                # FunASR model
                vad_result = self.vad_model.generate(
                    input=audio_data,
                    cache={},
                    language="auto"
                )
            
            # 解析VAD结果
            vad_segments = self._parse_vad_result(vad_result, len(audio_data), sr)
            
            print(f"  + 检测到 {len(vad_segments)} 个语音段")
            return vad_segments
            
        except Exception as e:
            print(f"  - VAD检测失败: {e}")
            return self._simple_vad(audio_data, sr)
    
    def _simple_vad(self, audio_data: np.ndarray, sr: int) -> List[Dict]:
        """简单VAD实现"""
        # 基于能量阈值的简单VAD
        frame_length = int(0.025 * sr)  # 25ms
        hop_length = int(0.010 * sr)    # 10ms
        
        # 计算短时能量
        energy = librosa.feature.rms(
            y=audio_data, 
            frame_length=frame_length, 
            hop_length=hop_length
        )[0]
        
        # 能量阈值
        threshold = np.mean(energy) * 0.1
        
        # 找到语音段
        speech_frames = energy > threshold
        
        # 转换为时间段
        segments = []
        start_time = None
        
        for i, is_speech in enumerate(speech_frames):
            time = i * hop_length / sr
            
            if is_speech and start_time is None:
                start_time = time
            elif not is_speech and start_time is not None:
                segments.append({
                    "start_time": start_time,
                    "end_time": time,
                    "confidence": 1.0
                })
                start_time = None
        
        # 添加最后一个段
        if start_time is not None:
            segments.append({
                "start_time": start_time,
                "end_time": len(audio_data) / sr,
                "confidence": 1.0
            })
        
        return segments
    
    def _parse_vad_result(self, vad_result, audio_length: int, sr: int) -> List[Dict]:
        """解析VAD结果"""
        segments = []
        
        if isinstance(vad_result, dict) and "segments" in vad_result:
            for seg in vad_result["segments"]:
                segments.append({
                    "start_time": seg.get("start", 0),
                    "end_time": seg.get("end", audio_length / sr),
                    "confidence": seg.get("confidence", 1.0)
                })
        elif isinstance(vad_result, list):
            for seg in vad_result:
                if isinstance(seg, dict):
                    segments.append({
                        "start_time": seg.get("start", 0),
                        "end_time": seg.get("end", audio_length / sr),
                        "confidence": seg.get("confidence", 1.0)
                    })
        
        return segments
    
    def _perform_speaker_diarization(self, audio_data: np.ndarray, sr: int) -> Dict:
        """执行说话人分离"""
        print("+ 执行说话人分离...")
        
        try:
            if self.diarization_model is None:
                print("  - 说话人分离模型未加载，使用简单分离")
                return self._simple_speaker_diarization(audio_data, sr)
            
            # 使用模型进行说话人分离
            if hasattr(self.diarization_model, '__call__'):
                # ModelScope pipeline
                diarization_result = self.diarization_model(audio_data)
            else:
                # pyannote pipeline
                diarization_result = self.diarization_model(audio_data)
            
            print(f"  + 说话人分离完成")
            return diarization_result
            
        except Exception as e:
            print(f"  - 说话人分离失败: {e}")
            return self._simple_speaker_diarization(audio_data, sr)
    
    def _simple_speaker_diarization(self, audio_data: np.ndarray, sr: int) -> Dict:
        """简单说话人分离实现"""
        # 简单的基于时间的分离（假设前半部分是说话人1，后半部分是说话人2）
        duration = len(audio_data) / sr
        mid_time = duration / 2
        
        return {
            "speakers": {
                "SPEAKER_00": [(0, mid_time)],
                "SPEAKER_01": [(mid_time, duration)]
            }
        }
    
    def _perform_transcription(self, audio_data: np.ndarray, sr: int) -> Dict:
        """执行SenseVoice转写"""
        print("+ 执行SenseVoice转写...")
        
        try:
            if self.sensevoice_model is None:
                print("  - SenseVoice模型未加载")
                return {"text": "", "segments": []}
            
            # 使用SenseVoice进行转写
            result = self.sensevoice_model.generate(
                input=audio_data,
                cache={},
                language="auto",
                use_itn=True,
                batch_size_s=60,
                merge_vad=True,
                merge_length_s=15,
                timestamp_postprocess=True,
                speaker_diarization=True,
                emotion_recognition=True,
            )
            
            print(f"  + SenseVoice转写完成")
            return result
            
        except Exception as e:
            print(f"  - SenseVoice转写失败: {e}")
            return {"text": "", "segments": []}
    
    def _merge_results(self, vad_segments: List[Dict], diarization_result: Dict, 
                      transcription_result: Dict, audio_data: np.ndarray, sr: int) -> Dict:
        """合并所有结果"""
        print("+ 合并处理结果...")
        
        try:
            # 解析转写结果
            transcribed_text = ""
            transcription_segments = []
            
            if isinstance(transcription_result, dict):
                if "text" in transcription_result:
                    transcribed_text = transcription_result["text"]
                if "segments" in transcription_result:
                    transcription_segments = transcription_result["segments"]
            elif isinstance(transcription_result, list) and len(transcription_result) > 0:
                if isinstance(transcription_result[0], dict):
                    transcribed_text = transcription_result[0].get("text", "")
            
            # 解析说话人分离结果
            speaker_segments = self._parse_diarization_result(diarization_result)
            
            # 合并VAD、说话人分离和转写结果
            merged_segments = self._merge_segments_improved(
                vad_segments, speaker_segments, transcription_segments, transcribed_text, audio_data, sr
            )
            
            # 计算统计信息
            statistics = self._calculate_statistics(merged_segments, audio_data, sr)
            
            result = {
                "audio_file": "processed_audio",
                "processing_time": "2025-01-01T00:00:00",
                "method": f"高级说话人分离 ({self.diarization_method})",
                "total_segments": len(merged_segments),
                "segments": merged_segments,
                "statistics": statistics,
                "raw_transcription": transcribed_text,
                "success": True
            }
            
            print(f"  + 合并完成，共 {len(merged_segments)} 个分段")
            return result
            
        except Exception as e:
            print(f"  - 结果合并失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "segments": [],
                "statistics": {}
            }
    
    def _parse_diarization_result(self, diarization_result: Dict) -> List[Dict]:
        """解析说话人分离结果"""
        segments = []
        
        if isinstance(diarization_result, dict) and "speakers" in diarization_result:
            for speaker_id, time_ranges in diarization_result["speakers"].items():
                for start_time, end_time in time_ranges:
                    segments.append({
                        "speaker": speaker_id,
                        "start_time": start_time,
                        "end_time": end_time,
                        "confidence": 1.0
                    })
        
        return segments
    
    def _merge_segments_improved(self, vad_segments: List[Dict], speaker_segments: List[Dict], 
                               transcription_segments: List[Dict], transcribed_text: str,
                               audio_data: np.ndarray, sr: int) -> List[Dict]:
        """改进的分段合并方法"""
        merged_segments = []
        
        # 如果没有转写分段，尝试从原始文本中分配
        if not transcription_segments and transcribed_text:
            transcription_segments = self._create_text_segments_from_raw(transcribed_text, vad_segments)
        
        # 使用VAD分段作为基础
        for i, vad_seg in enumerate(vad_segments):
            start_time = vad_seg["start_time"]
            end_time = vad_seg["end_time"]
            
            # 找到对应的说话人
            speaker = "UNKNOWN"
            for spk_seg in speaker_segments:
                if (spk_seg["start_time"] <= start_time <= spk_seg["end_time"] or
                    spk_seg["start_time"] <= end_time <= spk_seg["end_time"]):
                    speaker = spk_seg["speaker"]
                    break
            
            # 找到对应的转写文本
            text = ""
            emotion = "UNKNOWN"
            for trans_seg in transcription_segments:
                if isinstance(trans_seg, dict):
                    trans_start = trans_seg.get("start", 0)
                    trans_end = trans_seg.get("end", end_time)
                    if trans_start <= start_time <= trans_end:
                        text = trans_seg.get("text", "")
                        emotion = trans_seg.get("emotion", "UNKNOWN")
                        break
            
            # 计算音量信息
            start_sample = int(start_time * sr)
            end_sample = int(end_time * sr)
            segment_audio = audio_data[start_sample:end_sample]
            
            volume_info = self._calculate_volume_info(segment_audio)
            
            merged_segments.append({
                "segment_id": i + 1,
                "text": text,
                "start_time": start_time,
                "end_time": end_time,
                "speaker": speaker,
                "emotion": emotion,
                "volume_info": volume_info,
                "audio_samples": len(segment_audio),
                "duration_samples": len(segment_audio)
            })
        
        return merged_segments
    
    def _create_text_segments_from_raw(self, raw_text: str, vad_segments: List[Dict]) -> List[Dict]:
        """从原始文本创建分段"""
        if not raw_text or not vad_segments:
            return []
        
        # 清理原始文本
        cleaned_text = raw_text.replace("<|zh|>", "").replace("<|HAPPY|>", "").replace("<|Speech|>", "").replace("<|withitn|>", "")
        cleaned_text = cleaned_text.strip()
        
        # 简单的文本分割（按标点符号）
        import re
        sentences = re.split(r'[。！？，；]', cleaned_text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # 将句子分配到VAD分段
        segments = []
        sentence_idx = 0
        
        for i, vad_seg in enumerate(vad_segments):
            if sentence_idx < len(sentences):
                # 每个VAD分段分配一个句子
                text = sentences[sentence_idx]
                sentence_idx += 1
                
                segments.append({
                    "start": vad_seg["start_time"],
                    "end": vad_seg["end_time"],
                    "text": text,
                    "emotion": "UNKNOWN"
                })
        
        return segments
    
    def _calculate_volume_info(self, audio_segment: np.ndarray) -> Dict:
        """计算音量信息"""
        if len(audio_segment) == 0:
            return {
                "volume_level": 0,
                "volume_description": "无音频",
                "avg_volume_db": -60,
                "max_volume_db": -60,
                "min_volume_db": -60,
                "volume_std": 0
            }
        
        # 计算RMS能量
        rms = np.sqrt(np.mean(audio_segment**2))
        
        # 转换为dB
        if rms > 0:
            db = 20 * np.log10(rms)
        else:
            db = -60
        
        # 计算音量等级
        volume_level = max(0, min(100, (db + 60) * 100 / 60))
        
        # 音量描述
        if volume_level >= 80:
            volume_desc = "很大"
        elif volume_level >= 60:
            volume_desc = "较大"
        elif volume_level >= 40:
            volume_desc = "中等"
        elif volume_level >= 20:
            volume_desc = "较小"
        else:
            volume_desc = "很小"
        
        return {
            "volume_level": float(volume_level),
            "volume_description": volume_desc,
            "avg_volume_db": float(db),
            "max_volume_db": float(20 * np.log10(np.max(np.abs(audio_segment))) if np.max(np.abs(audio_segment)) > 0 else -60),
            "min_volume_db": float(20 * np.log10(np.min(np.abs(audio_segment[audio_segment > 0]))) if np.any(audio_segment > 0) else -60),
            "volume_std": float(np.std(20 * np.log10(np.abs(audio_segment[audio_segment > 0]))) if np.any(audio_segment > 0) else 0)
        }
    
    def _calculate_statistics(self, segments: List[Dict], audio_data: np.ndarray, sr: int) -> Dict:
        """计算统计信息"""
        speakers = {}
        emotions = set()
        volume_levels = []
        
        for seg in segments:
            # 统计说话人
            speaker = seg.get("speaker", "UNKNOWN")
            if speaker not in speakers:
                speakers[speaker] = 0
            speakers[speaker] += 1
            
            # 统计情感
            emotion = seg.get("emotion", "UNKNOWN")
            emotions.add(emotion)
            
            # 统计音量
            volume_info = seg.get("volume_info", {})
            volume_levels.append(volume_info.get("volume_level", 0))
        
        return {
            "total_segments": len(segments),
            "speakers": speakers,
            "emotions": list(emotions),
            "avg_volume": float(np.mean(volume_levels)) if volume_levels else 0,
            "audio_duration": len(audio_data) / sr,
            "diarization_method": self.diarization_method
        }


def main():
    """测试改进的高级说话人分离服务"""
    print("=== 改进的高级说话人分离服务测试 ===")
    
    # 配置
    config = {
        "diarization_method": "cam_plus",  # cam_plus, 3d_speaker, pyannote
        "device": "cpu",
        "vad_model_path": "models/vad",
        "diarization_model_path": "models/diarization", 
        "sensevoice_model_path": "models/sensevoice/large"
    }
    
    # 创建服务
    service = ImprovedAdvancedSpeakerDiarizationService(config)
    
    # 加载模型
    service.load_models()
    
    # 测试音频文件
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.180_5090-18602479552-20230713172426.mp3"
    
    if os.path.exists(test_audio):
        print(f"\n+ 开始处理测试音频: {test_audio}")
        
        try:
            result = service.process_audio(test_audio)
            
            if result.get("success"):
                print("\n=== 处理结果 ===")
                print(f"总分段数: {result['total_segments']}")
                print(f"说话人: {list(result['statistics']['speakers'].keys())}")
                print(f"情感: {result['statistics']['emotions']}")
                print(f"平均音量: {result['statistics']['avg_volume']:.1f}%")
                
                # 显示前几个分段
                print(f"\n前5个分段:")
                for i, seg in enumerate(result['segments'][:5]):
                    print(f"  分段 {i+1}: {seg['speaker']} - {seg['text'][:30]}...")
            else:
                print(f"- 处理失败: {result.get('error', '未知错误')}")
                
        except Exception as e:
            print(f"- 处理异常: {e}")
    else:
        print(f"- 测试音频文件不存在: {test_audio}")


if __name__ == "__main__":
    main()
