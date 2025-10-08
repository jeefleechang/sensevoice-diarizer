#!/usr/bin/env python3
"""
使用高级说话人分离方法转写指定音频文件
"""

import os
import sys
from pathlib import Path

def transcribe_with_advanced_method():
    """使用高级方法转写音频"""
    print("=== 使用高级说话人分离方法转写音频 ===")
    
    # 目标音频文件
    audio_file = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.180_5090-18602479552-20230713172426.mp3"
    
    if not os.path.exists(audio_file):
        print(f"- 音频文件不存在: {audio_file}")
        return
    
    print(f"音频文件: {audio_file}")
    print(f"文件大小: {os.path.getsize(audio_file) / (1024*1024):.2f} MB")
    
    try:
        from hybrid_transcription_service import HybridTranscriptionService
        
        # 创建服务
        print("\n+ 初始化混合转写服务...")
        service = HybridTranscriptionService()
        
        # 获取可用方法
        methods = service.get_available_methods()
        print(f"可用方法: {methods}")
        
        # 尝试使用高级方法
        if "advanced" in methods:
            print("\n+ 使用高级说话人分离方法...")
            service.switch_diarization_method("advanced")
            
            # 处理音频
            result = service.process_audio(audio_file, "advanced_transcription_output")
            
            if result.get("success"):
                print(f"\n+ 高级方法转写成功!")
                print(f"  分段数: {result.get('total_segments', 0)}")
                print(f"  说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}")
                print(f"  处理方法: {result.get('processing_method', 'N/A')}")
                print(f"  音频时长: {result.get('statistics', {}).get('audio_duration', 0):.2f}秒")
                
                # 显示前几个分段
                segments = result.get('segments', [])
                print(f"\n前5个分段:")
                for i, seg in enumerate(segments[:5]):
                    print(f"  分段 {i+1}:")
                    print(f"    时间: {seg.get('start_time', 0):.2f}s - {seg.get('end_time', 0):.2f}s")
                    print(f"    说话人: {seg.get('speaker', 'UNKNOWN')}")
                    print(f"    情感: {seg.get('emotion', 'UNKNOWN')}")
                    print(f"    音量: {seg.get('volume_info', {}).get('volume_description', 'N/A')}")
                    print(f"    内容: {seg.get('text', '')[:100]}...")
                    print()
                
                print(f"+ 结果已保存到: advanced_transcription_output/")
                
            else:
                print(f"- 高级方法失败: {result.get('message', '未知错误')}")
                
                # 尝试混合方法
                if "hybrid" in methods:
                    print("\n+ 尝试混合方法...")
                    service.switch_diarization_method("hybrid")
                    
                    result = service.process_audio(audio_file, "hybrid_transcription_output")
                    
                    if result.get("success"):
                        print(f"+ 混合方法转写成功!")
                        print(f"  分段数: {result.get('total_segments', 0)}")
                        print(f"  说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}")
                        print(f"  处理方法: {result.get('processing_method', 'N/A')}")
                        print(f"+ 结果已保存到: hybrid_transcription_output/")
                    else:
                        print(f"- 混合方法也失败: {result.get('message', '未知错误')}")
        
        # 如果高级方法不可用，使用基础方法
        elif "keyword_matching" in methods:
            print("\n+ 高级方法不可用，使用基础关键词匹配方法...")
            service.switch_diarization_method("keyword_matching")
            
            result = service.process_audio(audio_file, "basic_transcription_output")
            
            if result.get("success"):
                print(f"+ 基础方法转写成功!")
                print(f"  分段数: {result.get('total_segments', 0)}")
                print(f"  说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}")
                print(f"  处理方法: {result.get('processing_method', 'N/A')}")
                print(f"+ 结果已保存到: basic_transcription_output/")
            else:
                print(f"- 基础方法失败: {result.get('message', '未知错误')}")
        
        else:
            print("- 没有可用的转写方法")
        
    except Exception as e:
        print(f"- 转写过程出现异常: {e}")
        import traceback
        traceback.print_exc()

def show_system_status():
    """显示系统状态"""
    print("=== 系统状态检查 ===")
    
    try:
        from config_manager import get_config_manager
        config = get_config_manager()
        
        print(f"配置文件: {config.config_file}")
        print(f"当前说话人分离方法: {config.get('speaker_diarization.method', 'N/A')}")
        print(f"设备: {config.get('model.device', 'N/A')}")
        print(f"模型路径: {config.get('model.path', 'N/A')}")
        
        # 检查高级配置
        advanced_config = config.get("speaker_diarization.advanced_config")
        if advanced_config:
            print(f"高级配置:")
            print(f"  分离方法: {advanced_config.get('diarization_method', 'N/A')}")
            print(f"  设备: {advanced_config.get('device', 'N/A')}")
            print(f"  VAD模型路径: {advanced_config.get('vad_model_path', 'N/A')}")
            print(f"  分离模型路径: {advanced_config.get('diarization_model_path', 'N/A')}")
        
        # 检查模型文件
        model_path = config.get('model.path', 'models/sensevoice/large')
        if os.path.exists(model_path):
            print(f"+ SenseVoice模型存在: {model_path}")
        else:
            print(f"- SenseVoice模型不存在: {model_path}")
        
    except Exception as e:
        print(f"- 系统状态检查失败: {e}")

def main():
    """主函数"""
    print("=== 高级说话人分离转写工具 ===")
    
    # 显示系统状态
    show_system_status()
    
    # 执行转写
    transcribe_with_advanced_method()
    
    print(f"\n=== 转写完成 ===")
    print("+ 请检查输出目录中的结果文件")
    print("+ 支持JSON、TXT、SRT等多种格式")

if __name__ == "__main__":
    main()
