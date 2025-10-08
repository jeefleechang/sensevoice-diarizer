#!/usr/bin/env python3
"""
测试修复后的高级说话人分离系统
"""

import os
import sys
from pathlib import Path

def test_improved_system():
    """测试改进的系统"""
    print("=== 测试修复后的高级说话人分离系统 ===")
    
    # 测试音频文件
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.180_5090-18602479552-20230713172426.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return
    
    try:
        from hybrid_transcription_service import HybridTranscriptionService
        
        # 创建服务
        print("\n+ 初始化混合转写服务...")
        service = HybridTranscriptionService()
        
        # 获取可用方法
        methods = service.get_available_methods()
        print(f"可用方法: {methods}")
        
        # 测试高级方法
        if "advanced" in methods:
            print("\n+ 测试改进的高级说话人分离方法...")
            service.switch_diarization_method("advanced")
            
            result = service.process_audio(test_audio, "improved_output")
            
            if result.get("success"):
                print(f"+ 高级方法转写成功!")
                print(f"  分段数: {result.get('total_segments', 0)}")
                print(f"  说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}")
                print(f"  处理方法: {result.get('processing_method', 'N/A')}")
                
                # 检查转写文本
                segments = result.get('segments', [])
                text_segments = [seg for seg in segments if seg.get('text', '').strip()]
                
                print(f"  有文本的分段: {len(text_segments)}/{len(segments)}")
                
                if text_segments:
                    print(f"\n前3个有文本的分段:")
                    for i, seg in enumerate(text_segments[:3]):
                        print(f"  分段 {seg.get('segment_id', i+1)}:")
                        print(f"    说话人: {seg.get('speaker', 'UNKNOWN')}")
                        print(f"    时间: {seg.get('start_time', 0):.2f}s - {seg.get('end_time', 0):.2f}s")
                        print(f"    文本: {seg.get('text', '')[:50]}...")
                        print(f"    情感: {seg.get('emotion', 'UNKNOWN')}")
                        print(f"    音量: {seg.get('volume_info', {}).get('volume_description', 'N/A')}")
                        print()
                else:
                    print("  - 没有找到有文本的分段")
                
                # 检查原始转写文本
                raw_text = result.get('raw_transcription', '')
                if raw_text:
                    print(f"  原始转写文本长度: {len(raw_text)} 字符")
                    print(f"  原始转写文本预览: {raw_text[:100]}...")
                else:
                    print("  - 没有原始转写文本")
                
            else:
                print(f"- 高级方法失败: {result.get('message', '未知错误')}")
        
        # 测试混合方法
        if "hybrid" in methods:
            print("\n+ 测试混合方法...")
            service.switch_diarization_method("hybrid")
            
            result = service.process_audio(test_audio, "hybrid_improved_output")
            
            if result.get("success"):
                print(f"+ 混合方法转写成功!")
                print(f"  分段数: {result.get('total_segments', 0)}")
                print(f"  说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}")
                print(f"  处理方法: {result.get('processing_method', 'N/A')}")
                
                # 检查转写文本
                segments = result.get('segments', [])
                text_segments = [seg for seg in segments if seg.get('text', '').strip()]
                
                print(f"  有文本的分段: {len(text_segments)}/{len(segments)}")
                
                if text_segments:
                    print(f"\n前3个有文本的分段:")
                    for i, seg in enumerate(text_segments[:3]):
                        print(f"  分段 {seg.get('segment_id', i+1)}:")
                        print(f"    说话人: {seg.get('speaker', 'UNKNOWN')}")
                        print(f"    时间: {seg.get('start_time', 0):.2f}s - {seg.get('end_time', 0):.2f}s")
                        print(f"    文本: {seg.get('text', '')[:50]}...")
                        print(f"    情感: {seg.get('emotion', 'UNKNOWN')}")
                        print(f"    音量: {seg.get('volume_info', {}).get('volume_description', 'N/A')}")
                        print()
            else:
                print(f"- 混合方法失败: {result.get('message', '未知错误')}")
        
        # 测试基础方法作为对比
        if "keyword_matching" in methods:
            print("\n+ 测试基础关键词匹配方法作为对比...")
            service.switch_diarization_method("keyword_matching")
            
            result = service.process_audio(test_audio, "basic_comparison_output")
            
            if result.get("success"):
                print(f"+ 基础方法转写成功!")
                print(f"  分段数: {result.get('total_segments', 0)}")
                print(f"  说话人: {list(result.get('statistics', {}).get('speakers', {}).keys())}")
                print(f"  处理方法: {result.get('processing_method', 'N/A')}")
                
                # 检查转写文本
                segments = result.get('segments', [])
                text_segments = [seg for seg in segments if seg.get('text', '').strip()]
                
                print(f"  有文本的分段: {len(text_segments)}/{len(segments)}")
                
                if text_segments:
                    print(f"\n前3个有文本的分段:")
                    for i, seg in enumerate(text_segments[:3]):
                        print(f"  分段 {seg.get('segment_id', i+1)}:")
                        print(f"    说话人: {seg.get('speaker', 'UNKNOWN')}")
                        print(f"    时间: {seg.get('start_time', 0):.2f}s - {seg.get('end_time', 0):.2f}s")
                        print(f"    文本: {seg.get('text', '')[:50]}...")
                        print(f"    情感: {seg.get('emotion', 'UNKNOWN')}")
                        print(f"    音量: {seg.get('volume_info', {}).get('volume_description', 'N/A')}")
                        print()
            else:
                print(f"- 基础方法失败: {result.get('message', '未知错误')}")
        
    except Exception as e:
        print(f"- 测试异常: {e}")
        import traceback
        traceback.print_exc()

def test_web_interface():
    """测试Web界面"""
    print("\n=== 测试Web界面 ===")
    
    try:
        from web_interface import app
        
        print("+ Web界面模块加载成功")
        print("+ 可以启动Web界面进行测试")
        print("+ 启动命令: python web_interface.py")
        print("+ 访问地址: http://localhost:5000")
        
    except Exception as e:
        print(f"- Web界面测试失败: {e}")

def main():
    """主函数"""
    print("=== 修复后的高级说话人分离系统测试 ===")
    
    # 测试改进的系统
    test_improved_system()
    
    # 测试Web界面
    test_web_interface()
    
    print(f"\n=== 测试完成 ===")
    print("+ 如果转写文本正常显示，说明修复成功")
    print("+ 可以通过Web界面进一步验证")
    print("+ 建议使用混合方法获得最佳效果")

if __name__ == "__main__":
    main()
