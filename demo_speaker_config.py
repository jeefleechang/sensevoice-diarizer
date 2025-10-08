#!/usr/bin/env python3
"""
演示如何修改配置文件来禁用说话人识别
"""

import os
import yaml
from config_manager import get_config_manager

def show_speaker_config():
    """显示当前说话人识别配置"""
    print("=== 当前说话人识别配置 ===")
    
    config_manager = get_config_manager("config.yaml")
    
    # 显示说话人识别相关配置
    print("说话人识别配置:")
    print(f"  启用状态: {config_manager.get('speaker_diarization.enabled', '未设置')}")
    print(f"  识别方法: {config_manager.get('speaker_diarization.method', '未设置')}")
    print(f"  置信度阈值: {config_manager.get('speaker_diarization.confidence_threshold', '未设置')}")
    print(f"  默认说话人: {config_manager.get('speaker_diarization.fallback_speaker', '未设置')}")
    print(f"  未知回退: {config_manager.get('speaker_diarization.unknown_fallback', '未设置')}")
    
    # 显示关键词数量
    customer_keywords = config_manager.get('speaker_diarization.customer_keywords', [])
    service_keywords = config_manager.get('speaker_diarization.customer_service_keywords', [])
    print(f"  客户关键词数量: {len(customer_keywords)}")
    print(f"  客服关键词数量: {len(service_keywords)}")

def disable_speaker_diarization():
    """禁用说话人识别功能"""
    print("\n=== 禁用说话人识别功能 ===")
    
    config_manager = get_config_manager("config.yaml")
    
    # 修改配置
    config_manager.set("speaker_diarization.enabled", False)
    config_manager.set("speaker_diarization.fallback_speaker", "说话人")
    
    print("+ 已禁用说话人识别功能")
    print("+ 所有说话人将标记为 '说话人'")
    
    # 验证修改
    enabled = config_manager.get("speaker_diarization.enabled")
    fallback = config_manager.get("speaker_diarization.fallback_speaker")
    print(f"  当前启用状态: {enabled}")
    print(f"  默认说话人: {fallback}")

def enable_speaker_diarization():
    """启用说话人识别功能"""
    print("\n=== 启用说话人识别功能 ===")
    
    config_manager = get_config_manager("config.yaml")
    
    # 修改配置
    config_manager.set("speaker_diarization.enabled", True)
    config_manager.set("speaker_diarization.fallback_speaker", "UNKNOWN")
    
    print("+ 已启用说话人识别功能")
    print("+ 将根据关键词识别客服和客户")
    
    # 验证修改
    enabled = config_manager.get("speaker_diarization.enabled")
    fallback = config_manager.get("speaker_diarization.fallback_speaker")
    print(f"  当前启用状态: {enabled}")
    print(f"  默认说话人: {fallback}")

def test_transcription_with_config():
    """测试不同配置下的转写效果"""
    print("\n=== 测试转写效果 ===")
    
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return
    
    from transcription_service import SenseVoiceTranscriptionService
    
    # 测试启用说话人识别
    print("\n1. 测试启用说话人识别:")
    config_manager = get_config_manager("config.yaml")
    config_manager.set("speaker_diarization.enabled", True)
    
    service = SenseVoiceTranscriptionService(config_file="config.yaml")
    result = service.process_audio(test_audio, "test_enabled_output")
    
    if result and result.get("success"):
        speakers = list(result['statistics']['speakers'].keys())
        print(f"  说话人: {speakers}")
        print(f"  分段数: {result['statistics']['total_segments']}")
    
    # 测试禁用说话人识别
    print("\n2. 测试禁用说话人识别:")
    config_manager.set("speaker_diarization.enabled", False)
    config_manager.set("speaker_diarization.fallback_speaker", "说话人")
    
    service = SenseVoiceTranscriptionService(config_file="config.yaml")
    result = service.process_audio(test_audio, "test_disabled_output")
    
    if result and result.get("success"):
        speakers = list(result['statistics']['speakers'].keys())
        print(f"  说话人: {speakers}")
        print(f"  分段数: {result['statistics']['total_segments']}")

def main():
    """主函数"""
    print("SenseVoice说话人识别配置演示")
    print("=" * 50)
    
    # 显示当前配置
    show_speaker_config()
    
    # 演示禁用说话人识别
    disable_speaker_diarization()
    
    # 显示修改后的配置
    show_speaker_config()
    
    # 演示启用说话人识别
    enable_speaker_diarization()
    
    # 显示修改后的配置
    show_speaker_config()
    
    # 测试转写效果
    test_transcription_with_config()
    
    print("\n" + "=" * 50)
    print("配置修改说明:")
    print("1. 要禁用说话人识别，设置 speaker_diarization.enabled: false")
    print("2. 要启用说话人识别，设置 speaker_diarization.enabled: true")
    print("3. 可以自定义 fallback_speaker 来设置默认说话人名称")
    print("4. 配置文件会自动保存修改")

if __name__ == "__main__":
    main()


