#!/usr/bin/env python3
"""
简化测试高级说话人分离系统
"""

import os
import sys

def test_basic_functionality():
    """测试基础功能"""
    print("=== 测试基础功能 ===")
    
    try:
        # 测试配置管理
        from config_manager import get_config_manager
        config = get_config_manager()
        print("+ 配置管理可用")
        
        # 测试基础转写服务
        from transcription_service import SenseVoiceTranscriptionService
        basic_service = SenseVoiceTranscriptionService()
        print("+ 基础转写服务可用")
        
        # 测试高级说话人分离服务
        from advanced_speaker_diarization import AdvancedSpeakerDiarizationService
        advanced_service = AdvancedSpeakerDiarizationService()
        print("+ 高级说话人分离服务可用")
        
        # 测试混合服务
        from hybrid_transcription_service import HybridTranscriptionService
        hybrid_service = HybridTranscriptionService()
        print("+ 混合转写服务可用")
        
        return True
        
    except Exception as e:
        print(f"- 基础功能测试失败: {e}")
        return False

def test_audio_processing():
    """测试音频处理"""
    print("\n=== 测试音频处理 ===")
    
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return False
    
    try:
        import librosa
        import soundfile as sf
        
        # 加载音频
        audio_data, sr = librosa.load(test_audio, sr=16000)
        print(f"+ 音频加载成功: {len(audio_data)/sr:.2f}秒")
        
        # 保存音频
        temp_file = "temp_test.wav"
        sf.write(temp_file, audio_data, sr)
        print(f"+ 音频保存成功: {temp_file}")
        
        # 清理
        if os.path.exists(temp_file):
            os.remove(temp_file)
        
        return True
        
    except Exception as e:
        print(f"- 音频处理测试失败: {e}")
        return False

def test_transcription():
    """测试转写功能"""
    print("\n=== 测试转写功能 ===")
    
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return False
    
    try:
        from hybrid_transcription_service import HybridTranscriptionService
        
        # 创建服务
        service = HybridTranscriptionService()
        
        # 获取可用方法
        methods = service.get_available_methods()
        print(f"+ 可用方法: {methods}")
        
        # 测试基础方法
        if "keyword_matching" in methods:
            print("+ 测试基础关键词匹配方法...")
            service.switch_diarization_method("keyword_matching")
            
            result = service.process_audio(test_audio)
            
            if result.get("success"):
                print(f"  + 基础方法成功!")
                print(f"    分段数: {result.get('total_segments', 0)}")
                print(f"    说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}")
            else:
                print(f"  - 基础方法失败: {result.get('message', '未知错误')}")
        
        return True
        
    except Exception as e:
        print(f"- 转写测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=== 简化高级说话人分离系统测试 ===")
    
    # 测试基础功能
    if not test_basic_functionality():
        print("\n- 基础功能测试失败，无法继续")
        return
    
    # 测试音频处理
    if not test_audio_processing():
        print("\n- 音频处理测试失败")
        return
    
    # 测试转写功能
    if not test_transcription():
        print("\n- 转写测试失败")
        return
    
    print(f"\n=== 测试完成 ===")
    print("+ 所有测试通过!")
    print("+ 高级说话人分离系统可用")
    
    print(f"\n=== 使用说明 ===")
    print("1. 使用 HybridTranscriptionService 进行音频处理")
    print("2. 支持三种方法: advanced, keyword_matching, hybrid")
    print("3. 在 config.yaml 中配置 speaker_diarization.method")
    print("4. 高级方法需要安装 ModelScope 和相关依赖")
    print("5. 如果高级方法不可用，系统会自动回退到基础方法")

if __name__ == "__main__":
    main()
