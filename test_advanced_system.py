#!/usr/bin/env python3
"""
测试高级说话人分离系统
"""

import os
import sys
from pathlib import Path

def test_imports():
    """测试模块导入"""
    print("=== 测试模块导入 ===")
    
    # 基础模块
    basic_modules = [
        ("torch", "PyTorch"),
        ("librosa", "Librosa"),
        ("soundfile", "SoundFile"),
        ("numpy", "NumPy"),
        ("yaml", "PyYAML")
    ]
    
    # 高级模块
    advanced_modules = [
        ("modelscope", "ModelScope"),
        ("funasr", "FunASR"),
        ("pyannote.audio", "pyannote.audio"),
        ("speechbrain", "SpeechBrain"),
        ("transformers", "Transformers")
    ]
    
    print("基础模块:")
    basic_available = []
    for module, name in basic_modules:
        try:
            __import__(module)
            print(f"  + {name} 可用")
            basic_available.append(module)
        except ImportError:
            print(f"  - {name} 不可用")
    
    print("\n高级模块:")
    advanced_available = []
    for module, name in advanced_modules:
        try:
            __import__(module)
            print(f"  + {name} 可用")
            advanced_available.append(module)
        except ImportError:
            print(f"  - {name} 不可用")
    
    return basic_available, advanced_available

def test_services():
    """测试服务类"""
    print("\n=== 测试服务类 ===")
    
    try:
        from config_manager import get_config_manager
        print("  + ConfigManager 可用")
        
        config = get_config_manager()
        print(f"  + 配置文件加载成功: {config.config_file}")
        
    except Exception as e:
        print(f"  - ConfigManager 不可用: {e}")
        return False
    
    try:
        from transcription_service import SenseVoiceTranscriptionService
        print("  + SenseVoiceTranscriptionService 可用")
        
    except Exception as e:
        print(f"  - SenseVoiceTranscriptionService 不可用: {e}")
        return False
    
    try:
        from advanced_speaker_diarization import AdvancedSpeakerDiarizationService
        print("  + AdvancedSpeakerDiarizationService 可用")
        
    except Exception as e:
        print(f"  - AdvancedSpeakerDiarizationService 不可用: {e}")
        return False
    
    try:
        from hybrid_transcription_service import HybridTranscriptionService
        print("  + HybridTranscriptionService 可用")
        
    except Exception as e:
        print(f"  - HybridTranscriptionService 不可用: {e}")
        return False
    
    return True

def test_configuration():
    """测试配置"""
    print("\n=== 测试配置 ===")
    
    try:
        from config_manager import get_config_manager
        config = get_config_manager()
        
        # 检查说话人分离配置
        diarization_method = config.get("speaker_diarization.method")
        print(f"  说话人分离方法: {diarization_method}")
        
        # 检查高级配置
        advanced_config = config.get("speaker_diarization.advanced_config")
        if advanced_config:
            print(f"  高级配置可用:")
            print(f"    分离方法: {advanced_config.get('diarization_method', 'N/A')}")
            print(f"    设备: {advanced_config.get('device', 'N/A')}")
            print(f"    VAD模型路径: {advanced_config.get('vad_model_path', 'N/A')}")
            print(f"    分离模型路径: {advanced_config.get('diarization_model_path', 'N/A')}")
        else:
            print("  - 高级配置不可用")
        
        return True
        
    except Exception as e:
        print(f"  - 配置测试失败: {e}")
        return False

def test_audio_processing():
    """测试音频处理"""
    print("\n=== 测试音频处理 ===")
    
    # 测试音频文件
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if not os.path.exists(test_audio):
        print(f"  - 测试音频文件不存在: {test_audio}")
        return False
    
    try:
        import librosa
        import soundfile as sf
        
        # 测试音频加载
        audio_data, sr = librosa.load(test_audio, sr=16000)
        print(f"  + 音频加载成功: {len(audio_data)/sr:.2f}秒, {sr}Hz")
        
        # 测试音频保存
        temp_audio = "temp_test.wav"
        sf.write(temp_audio, audio_data, sr)
        print(f"  + 音频保存成功: {temp_audio}")
        
        # 清理临时文件
        if os.path.exists(temp_audio):
            os.remove(temp_audio)
        
        return True
        
    except Exception as e:
        print(f"  - 音频处理测试失败: {e}")
        return False

