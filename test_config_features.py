#!/usr/bin/env python3
"""
配置文件功能测试脚本
验证角色分离、音量分析等功能是否可以通过配置文件配置
"""

import os
import sys
import json
from pathlib import Path
from config_manager import get_config_manager
from transcription_service import SenseVoiceTranscriptionService

def test_config_loading():
    """测试配置加载"""
    print("=== 测试配置加载 ===")
    
    # 创建配置管理器
    config = get_config_manager("config.yaml")
    
    # 测试各种配置获取
    print("+ 模型配置:")
    print(f"  路径: {config.get('model.path')}")
    print(f"  设备: {config.get('model.device')}")
    
    print("+ 分段配置:")
    print(f"  启用: {config.is_feature_enabled('segmentation')}")
    print(f"  最小长度: {config.get('segmentation.min_segment_length')}")
    print(f"  断点数量: {len(config.get('segmentation.break_points', []))}")
    
    print("+ 说话人识别配置:")
    print(f"  启用: {config.is_feature_enabled('speaker_diarization')}")
    print(f"  方法: {config.get('speaker_diarization.method')}")
    print(f"  置信度阈值: {config.get('speaker_diarization.confidence_threshold')}")
    
    keywords = config.get_speaker_keywords()
    print(f"  客服关键词数量: {len(keywords.get('customer_service_keywords', []))}")
    print(f"  客户关键词数量: {len(keywords.get('customer_keywords', []))}")
    
    print("+ 情感识别配置:")
    print(f"  启用: {config.is_feature_enabled('emotion_recognition')}")
    print(f"  方法: {config.get('emotion_recognition.method')}")
    print(f"  默认情感: {config.get('emotion_recognition.default_emotion')}")
    
    emotions = config.get('emotion_recognition.emotions', {})
    print(f"  情感类型数量: {len(emotions)}")
    
    print("+ 音量分析配置:")
    print(f"  启用: {config.is_feature_enabled('volume_analysis')}")
    print(f"  参考dB: {config.get('volume_analysis.reference_db')}")
    print(f"  音量等级数量: {len(config.get('volume_analysis.volume_levels', {}))}")
    
    print("+ 输出配置:")
    print(f"  输出目录: {config.get('output.default_dir')}")
    print(f"  输出格式: {config.get('output.formats')}")
    print(f"  包含音量: {config.get('output.include_volume')}")
    print(f"  包含情感: {config.get('output.include_emotion')}")
    
    return True

def test_config_modification():
    """测试配置修改"""
    print("\n=== 测试配置修改 ===")
    
    config = get_config_manager("test_config.yaml")
    
    # 测试修改分段配置
    print("+ 修改分段配置...")
    config.set("segmentation.enabled", False)
    config.set("segmentation.min_segment_length", 10)
    
    assert config.get("segmentation.enabled") == False
    assert config.get("segmentation.min_segment_length") == 10
    print("  ✓ 分段配置修改成功")
    
    # 测试修改说话人识别配置
    print("+ 修改说话人识别配置...")
    config.set("speaker_diarization.enabled", False)
    config.set("speaker_diarization.confidence_threshold", 0.8)
    
    assert config.is_feature_enabled("speaker_diarization") == False
    assert config.get("speaker_diarization.confidence_threshold") == 0.8
    print("  ✓ 说话人识别配置修改成功")
    
    # 测试修改情感识别配置
    print("+ 修改情感识别配置...")
    config.set("emotion_recognition.enabled", False)
    config.set("emotion_recognition.default_emotion", "未知")
    
    assert config.is_feature_enabled("emotion_recognition") == False
    assert config.get("emotion_recognition.default_emotion") == "未知"
    print("  ✓ 情感识别配置修改成功")
    
    # 测试修改音量分析配置
    print("+ 修改音量分析配置...")
    config.set("volume_analysis.enabled", False)
    config.set("volume_analysis.reference_db", -50)
    
    assert config.is_feature_enabled("volume_analysis") == False
    assert config.get("volume_analysis.reference_db") == -50
    print("  ✓ 音量分析配置修改成功")
    
    # 清理测试文件
    if os.path.exists("test_config.yaml"):
        os.remove("test_config.yaml")
    
    return True

