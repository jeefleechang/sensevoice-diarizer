#!/usr/bin/env python3
"""
集成高级说话人分离的转写服务
支持多种说话人分离方法：advanced, keyword_matching, hybrid
"""

import os
import json
import numpy as np
import librosa
import soundfile as sf
from typing import List, Dict, Tuple, Optional, Union
from datetime import datetime
from pathlib import Path

from config_manager import get_config_manager
from transcription_service import SenseVoiceTranscriptionService
from improved_advanced_speaker_diarization import ImprovedAdvancedSpeakerDiarizationService


class HybridTranscriptionService:
    """混合转写服务，支持多种说话人分离方法"""
    
    def __init__(self, config_file: str = "config.yaml"):
        """
        初始化混合转写服务
        
        Args:
            config_file: 配置文件路径
        """
        self.config = get_config_manager(config_file)
        self.config_file = config_file
        
        # 初始化基础转写服务
        self.basic_service = SenseVoiceTranscriptionService()
        
        # 初始化改进的高级说话人分离服务
        self.advanced_service = None
        
        print(f"+ 初始化混合转写服务")
        print(f"  配置文件: {config_file}")
        
    def _get_advanced_service(self) -> ImprovedAdvancedSpeakerDiarizationService:
        """获取高级说话人分离服务实例"""
        if self.advanced_service is None:
            # 获取高级配置
            advanced_config = self.config.get("speaker_diarization.advanced_config", {})
            
            # 设置设备
            advanced_config["device"] = self.config.get("model.device", "cpu")
            
            # 设置模型路径
            advanced_config["sensevoice_model_path"] = self.config.get("model.path", "models/sensevoice/large")
            
            self.advanced_service = ImprovedAdvancedSpeakerDiarizationService(advanced_config)
            
        return self.advanced_service
    
    def process_audio(self, audio_path: str, output_dir: str = None) -> Dict:
        """
        处理音频文件
        
        Args:
            audio_path: 音频文件路径
            output_dir: 输出目录
            
        Returns:
            处理结果
        """
        print(f"\n=== 混合转写服务处理音频 ===")
        print(f"音频文件: {audio_path}")
        
        # 检查音频文件
        if not os.path.exists(audio_path):
            return {
                "success": False,
                "message": f"音频文件不存在: {audio_path}"
            }
        
        # 获取说话人分离方法
        diarization_method = self.config.get("speaker_diarization.method", "keyword_matching")
        print(f"说话人分离方法: {diarization_method}")
        
        try:
            if diarization_method == "advanced":
                # 使用高级说话人分离
                result = self._process_with_advanced_diarization(audio_path)
            elif diarization_method == "hybrid":
                # 使用混合方法
                result = self._process_with_hybrid_diarization(audio_path)
            else:
                # 使用基础关键词匹配
                result = self.basic_service.process_audio(audio_path, output_dir)
            
            # 保存结果
            if result.get("success") and output_dir:
                self._save_results(result, audio_path, output_dir)
            
            return result
            
        except Exception as e:
            print(f"- 处理失败: {e}")
            return {
                "success": False,
                "message": str(e),
                "segments": [],
                "statistics": {}
            }
    
    def _process_with_advanced_diarization(self, audio_path: str) -> Dict:
        """使用高级说话人分离处理音频"""
        print("+ 使用高级说话人分离方法")
        
        try:
            # 获取高级服务
            advanced_service = self._get_advanced_service()
            
            # 加载模型
            advanced_service.load_models()
            
            # 处理音频
            result = advanced_service.process_audio(audio_path)
            
            # 添加额外信息
            result["processing_method"] = "advanced_diarization"
            result["diarization_method"] = self.config.get("speaker_diarization.advanced_config.diarization_method", "cam_plus")
            
            return result
            
        except Exception as e:
            print(f"- 高级说话人分离失败: {e}")
            # 回退到基础方法
            print("+ 回退到基础关键词匹配方法")
            return self.basic_service.process_audio(audio_path)
    
    def _process_with_hybrid_diarization(self, audio_path: str) -> Dict:
        """使用混合方法处理音频"""
        print("+ 使用混合说话人分离方法")
        
        try:
            # 首先尝试高级方法
            advanced_result = self._process_with_advanced_diarization(audio_path)
            
            # 如果高级方法成功，使用其结果
            if advanced_result.get("success") and advanced_result.get("total_segments", 0) > 0:
                print("+ 高级方法成功，使用高级结果")
                advanced_result["processing_method"] = "hybrid_advanced"
                return advanced_result
            
            # 如果高级方法失败，使用基础方法
            print("+ 高级方法失败，使用基础关键词匹配")
            basic_result = self.basic_service.process_audio(audio_path)
            
            if basic_result.get("success"):
                basic_result["processing_method"] = "hybrid_basic"
                basic_result["fallback_reason"] = "advanced_method_failed"
            
            return basic_result
            
        except Exception as e:
            print(f"- 混合方法失败: {e}")
            # 最后回退到基础方法
            print("+ 最终回退到基础关键词匹配方法")
            return self.basic_service.process_audio(audio_path)
    
    def _save_results(self, result: Dict, audio_path: str, output_dir: str):
        """保存处理结果"""
        try:
            # 创建输出目录
            os.makedirs(output_dir, exist_ok=True)
            
            # 生成文件名
            audio_name = Path(audio_path).stem
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            method = result.get("processing_method", "unknown")
            
            base_filename = f"{audio_name}_{method}_{timestamp}"
            
            # 保存JSON格式
            json_path = os.path.join(output_dir, f"{base_filename}.json")
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            
            # 保存TXT格式
            txt_path = os.path.join(output_dir, f"{base_filename}.txt")
            self._save_txt_format(result, txt_path)
            
            # 保存SRT格式
            srt_path = os.path.join(output_dir, f"{base_filename}.srt")
            self._save_srt_format(result, srt_path)
            
            print(f"+ 结果已保存:")
            print(f"  JSON: {json_path}")
            print(f"  TXT: {txt_path}")
            print(f"  SRT: {srt_path}")
            
        except Exception as e:
            print(f"- 保存结果失败: {e}")
    
    def _save_txt_format(self, result: Dict, txt_path: str):
        """保存TXT格式"""
        try:
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write(f"音频转写结果\n")
                f.write(f"处理时间: {result.get('processing_time', 'N/A')}\n")
                f.write(f"处理方法: {result.get('processing_method', 'N/A')}\n")
                f.write(f"总分段数: {result.get('total_segments', 0)}\n")
                f.write(f"说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}\n")
                f.write("=" * 50 + "\n\n")
                
                segments = result.get("segments", [])
                for i, seg in enumerate(segments):
                    f.write(f"分段 {i+1}:\n")
                    f.write(f"时间: {seg.get('start_time', 0):.2f}s - {seg.get('end_time', 0):.2f}s\n")
                    f.write(f"说话人: {seg.get('speaker', 'UNKNOWN')}\n")
                    f.write(f"情感: {seg.get('emotion', 'UNKNOWN')}\n")
                    f.write(f"音量: {seg.get('volume_info', {}).get('volume_description', 'N/A')}\n")
                    f.write(f"内容: {seg.get('text', '')}\n")
                    f.write("-" * 30 + "\n\n")
                    
        except Exception as e:
            print(f"- 保存TXT格式失败: {e}")
    
    def _save_srt_format(self, result: Dict, srt_path: str):
        """保存SRT格式"""
        try:
            with open(srt_path, 'w', encoding='utf-8') as f:
                segments = result.get("segments", [])
                for i, seg in enumerate(segments):
                    start_time = self._format_srt_time(seg.get('start_time', 0))
                    end_time = self._format_srt_time(seg.get('end_time', 0))
                    
                    f.write(f"{i+1}\n")
                    f.write(f"{start_time} --> {end_time}\n")
                    f.write(f"[{seg.get('speaker', 'UNKNOWN')}] {seg.get('text', '')}\n")
                    f.write("\n")
                    
        except Exception as e:
            print(f"- 保存SRT格式失败: {e}")
    
    def _format_srt_time(self, seconds: float) -> str:
        """格式化SRT时间"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"
    
    def switch_diarization_method(self, method: str):
        """
        切换说话人分离方法
        
        Args:
            method: 方法名称 (advanced, keyword_matching, hybrid)
        """
        print(f"+ 切换说话人分离方法: {method}")
        
        if method in ["advanced", "keyword_matching", "hybrid"]:
            self.config.set("speaker_diarization.method", method)
            print(f"  已切换到: {method}")
        else:
            print(f"  不支持的方法: {method}")
    
    def get_available_methods(self) -> List[str]:
        """获取可用的说话人分离方法"""
        methods = ["keyword_matching"]
        
        # 检查高级方法是否可用
        try:
            advanced_service = self._get_advanced_service()
            if advanced_service.diarization_model is not None:
                methods.append("advanced")
                methods.append("hybrid")
        except:
            pass
        
        return methods


def main():
    """测试混合转写服务"""
    print("=== 混合转写服务测试 ===")
    
    # 创建服务
    service = HybridTranscriptionService()
    
    # 显示可用方法
    methods = service.get_available_methods()
    print(f"可用方法: {methods}")
    
    # 测试音频文件
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if os.path.exists(test_audio):
        print(f"\n+ 开始处理测试音频: {test_audio}")
        
        # 测试不同方法
        for method in methods:
            print(f"\n--- 测试方法: {method} ---")
            service.switch_diarization_method(method)
            
            try:
                result = service.process_audio(test_audio, f"test_{method}_output")
                
                if result.get("success"):
                    print(f"  成功! 分段数: {result.get('total_segments', 0)}")
                    print(f"  说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}")
                else:
                    print(f"  失败: {result.get('message', '未知错误')}")
                    
            except Exception as e:
                print(f"  异常: {e}")
    else:
        print(f"- 测试音频文件不存在: {test_audio}")


if __name__ == "__main__":
    main()
