#!/usr/bin/env python3
"""
快速调用说话人分离API的简单脚本
"""

import requests
import os
import sys

def quick_transcribe(audio_file, method="hybrid"):
    """快速转写音频文件"""
    
    # API配置
    api_url = "http://127.0.0.1:5000/api/transcribe"
    
    # 检查文件是否存在
    if not os.path.exists(audio_file):
        print(f"错误: 文件不存在 - {audio_file}")
        return False
    
    print(f"开始转写: {os.path.basename(audio_file)}")
    print(f"使用方法: {method}")
    
    try:
        # 发送请求
        with open(audio_file, 'rb') as f:
            files = {'file': (os.path.basename(audio_file), f, 'audio/mpeg')}
            data = {'method': method, 'output_format': 'all'}
            
            print("正在处理...")
            response = requests.post(api_url, files=files, data=data, timeout=300)
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get('success'):
                print("转写成功!")
                print(f"任务ID: {result.get('task_id')}")
                print(f"分段数: {result.get('total_segments')}")
                print(f"说话人: {', '.join(result.get('speakers', []))}")
                print(f"音频时长: {result.get('audio_duration', 0):.2f}秒")
                
                # 下载结果文件
                task_id = result.get('task_id')
                files = result.get('files', {})
                
                print("\n下载结果文件:")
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
                
                return True
            else:
                print(f"转写失败: {result.get('error')}")
                return False
        else:
            print(f"请求失败: HTTP {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("连接失败: 请确保API服务正在运行")
        print("启动命令: python web_interface_full.py")
        return False
    except requests.exceptions.Timeout:
        print("请求超时: 音频文件可能过大或处理时间过长")
        return False
    except Exception as e:
        print(f"处理异常: {e}")
        return False

def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法: python quick_api_client.py <音频文件路径> [方法]")
        print("")
        print("参数:")
        print("  音频文件路径  - 要转写的音频文件")
        print("  方法         - 说话人分离方法 (可选)")
        print("                advanced: 高级方法")
        print("                keyword_matching: 关键词匹配")
        print("                hybrid: 混合方法 (默认)")
        print("")
        print("示例:")
        print("  python quick_api_client.py audio.mp3")
        print("  python quick_api_client.py audio.mp3 hybrid")
        print("  python quick_api_client.py audio.mp3 advanced")
        sys.exit(1)
    
    audio_file = sys.argv[1]
    method = sys.argv[2] if len(sys.argv) > 2 else "hybrid"
    
    # 验证方法参数
    valid_methods = ['advanced', 'keyword_matching', 'hybrid']
    if method not in valid_methods:
        print(f"错误: 无效的方法 '{method}'")
        print(f"支持的方法: {', '.join(valid_methods)}")
        sys.exit(1)
    
    # 执行转写
    success = quick_transcribe(audio_file, method)
    
    if success:
        print("\n[SUCCESS] 转写完成!")
    else:
        print("\n[ERROR] 转写失败!")
        sys.exit(1)

if __name__ == "__main__":
    main()