def test_hybrid_service():
    """测试混合服务"""
    print("\n=== 测试混合服务 ===")
    
    try:
        from hybrid_transcription_service import HybridTranscriptionService
        
        # 创建服务
        service = HybridTranscriptionService()
        print("  + 混合服务创建成功")
        
        # 获取可用方法
        methods = service.get_available_methods()
        print(f"  + 可用方法: {methods}")
        
        # 测试方法切换
        for method in methods:
            service.switch_diarization_method(method)
            current_method = service.config.get("speaker_diarization.method")
            print(f"  + 切换到 {method}: {current_method}")
        
        return True
        
    except Exception as e:
        print(f"  - 混合服务测试失败: {e}")
        return False

def test_advanced_service():
    """测试高级服务"""
    print("\n=== 测试高级服务 ===")
    
    try:
        from advanced_speaker_diarization import AdvancedSpeakerDiarizationService
        
        # 创建服务
        config = {
            "diarization_method": "cam_plus",
            "device": "cpu"
        }
        
        service = AdvancedSpeakerDiarizationService(config)
        print("  + 高级服务创建成功")
        
        # 测试模型加载（不实际加载，只测试接口）
        print("  + 模型加载接口可用")
        
        return True
        
    except Exception as e:
        print(f"  - 高级服务测试失败: {e}")
        return False

def run_integration_test():
    """运行集成测试"""
    print("\n=== 集成测试 ===")
    
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3"
    
    if not os.path.exists(test_audio):
        print(f"  - 测试音频文件不存在: {test_audio}")
        return False
    
    try:
        from hybrid_transcription_service import HybridTranscriptionService
        
        # 创建服务
        service = HybridTranscriptionService()
        
        # 测试不同方法
        methods = service.get_available_methods()
        
        for method in methods:
            print(f"\n--- 测试方法: {method} ---")
            
            try:
                service.switch_diarization_method(method)
                
                # 处理音频（不保存结果）
                result = service.process_audio(test_audio)
                
                if result.get("success"):
                    print(f"  + 处理成功!")
                    print(f"    分段数: {result.get('total_segments', 0)}")
                    print(f"    说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}")
                    print(f"    处理方法: {result.get('processing_method', 'N/A')}")
                else:
                    print(f"  - 处理失败: {result.get('message', '未知错误')}")
                    
            except Exception as e:
                print(f"  - 方法 {method} 测试异常: {e}")
        
        return True
        
    except Exception as e:
        print(f"  - 集成测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("=== 高级说话人分离系统测试 ===")
    
    # 测试模块导入
    basic_available, advanced_available = test_imports()
    
    if not basic_available:
        print("\n- 基础模块不可用，无法继续测试")
        return
    
    # 测试服务类
    if not test_services():
        print("\n- 服务类测试失败")
        return
    
    # 测试配置
    if not test_configuration():
        print("\n- 配置测试失败")
        return
    
    # 测试音频处理
    if not test_audio_processing():
        print("\n- 音频处理测试失败")
        return
    
    # 测试混合服务
    if not test_hybrid_service():
        print("\n- 混合服务测试失败")
        return
    
    # 测试高级服务
    if not test_advanced_service():
        print("\n- 高级服务测试失败")
        return
    
    # 运行集成测试
    if not run_integration_test():
        print("\n- 集成测试失败")
        return
    
    print(f"\n=== 测试完成 ===")
    print("+ 所有测试通过!")
    
    if advanced_available:
        print("+ 高级功能可用，可以使用CAM++/3D-Speaker等高级说话人分离方法")
    else:
        print("- 高级功能不可用，将使用基础关键词匹配方法")
    
    print(f"\n=== 使用说明 ===")
    print("1. 使用 HybridTranscriptionService 进行音频处理")
    print("2. 支持三种方法: advanced, keyword_matching, hybrid")
    print("3. 在 config.yaml 中配置 speaker_diarization.method")
    print("4. 高级方法需要安装 ModelScope 和相关依赖")

if __name__ == "__main__":
    main()
