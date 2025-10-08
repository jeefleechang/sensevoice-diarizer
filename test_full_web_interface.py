#!/usr/bin/env python3
"""
测试完整版Web界面功能
包含高级说话人分离方法
"""

import requests
import os
import time
import json

def test_full_web_interface():
    """测试完整版Web界面功能"""
    print("=== 测试完整版Web界面功能 ===")
    
    # 测试音频文件
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.180_5090-18602479552-20230713172426.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return
    
    # 测试的方法列表
    methods_to_test = ['keyword_matching', 'hybrid', 'advanced']
    
    for method in methods_to_test:
        print(f"\n=== 测试方法: {method} ===")
        
        try:
            # 1. 测试主页访问
            print(f"+ 测试主页访问...")
            response = requests.get("http://127.0.0.1:5000", timeout=10)
            if response.status_code == 200:
                print(f"  [OK] 主页访问成功")
            else:
                print(f"  [ERROR] 主页访问失败: {response.status_code}")
                continue
            
            # 2. 测试音频上传和转写
            print(f"+ 测试音频上传和转写 (方法: {method})...")
            
            with open(test_audio, 'rb') as f:
                files = {'file': f}
                data = {
                    'method': method,
                    'output_format': 'all'
                }
                
                print(f"  + 发送转写请求...")
                start_time = time.time()
                
                response = requests.post(
                    "http://127.0.0.1:5000/api/transcribe",
                    files=files,
                    data=data,
                    timeout=120  # 增加超时时间，高级方法可能需要更长时间
                )
                
                end_time = time.time()
                processing_time = end_time - start_time
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    print(f"  [OK] 转写成功!")
                    print(f"    任务ID: {result.get('task_id')}")
                    print(f"    方法: {result.get('method_name')}")
                    print(f"    分段数: {result.get('total_segments')}")
                    print(f"    说话人: {', '.join(result.get('speakers', []))}")
                    print(f"    音频时长: {result.get('audio_duration', 0):.2f}秒")
                    print(f"    平均音量: {result.get('avg_volume', 0):.1f}%")
                    print(f"    情感识别: {', '.join(result.get('emotions', []))}")
                    print(f"    处理时间: {processing_time:.2f}秒")
                    
                    # 测试文件下载
                    files = result.get('files', {})
                    if files:
                        print(f"\n  + 测试文件下载...")
                        
                        for format_type, url in files.items():
                            try:
                                download_response = requests.get(f"http://127.0.0.1:5000{url}", timeout=10)
                                if download_response.status_code == 200:
                                    print(f"    [OK] {format_type.upper()}格式下载成功")
                                    
                                    # 如果是JSON文件，检查内容
                                    if format_type == 'json':
                                        try:
                                            json_data = download_response.json()
                                            segments = json_data.get('segments', [])
                                            text_segments = [seg for seg in segments if seg.get('text', '').strip()]
                                            print(f"    [INFO] JSON包含 {len(segments)} 个分段，其中 {len(text_segments)} 个有文本")
                                        except:
                                            print(f"    [WARNING] JSON文件格式可能有问题")
                                else:
                                    print(f"    [ERROR] {format_type.upper()}格式下载失败: {download_response.status_code}")
                            except Exception as e:
                                print(f"    [ERROR] {format_type.upper()}格式下载异常: {e}")
                    else:
                        print(f"  [WARNING] 没有生成下载文件")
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
            print(f"  [ERROR] 请求超时")
        except requests.exceptions.ConnectionError:
            print(f"  [ERROR] 连接失败，请确保Web界面正在运行")
        except Exception as e:
            print(f"  [ERROR] 测试异常: {e}")
        
        # 方法间等待
        if method != methods_to_test[-1]:
            print(f"  + 等待3秒后测试下一个方法...")
            time.sleep(3)

def test_method_comparison():
    """测试方法对比"""
    print(f"\n=== 方法对比测试 ===")
    
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.180_5090-18602479552-20230713172426.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return
    
    results = {}
    
    for method in ['keyword_matching', 'hybrid']:  # 先测试稳定的方法
        print(f"\n+ 测试方法: {method}")
        
        try:
            with open(test_audio, 'rb') as f:
                files = {'file': f}
                data = {'method': method, 'output_format': 'json'}
                
                start_time = time.time()
                response = requests.post(
                    "http://127.0.0.1:5000/api/transcribe",
                    files=files,
                    data=data,
                    timeout=60
                )
                end_time = time.time()
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    results[method] = {
                        'success': True,
                        'segments': result.get('total_segments', 0),
                        'speakers': result.get('speakers', []),
                        'processing_time': end_time - start_time,
                        'emotions': result.get('emotions', [])
                    }
                    print(f"  [OK] {method}: {result.get('total_segments', 0)} 分段, {len(result.get('speakers', []))} 说话人")
                else:
                    results[method] = {'success': False, 'error': result.get('error')}
                    print(f"  [ERROR] {method}: {result.get('error')}")
            else:
                results[method] = {'success': False, 'error': f'HTTP {response.status_code}'}
                print(f"  [ERROR] {method}: HTTP {response.status_code}")
                
        except Exception as e:
            results[method] = {'success': False, 'error': str(e)}
            print(f"  [ERROR] {method}: {e}")
    
    # 输出对比结果
    print(f"\n=== 方法对比结果 ===")
    for method, result in results.items():
        if result.get('success'):
            print(f"{method}:")
            print(f"  分段数: {result.get('segments', 0)}")
            print(f"  说话人: {', '.join(result.get('speakers', []))}")
            print(f"  处理时间: {result.get('processing_time', 0):.2f}秒")
            print(f"  情感: {', '.join(result.get('emotions', []))}")
        else:
            print(f"{method}: [ERROR] {result.get('error')}")

def test_simple_request():
    """测试简单请求"""
    print("\n=== 测试简单请求 ===")
    
    try:
        response = requests.get("http://127.0.0.1:5000", timeout=5)
        print(f"+ 状态码: {response.status_code}")
        print(f"+ 响应长度: {len(response.text)} 字符")
        print(f"+ 内容类型: {response.headers.get('Content-Type', 'N/A')}")
        
        if "说话人分离服务" in response.text and "完整版" in response.text:
            print("+ [OK] 页面内容正确 (完整版)")
        else:
            print("+ [WARNING] 页面内容可能有问题")
            
    except Exception as e:
        print(f"- 简单请求失败: {e}")

def main():
    """主函数"""
    print("=== 完整版Web界面功能测试 ===")
    
    # 等待服务启动
    print("+ 等待服务启动...")
    time.sleep(2)
    
    # 测试简单请求
    test_simple_request()
    
    # 测试完整功能
    test_full_web_interface()
    
    # 测试方法对比
    test_method_comparison()
    
    print(f"\n=== 测试完成 ===")
    print("+ 如果所有测试都通过，说明完整版Web界面工作正常")
    print("+ 现在可以正常使用浏览器访问 http://127.0.0.1:5000")
    print("+ 支持的方法: keyword_matching, hybrid, advanced")

if __name__ == "__main__":
    main()
