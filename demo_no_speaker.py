#!/usr/bin/env python3
"""
不区分角色的转写使用示例
演示如何使用配置文件进行不区分角色的音频转写
"""

import os
import sys
from transcription_service import SenseVoiceTranscriptionService
from config_manager import get_config_manager

def demo_no_speaker_transcription():
    """演示不区分角色的转写"""
    print("=== 不区分角色的音频转写演示 ===")
    
    # 使用不区分角色的配置文件
    config_file = "config_no_speaker.yaml"
    
    if not os.path.exists(config_file):
        print(f"- 配置文件不存在: {config_file}")
        print("+ 请先创建配置文件")
        return
    
    # 创建转写服务实例
    print(f"+ 使用配置文件: {config_file}")
    service = SenseVoiceTranscriptionService(config_file=config_file)
    
    # 测试音频文件
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        print("+ 请提供有效的音频文件路径")
        return
    
    # 执行转写
    print(f"+ 开始转写音频: {test_audio}")
    output_dir = "no_speaker_output"
    
    try:
        result = service.process_audio(test_audio, output_dir)
        
        if result and result.get("success"):
            print("+ 转写成功!")
            print(f"  总分段数: {result['statistics']['total_segments']}")
            print(f"  说话人: {list(result['statistics']['speakers'].keys())}")
            print(f"  情感分析: {list(result['statistics']['emotions'])}")
            print(f"  平均音量: {result['statistics']['volume_statistics']['avg_volume_level']}%")
            print(f"  音频时长: {result['statistics']['audio_duration']:.2f} 秒")
            
            # 显示生成的文件
            saved_files = result.get("saved_files", {})
            print("\n+ 生成的文件:")
            for format_type, filename in saved_files.items():
                file_path = os.path.join(output_dir, filename)
                if os.path.exists(file_path):
                    print(f"  {format_type.upper()}: {file_path}")
            
            # 显示前几个分段的示例
            segments = result.get("segments", [])
            if segments:
                print(f"\n+ 前3个分段示例:")
                for i, segment in enumerate(segments[:3]):
                    print(f"  分段 {i+1}:")
                    print(f"    时间: {segment['start_time']:.1f}s - {segment['end_time']:.1f}s")
                    print(f"    说话人: {segment['speaker']}")
                    print(f"    情感: {segment['emotion']}")
                    print(f"    音量: {segment['volume_info']['volume_level']:.1f}% ({segment['volume_info']['volume_description']})")
                    print(f"    内容: {segment['text'][:50]}...")
                    print()
            
        else:
            print("- 转写失败")
            print(f"  错误信息: {result.get('message', '未知错误')}")
            
    except Exception as e:
        print(f"- 转写过程出现异常: {e}")

def demo_config_comparison():
    """演示不同配置的对比"""
    print("\n=== 配置对比演示 ===")
    
    # 对比默认配置和不区分角色配置
    configs = [
        ("默认配置", "config.yaml"),
        ("不区分角色配置", "config_no_speaker.yaml")
    ]
    
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return
    
    for config_name, config_file in configs:
        if not os.path.exists(config_file):
            print(f"- 配置文件不存在: {config_file}")
            continue
            
        print(f"\n+ 使用 {config_name} ({config_file})")
        
        try:
            service = SenseVoiceTranscriptionService(config_file=config_file)
            output_dir = f"comparison_output_{config_name.replace('配置', '')}"
            
            result = service.process_audio(test_audio, output_dir)
            
            if result and result.get("success"):
                print(f"  ✓ 转写成功")
                print(f"    分段数: {result['statistics']['total_segments']}")
                print(f"    说话人: {list(result['statistics']['speakers'].keys())}")
                print(f"    情感: {len(result['statistics']['emotions'])} 种")
                print(f"    音量: {result['statistics']['volume_statistics']['avg_volume_level']:.1f}%")
            else:
                print(f"  - 转写失败")
                
        except Exception as e:
            print(f"  - 异常: {e}")

def show_config_differences():
    """显示配置差异"""
    print("\n=== 配置差异说明 ===")
    
    differences = [
        ("说话人识别", "enabled: false", "禁用说话人识别功能"),
        ("输出配置", "include_speaker: false", "输出文件不包含说话人信息"),
        ("SRT标签", "srt_include_tags: false", "字幕文件不包含说话人标签"),
        ("关键词列表", "customer_service_keywords: []", "清空客服关键词"),
        ("关键词列表", "customer_keywords: []", "清空客户关键词"),
        ("默认说话人", "fallback_speaker: '说话人'", "统一标记为'说话人'"),
    ]
    
    print("主要配置差异:")
    for feature, setting, description in differences:
        print(f"  {feature}: {setting}")
        print(f"    → {description}")
        print()

def main():
    """主函数"""
    print("SenseVoice不区分角色转写使用指南")
    print("=" * 50)
    
    # 显示配置差异
    show_config_differences()
    
    # 演示不区分角色的转写
    demo_no_speaker_transcription()
    
    # 演示配置对比
    demo_config_comparison()
    
    print("\n" + "=" * 50)
    print("使用说明:")
    print("1. 使用 config_no_speaker.yaml 配置文件")
    print("2. 所有说话人都标记为 '说话人'")
    print("3. 输出文件不包含说话人信息")
    print("4. 仍然保留分段、情感识别和音量分析功能")
    print("5. 适用于不需要角色分离的场景")

if __name__ == "__main__":
    main()


