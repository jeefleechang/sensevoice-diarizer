#!/usr/bin/env python3
"""
测试不区分角色的配置
"""

from config_manager import get_config_manager
from transcription_service import SenseVoiceTranscriptionService

def test_no_speaker_config():
    """测试不区分角色的配置"""
    print("=== 测试不区分角色的配置 ===")
    
    # 检查配置
    config = get_config_manager("config.yaml")
    
    print("当前说话人识别配置:")
    print(f"  启用状态: {config.get('speaker_diarization.enabled')}")
    print(f"  默认说话人: {config.get('speaker_diarization.fallback_speaker')}")
    print(f"  客户关键词数量: {len(config.get('speaker_diarization.customer_keywords', []))}")
    print(f"  客服关键词数量: {len(config.get('speaker_diarization.customer_service_keywords', []))}")
    
    # 测试转写
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return
    
    print(f"\n+ 开始转写测试: {test_audio}")
    
    service = SenseVoiceTranscriptionService(config_file="config.yaml")
    result = service.process_audio(test_audio, "test_no_speaker")
    
    if result and result.get("success"):
        print("+ 转写成功!")
        print(f"  总分段数: {result['statistics']['total_segments']}")
        print(f"  说话人: {list(result['statistics']['speakers'].keys())}")
        print(f"  情感分析: {list(result['statistics']['emotions'])}")
        
        # 检查分段中的说话人
        segments = result.get("segments", [])
        speakers_in_segments = set(seg.get("speaker") for seg in segments)
        print(f"  分段中的说话人: {list(speakers_in_segments)}")
        
        # 显示前几个分段的说话人
        print(f"\n前5个分段的说话人:")
        for i, seg in enumerate(segments[:5]):
            print(f"  分段 {i+1}: {seg['speaker']} - {seg['text'][:20]}...")
    else:
        print("- 转写失败")

if __name__ == "__main__":
    import os
    test_no_speaker_config()