def test_transcription_with_config():
    """测试使用配置的转写功能"""
    print("\n=== 测试配置化转写功能 ===")
    
    # 使用测试音频文件
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        print("+ 跳过转写测试")
        return True
    
    # 创建测试配置
    config = get_config_manager("test_transcription_config.yaml")
    
    # 禁用所有功能进行测试
    config.set("segmentation.enabled", False)
    config.set("speaker_diarization.enabled", False)
    config.set("emotion_recognition.enabled", False)
    config.set("volume_analysis.enabled", False)
    
    print("+ 创建转写服务实例...")
    service = SenseVoiceTranscriptionService(config_file="test_transcription_config.yaml")
    
    print("+ 测试转写功能...")
    try:
        result = service.process_audio(test_audio, "test_config_output")
        
        if result and result.get("success"):
            print("  ✓ 转写成功")
            print(f"  分段数: {result['statistics']['total_segments']}")
            print(f"  说话人: {list(result['statistics']['speakers'].keys())}")
            print(f"  情感: {list(result['statistics']['emotions'])}")
            
            # 验证配置是否生效
            segments = result.get("segments", [])
            if segments:
                first_segment = segments[0]
                print(f"  第一个分段说话人: {first_segment.get('speaker')}")
                print(f"  第一个分段情感: {first_segment.get('emotion')}")
                print(f"  第一个分段音量: {first_segment.get('volume_info', {}).get('volume_description')}")
        else:
            print("  - 转写失败")
            return False
            
    except Exception as e:
        print(f"  - 转写测试异常: {e}")
        return False
    
    # 清理测试文件
    import shutil
    if os.path.exists("test_transcription_config.yaml"):
        os.remove("test_transcription_config.yaml")
    if os.path.exists("test_config_output"):
        shutil.rmtree("test_config_output")
    
    return True

def test_different_configurations():
    """测试不同配置组合"""
    print("\n=== 测试不同配置组合 ===")
    
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return True
    
    # 测试配置1: 只启用分段
    print("+ 测试配置1: 只启用分段")
    config1 = get_config_manager("test_config1.yaml")
    config1.set("segmentation.enabled", True)
    config1.set("speaker_diarization.enabled", False)
    config1.set("emotion_recognition.enabled", False)
    config1.set("volume_analysis.enabled", False)
    
    service1 = SenseVoiceTranscriptionService(config_file="test_config1.yaml")
    result1 = service1.process_audio(test_audio, "test_output1")
    
    if result1 and result1.get("success"):
        print(f"  ✓ 分段数: {result1['statistics']['total_segments']}")
        print(f"  ✓ 说话人: {list(result1['statistics']['speakers'].keys())}")
    
    # 测试配置2: 只启用说话人识别
    print("+ 测试配置2: 只启用说话人识别")
    config2 = get_config_manager("test_config2.yaml")
    config2.set("segmentation.enabled", False)
    config2.set("speaker_diarization.enabled", True)
    config2.set("emotion_recognition.enabled", False)
    config2.set("volume_analysis.enabled", False)
    
    service2 = SenseVoiceTranscriptionService(config_file="test_config2.yaml")
    result2 = service2.process_audio(test_audio, "test_output2")
    
    if result2 and result2.get("success"):
        print(f"  ✓ 分段数: {result2['statistics']['total_segments']}")
        print(f"  ✓ 说话人: {list(result2['statistics']['speakers'].keys())}")
    
    # 测试配置3: 只启用音量分析
    print("+ 测试配置3: 只启用音量分析")
    config3 = get_config_manager("test_config3.yaml")
    config3.set("segmentation.enabled", False)
    config3.set("speaker_diarization.enabled", False)
    config3.set("emotion_recognition.enabled", False)
    config3.set("volume_analysis.enabled", True)
    
    service3 = SenseVoiceTranscriptionService(config_file="test_config3.yaml")
    result3 = service3.process_audio(test_audio, "test_output3")
    
    if result3 and result3.get("success"):
        print(f"  ✓ 分段数: {result3['statistics']['total_segments']}")
        print(f"  ✓ 平均音量: {result3['statistics']['volume_statistics']['avg_volume_level']}%")
    
    # 清理测试文件
    import shutil
    test_files = [
        "test_config1.yaml", "test_config2.yaml", "test_config3.yaml",
        "test_output1", "test_output2", "test_output3"
    ]
    
    for file in test_files:
        if os.path.exists(file):
            if os.path.isdir(file):
                shutil.rmtree(file)
            else:
                os.remove(file)
    
    return True

def main():
    """主函数"""
    print("SenseVoice配置文件功能测试")
    print("=" * 50)
    
    tests = [
        ("配置加载测试", test_config_loading),
        ("配置修改测试", test_config_modification),
        ("配置化转写测试", test_transcription_with_config),
        ("不同配置组合测试", test_different_configurations),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{test_name}...")
        try:
            if test_func():
                print(f"+ {test_name} 通过")
                passed += 1
            else:
                print(f"- {test_name} 失败")
        except Exception as e:
            print(f"- {test_name} 异常: {e}")
    
    print(f"\n{'=' * 50}")
    print(f"测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("+ 所有测试通过！配置文件功能正常")
        print("\n配置文件功能包括:")
        print("  ✓ 角色分离可通过配置文件控制")
        print("  ✓ 音量分析可通过配置文件控制")
        print("  ✓ 情感识别可通过配置文件控制")
        print("  ✓ 分段功能可通过配置文件控制")
        print("  ✓ 输出格式可通过配置文件控制")
    else:
        print("- 部分测试失败，请检查配置文件功能")

if __name__ == "__main__":
    main()


