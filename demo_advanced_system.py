#!/usr/bin/env python3
"""
高级说话人分离系统演示
"""

import os
import sys
from pathlib import Path

def demo_advanced_system():
    """演示高级说话人分离系统"""
    print("=== 高级说话人分离系统演示 ===")
    
    # 测试音频文件
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return
    
    try:
        from hybrid_transcription_service import HybridTranscriptionService
        
        # 创建服务
        service = HybridTranscriptionService()
        
        # 显示可用方法
        methods = service.get_available_methods()
        print(f"可用方法: {methods}")
        
        # 测试基础方法
        print(f"\n--- 测试基础关键词匹配方法 ---")
        service.switch_diarization_method("keyword_matching")
        
        result = service.process_audio(test_audio, "demo_output")
        
        if result.get("success"):
            print(f"+ 基础方法成功!")
            print(f"  分段数: {result.get('total_segments', 0)}")
            print(f"  说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}")
            print(f"  处理方法: {result.get('processing_method', 'N/A')}")
            
            # 显示前几个分段
            segments = result.get('segments', [])
            print(f"\n前3个分段:")
            for i, seg in enumerate(segments[:3]):
                print(f"  分段 {i+1}: {seg.get('speaker', 'UNKNOWN')} - {seg.get('text', '')[:50]}...")
        else:
            print(f"- 基础方法失败: {result.get('message', '未知错误')}")
        
        # 测试高级方法（如果可用）
        if "advanced" in methods:
            print(f"\n--- 测试高级说话人分离方法 ---")
            service.switch_diarization_method("advanced")
            
            result = service.process_audio(test_audio, "demo_advanced_output")
            
            if result.get("success"):
                print(f"+ 高级方法成功!")
                print(f"  分段数: {result.get('total_segments', 0)}")
                print(f"  说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}")
                print(f"  处理方法: {result.get('processing_method', 'N/A')}")
            else:
                print(f"- 高级方法失败: {result.get('message', '未知错误')}")
        
        # 测试混合方法（如果可用）
        if "hybrid" in methods:
            print(f"\n--- 测试混合方法 ---")
            service.switch_diarization_method("hybrid")
            
            result = service.process_audio(test_audio, "demo_hybrid_output")
            
            if result.get("success"):
                print(f"+ 混合方法成功!")
                print(f"  分段数: {result.get('total_segments', 0)}")
                print(f"  说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}")
                print(f"  处理方法: {result.get('processing_method', 'N/A')}")
            else:
                print(f"- 混合方法失败: {result.get('message', '未知错误')}")
        
        print(f"\n=== 演示完成 ===")
        print("+ 高级说话人分离系统演示成功!")
        
    except Exception as e:
        print(f"- 演示失败: {e}")
        import traceback
        traceback.print_exc()

def show_system_info():
    """显示系统信息"""
    print("=== 系统信息 ===")
    
    try:
        from config_manager import get_config_manager
        config = get_config_manager()
        
        print(f"配置文件: {config.config_file}")
        print(f"说话人分离方法: {config.get('speaker_diarization.method', 'N/A')}")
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
        
    except Exception as e:
        print(f"- 获取系统信息失败: {e}")

def show_usage_guide():
    """显示使用指南"""
    print(f"\n=== 使用指南 ===")
    print("1. 基础使用方法:")
    print("   from hybrid_transcription_service import HybridTranscriptionService")
    print("   service = HybridTranscriptionService()")
    print("   result = service.process_audio('audio.mp3', 'output_dir')")
    
    print("\n2. 切换说话人分离方法:")
    print("   service.switch_diarization_method('advanced')  # 高级方法")
    print("   service.switch_diarization_method('keyword_matching')  # 基础方法")
    print("   service.switch_diarization_method('hybrid')  # 混合方法")
    
    print("\n3. 配置文件设置 (config.yaml):")
    print("   speaker_diarization:")
    print("     method: 'advanced'  # 或 'keyword_matching', 'hybrid'")
    print("     advanced_config:")
    print("       diarization_method: 'cam_plus'  # 或 '3d_speaker', 'pyannote'")
    
    print("\n4. 支持的方法:")
    print("   - advanced: 使用CAM++/3D-Speaker等高级模型")
    print("   - keyword_matching: 使用关键词匹配（现有方法）")
    print("   - hybrid: 先尝试高级方法，失败时回退到基础方法")
    
    print("\n5. 输出格式:")
    print("   - JSON: 完整结果")
    print("   - TXT: 可读文本")
    print("   - SRT: 字幕格式")

def main():
    """主函数"""
    print("=== 高级说话人分离系统 ===")
    print("支持 fsmn-vad → CAM++/3D-Speaker → SenseVoice → 合并 的完整流水线")
    
    # 显示系统信息
    show_system_info()
    
    # 显示使用指南
    show_usage_guide()
    
    # 演示系统
    demo_advanced_system()
    
    print(f"\n=== 系统特点 ===")
    print("+ 支持多种说话人分离方法")
    print("+ 自动回退机制")
    print("+ 完整的音频处理流水线")
    print("+ 多种输出格式")
    print("+ 可配置的处理参数")
    print("+ 错误处理和日志记录")

if __name__ == "__main__":
    main()
