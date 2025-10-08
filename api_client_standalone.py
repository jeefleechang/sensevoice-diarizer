#!/usr/bin/env python3
"""
说话人分离API独立调用程序 - 非交互版
"""

import requests
import os
import sys
import json

def test_api_service():
    """测试API服务状态"""
    try:
        response = requests.get("http://127.0.0.1:5000/", timeout=5)
        if response.status_code == 200:
            print("[SUCCESS] API服务正常运行")
            return True
        else:
            print(f"[ERROR] API服务响应异常: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("[ERROR] 无法连接到API服务")
        print("[INFO] 请确保API服务正在运行:")
        print("       python web_interface_full.py")
        return False
    except Exception as e:
        print(f"[ERROR] 检查服务状态异常: {e}")
        return False

def transcribe_audio(audio_file_path, method="hybrid"):
    """转写音频文件"""
    
    # 检查文件是否存在
    if not os.path.exists(audio_file_path):
        print(f"[ERROR] 文件不存在: {audio_file_path}")
        return None
    
    print(f"[INFO] 开始转写: {os.path.basename(audio_file_path)}")
    print(f"[INFO] 使用方法: {method}")
    
    try:
        # 发送请求
        with open(audio_file_path, 'rb') as f:
            files = {'file': (os.path.basename(audio_file_path), f, 'audio/mpeg')}
            data = {'method': method, 'output_format': 'all'}
            
            print("[INFO] 发送请求到API服务...")
            response = requests.post(
                "http://127.0.0.1:5000/api/transcribe",
                files=files,
                data=data,
                timeout=300
            )
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get('success'):
                print("[SUCCESS] 转写成功!")
                print(f"[RESULT] 任务ID: {result.get('task_id')}")
                print(f"[RESULT] 方法: {result.get('method_name')}")
                print(f"[RESULT] 分段数: {result.get('total_segments')}")
                print(f"[RESULT] 说话人: {', '.join(result.get('speakers', []))}")
                print(f"[RESULT] 音频时长: {result.get('audio_duration', 0):.2f}秒")
                print(f"[RESULT] 平均音量: {result.get('avg_volume', 0):.1f}%")
                
                # 下载结果文件
                task_id = result.get('task_id')
                files = result.get('files', {})
                
                if files:
                    print(f"\n[DOWNLOAD] 下载结果文件:")
                    for format_type, url in files.items():
                        try:
                            file_response = requests.get(f"http://127.0.0.1:5000{url}")
                            if file_response.status_code == 200:
                                filename = f"{task_id}_result.{format_type}"
                                with open(filename, 'wb') as f:
                                    f.write(file_response.content)
                                print(f"  [OK] {filename}")
                            else:
                                print(f"  [ERROR] {format_type}格式下载失败")
                        except Exception as e:
                            print(f"  [ERROR] {format_type}格式下载异常: {e}")
                
                return result
            else:
                print(f"[ERROR] 转写失败: {result.get('error')}")
                return None
        else:
            print(f"[ERROR] 请求失败: HTTP {response.status_code}")
            return None
            
    except requests.exceptions.Timeout:
        print("[ERROR] 请求超时")
        return None
    except requests.exceptions.ConnectionError:
        print("[ERROR] 连接失败，请确保API服务正在运行")
        return None
    except Exception as e:
        print(f"[ERROR] 处理异常: {e}")
        return None

def main():
    """主函数"""
    print("=== 说话人分离API独立调用程序 ===")
    print()
    
    # 1. 检查API服务状态
    print("1. 检查API服务状态...")
    if not test_api_service():
        sys.exit(1)
    
    print()
    
    # 2. 获取音频文件路径
    if len(sys.argv) > 1:
        audio_file = sys.argv[1]
    else:
        print("用法: python api_client_standalone.py <音频文件路径> [方法]")
        print()
        print("参数:")
        print("  音频文件路径  - 要转写的音频文件")
        print("  方法         - 说话人分离方法 (可选)")
        print("                hybrid: 混合方法 (默认)")
        print("                advanced: 高级方法")
        print("                keyword_matching: 关键词匹配")
        print()
        print("示例:")
        print("  python api_client_standalone.py audio.mp3")
        print("  python api_client_standalone.py audio.mp3 hybrid")
        print("  python api_client_standalone.py audio.mp3 advanced")
        sys.exit(1)
    
    # 3. 选择说话人分离方法
    if len(sys.argv) > 2:
        method = sys.argv[2]
    else:
        method = "hybrid"
    
    print(f"2. 开始转写音频文件: {os.path.basename(audio_file)}")
    print(f"   使用方法: {method}")
    print()
    
    # 4. 执行转写
    result = transcribe_audio(audio_file, method)
    
    if result:
        print("\n[COMPLETE] 转写完成!")
        
        # 显示统计信息
        stats = result.get('statistics', {})
        if stats:
            print(f"\n[STATISTICS] 统计信息:")
            print(f"  情感类型: {', '.join(stats.get('emotions', []))}")
            speaker_counts = stats.get('speakers', {})
            if speaker_counts:
                print(f"  说话人分布: {speaker_counts}")
    else:
        print("\n[FAILED] 转写失败!")
        sys.exit(1)

if __name__ == "__main__":
    main()
