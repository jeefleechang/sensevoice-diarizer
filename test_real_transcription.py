"""
测试修复后的转写服务
验证是否使用真实的转写结果而不是硬编码文本
"""

import os
import sys
from transcription_service import SenseVoiceTranscriptionService

def test_real_transcription():
    """测试真实转写功能"""
    print("=== 测试真实转写功能 ===")
    
    # 检查是否有测试音频文件
    test_files = [
        r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3",
        r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.158_5090-18841572853-20230730144139.mp3",
        r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.180_5090-18602479552-20230713172426.mp3"
    ]
    
    test_file = None
    for file_path in test_files:
        if os.path.exists(file_path):
            test_file = file_path
            break
    
    if not test_file:
        print("- 未找到测试音频文件")
        print("请确保以下文件之一存在:")
        for file_path in test_files:
            print(f"  {file_path}")
        return False
    
    print(f"+ 使用测试文件: {test_file}")
    
    try:
        # 创建服务实例
        print("+ 创建转写服务实例...")
        service = SenseVoiceTranscriptionService()
        
        # 处理音频
        print("+ 开始处理音频...")
        result = service.process_audio(test_file, "test_real_output")
        
        if result["success"]:
            print("+ 转写成功!")
            print(f"  总分段数: {result['statistics']['total_segments']}")
            print(f"  说话人: {list(result['statistics']['speakers'].keys())}")
            print(f"  情感类型: {result['statistics']['emotions']}")
            print(f"  平均音量: {result['statistics']['avg_volume_level']}%")
            print(f"  音频时长: {result['statistics']['audio_duration']:.2f} 秒")
            
            # 检查生成的文件
            print("\n+ 生成的文件:")
            for file_type, file_path in result['files'].items():
                print(f"  {file_type}: {file_path}")
            
            # 读取JSON文件检查内容
            json_file = result['files'].get('json')
            if json_file and os.path.exists(json_file):
                print(f"\n+ 检查JSON文件内容: {json_file}")
                try:
                    import json
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    print(f"  总分段数: {data['total_segments']}")
                    print(f"  说话人分布: {data['speakers']}")
                    
                    # 检查第一个分段的内容
                    if data['segments']:
                        first_segment = data['segments'][0]
                        print(f"  第一分段内容: {first_segment['text'][:100]}...")
                        print(f"  第一分段说话人: {first_segment['speaker']}")
                        print(f"  第一分段情感: {first_segment['emotion']}")
                        
                        # 验证是否包含真实转写内容
                        text = first_segment['text']
                        if "拜" in text or "您好" in text or "中国联通" in text:
                            print("+ 检测到真实转写内容!")
                        else:
                            print("- 警告: 可能仍在使用硬编码内容")
                    
                except Exception as e:
                    print(f"- 读取JSON文件失败: {e}")
            
            return True
        else:
            print(f"- 转写失败: {result['message']}")
            return False
            
    except Exception as e:
        print(f"- 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_transcription_only():
    """仅测试转写功能，不进行完整处理"""
    print("\n=== 测试转写功能 ===")
    
    test_files = [
        r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.168_5060-13050150526-20230719140103.mp3",
        r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.158_5090-18841572853-20230730144139.mp3",
        r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.180_5090-18602479552-20230713172426.mp3"
    ]
    
    test_file = None
    for file_path in test_files:
        if os.path.exists(file_path):
            test_file = file_path
            break
    
    if not test_file:
        print("- 未找到测试音频文件")
        return False
    
    try:
        service = SenseVoiceTranscriptionService()
        
        # 仅测试转写
        print("+ 测试音频转写...")
        result = service.transcribe_audio(test_file)
        
        if result and result[0]:
            transcribed_text = result[0].get("text", "")
            print(f"+ 转写成功!")
            print(f"  转写文本长度: {len(transcribed_text)} 字符")
            print(f"  转写文本预览: {transcribed_text[:200]}...")
            
            # 检查是否包含预期内容
            if "拜" in transcribed_text or "您好" in transcribed_text or "中国联通" in transcribed_text:
                print("+ 检测到真实转写内容!")
                return True
            else:
                print("- 警告: 转写内容可能不正确")
                return False
        else:
            print("- 转写失败")
            return False
            
    except Exception as e:
        print(f"- 转写测试失败: {e}")
        return False

def main():
    """主函数"""
    print("SenseVoice转写服务 - 真实转写测试")
    print("=" * 60)
    
    # 测试转写功能
    transcription_success = test_transcription_only()
    
    if transcription_success:
        # 测试完整功能
        full_success = test_real_transcription()
        
        if full_success:
            print("\n+ 所有测试通过! 转写服务已修复，使用真实转写内容")
        else:
            print("\n- 完整功能测试失败")
    else:
        print("\n- 转写功能测试失败")
    
    print("\n=== 测试总结 ===")
    print("修复内容:")
    print("1. 删除了硬编码的文本内容")
    print("2. 使用SenseVoice真实转写结果")
    print("3. 智能说话人识别基于转写文本")
    print("4. 动态分段和音量分析")
    print("5. 支持多种音频文件格式")

if __name__ == "__main__":
    main()


