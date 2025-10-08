#!/usr/bin/env python3
"""
测试修复后的Web界面
"""

import requests
import os
import time

def test_web_interface():
    """测试Web界面功能"""
    print("=== 测试修复后的Web界面 ===")
    
    # 测试音频文件
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.180_5090-18602479552-20230713172426.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return
    
    try:
        # 1. 测试主页访问
        print("\n+ 测试主页访问...")
        response = requests.get("http://127.0.0.1:5000", timeout=10)
        if response.status_code == 200:
            print("  [OK] 主页访问成功")
        else:
            print(f"  [ERROR] 主页访问失败: {response.status_code}")
            return
        
        # 2. 测试音频上传和转写
        print("\n+ 测试音频上传和转写...")
        
        with open(test_audio, 'rb') as f:
            files = {'file': f}
            data = {
                'method': 'keyword_matching',
                'output_format': 'all'
            }
            
            print("  + 发送转写请求...")
            response = requests.post(
                "http://127.0.0.1:5000/api/transcribe",
                files=files,
                data=data,
                timeout=60
            )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("  [OK] 转写成功!")
                print(f"    任务ID: {result.get('task_id')}")
                print(f"    方法: {result.get('method_name')}")
                print(f"    分段数: {result.get('total_segments')}")
                print(f"    说话人: {', '.join(result.get('speakers', []))}")
                print(f"    音频时长: {result.get('audio_duration', 0):.2f}秒")
                print(f"    平均音量: {result.get('avg_volume', 0):.1f}%")
                
                # 测试文件下载
                files = result.get('files', {})
                if files:
                    print(f"\n  + 测试文件下载...")
                    
                    for format_type, url in files.items():
                        try:
                            download_response = requests.get(f"http://127.0.0.1:5000{url}", timeout=10)
                            if download_response.status_code == 200:
                                print(f"    [OK] {format_type.upper()}格式下载成功")
                            else:
                                print(f"    [ERROR] {format_type.upper()}格式下载失败: {download_response.status_code}")
                        except Exception as e:
                            print(f"    [ERROR] {format_type.upper()}格式下载异常: {e}")
                else:
                    print("  [WARNING] 没有生成下载文件")
            else:
                print(f"  [ERROR] 转写失败: {result.get('error')}")
        else:
            print(f"  [ERROR] 请求失败: {response.status_code}")
            try:
                error_info = response.json()
                print(f"     错误信息: {error_info.get('error', '未知错误')}")
            except:
                print(f"     响应内容: {response.text[:200]}...")
        
    except requests.exceptions.Timeout:
        print("  [ERROR] 请求超时")
    except requests.exceptions.ConnectionError:
        print("  [ERROR] 连接失败，请确保Web界面正在运行")
    except Exception as e:
        print(f"  [ERROR] 测试异常: {e}")

def test_simple_request():
    """测试简单请求"""
    print("\n=== 测试简单请求 ===")
    
    try:
        response = requests.get("http://127.0.0.1:5000", timeout=5)
        print(f"+ 状态码: {response.status_code}")
        print(f"+ 响应长度: {len(response.text)} 字符")
        print(f"+ 内容类型: {response.headers.get('Content-Type', 'N/A')}")
        
        if "说话人分离服务" in response.text:
            print("+ [OK] 页面内容正确")
        else:
            print("+ [WARNING] 页面内容可能有问题")
            
    except Exception as e:
        print(f"- 简单请求失败: {e}")

def main():
    """主函数"""
    print("=== Web界面功能测试 ===")
    
    # 等待服务启动
    print("+ 等待服务启动...")
    time.sleep(2)
    
    # 测试简单请求
    test_simple_request()
    
    # 测试完整功能
    test_web_interface()
    
    print(f"\n=== 测试完成 ===")
    print("+ 如果所有测试都通过，说明Web界面修复成功")
    print("+ 现在可以正常使用浏览器访问 http://127.0.0.1:5000")

if __name__ == "__main__":
    main()
