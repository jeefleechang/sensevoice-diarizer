#!/usr/bin/env python3
"""
说话人分离API使用指南和示例
"""

import requests
import json
import os
import time
from typing import Dict, Any, Optional

class SpeakerDiarizationAPI:
    """说话人分离API客户端"""
    
    def __init__(self, base_url: str = "http://127.0.0.1:5000"):
        """
        初始化API客户端
        
        参数:
            base_url: API服务地址
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        
    def transcribe_audio(self, 
                        audio_file_path: str, 
                        method: str = "hybrid",
                        output_format: str = "all") -> Dict[str, Any]:
        """
        转写音频文件
        
        参数:
            audio_file_path: 音频文件路径
            method: 说话人分离方法 (advanced/keyword_matching/hybrid)
            output_format: 输出格式 (json/txt/srt/all)
            
        返回:
            转写结果字典
        """
        if not os.path.exists(audio_file_path):
            return {"success": False, "error": f"音频文件不存在: {audio_file_path}"}
        
        try:
            # 准备文件和数据
            with open(audio_file_path, 'rb') as f:
                files = {
                    'file': (os.path.basename(audio_file_path), f, 'audio/mpeg')
                }
                data = {
                    'method': method,
                    'output_format': output_format
                }
                
                # 发送请求
                response = self.session.post(
                    f"{self.base_url}/api/transcribe",
                    files=files,
                    data=data,
                    timeout=300  # 5分钟超时
                )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    print(f"[OK] 转写成功!")
                    print(f"   任务ID: {result.get('task_id')}")
                    print(f"   方法: {result.get('method_name')}")
                    print(f"   分段数: {result.get('total_segments')}")
                    print(f"   说话人: {', '.join(result.get('speakers', []))}")
                    print(f"   音频时长: {result.get('audio_duration', 0):.2f}秒")
                    print(f"   平均音量: {result.get('avg_volume', 0):.1f}%")
                    
                    # 下载文件
                    if result.get('files'):
                        self._download_files(result['files'], result['task_id'])
                    
                    return result
                else:
                    print(f"[ERROR] 转写失败: {result.get('error')}")
                    return result
            else:
                print(f"[ERROR] 请求失败: {response.status_code}")
                try:
                    error_info = response.json()
                    return {"success": False, "error": error_info.get('error', '未知错误')}
                except:
                    return {"success": False, "error": f"HTTP {response.status_code}"}
                    
        except requests.exceptions.Timeout:
            return {"success": False, "error": "请求超时"}
        except requests.exceptions.ConnectionError:
            return {"success": False, "error": "连接失败，请确保API服务正在运行"}
        except Exception as e:
            return {"success": False, "error": f"请求异常: {str(e)}"}
    
    def _download_files(self, files: Dict[str, str], task_id: str):
        """下载转写结果文件"""
        print(f"\n[DOWNLOAD] 下载转写结果文件...")
        
        for format_type, url in files.items():
            try:
                response = self.session.get(f"{self.base_url}{url}", timeout=30)
                if response.status_code == 200:
                    # 保存文件
                    filename = f"{task_id}_result.{format_type}"
                    with open(filename, 'wb') as f:
                        f.write(response.content)
                    print(f"   [OK] {format_type.upper()}格式: {filename}")
                else:
                    print(f"   [ERROR] {format_type.upper()}格式下载失败: {response.status_code}")
            except Exception as e:
                print(f"   [ERROR] {format_type.upper()}格式下载异常: {e}")
    
    def get_service_info(self) -> Dict[str, Any]:
        """获取服务信息"""
        try:
            response = self.session.get(f"{self.base_url}/", timeout=10)
            if response.status_code == 200:
                return {"success": True, "status": "服务正常运行"}
            else:
                return {"success": False, "error": f"服务状态异常: {response.status_code}"}
        except Exception as e:
            return {"success": False, "error": f"无法连接到服务: {str(e)}"}

def demo_api_usage():
    """演示API使用方法"""
    print("=== 说话人分离API使用演示 ===\n")
    
    # 创建API客户端
    api = SpeakerDiarizationAPI("http://127.0.0.1:5000")
    
    # 1. 检查服务状态
    print("1. 检查服务状态...")
    service_info = api.get_service_info()
    if service_info.get('success'):
        print("   [OK] 服务正常运行")
    else:
        print(f"   [ERROR] 服务异常: {service_info.get('error')}")
        return
    
    # 2. 测试音频文件
    audio_file = "C:\\Users\\dasongge\\Desktop\\都杨录音\\132.194.32.180_5090-18602479552-20230713172426.mp3"
    if not os.path.exists(audio_file):
        print(f"   [ERROR] 测试音频文件不存在: {audio_file}")
        print("   请修改 audio_file 变量为实际存在的音频文件路径")
        return
    
    print(f"\n2. 测试音频文件: {os.path.basename(audio_file)}")
    
    # 3. 测试不同方法
    methods = [
        ("keyword_matching", "关键词匹配"),
        ("hybrid", "混合方法"),
        ("advanced", "高级方法")
    ]
    
    for method, method_name in methods:
        print(f"\n3. 测试 {method_name} ({method})...")
        
        result = api.transcribe_audio(
            audio_file_path=audio_file,
            method=method,
            output_format="all"
        )
        
        if result.get('success'):
            print(f"   [OK] {method_name} 转写成功")
            
            # 显示统计信息
            stats = result.get('statistics', {})
            print(f"   [STATS] 统计信息:")
            print(f"      - 总分段数: {result.get('total_segments', 0)}")
            print(f"      - 说话人: {', '.join(result.get('speakers', []))}")
            print(f"      - 情感类型: {', '.join(stats.get('emotions', []))}")
            print(f"      - 平均音量: {stats.get('avg_volume', 0):.1f}%")
            print(f"      - 音频时长: {stats.get('audio_duration', 0):.2f}秒")
            
            # 显示前3个分段
            segments = result.get('segments', [])
            if segments:
                print(f"   [PREVIEW] 前3个分段预览:")
                for i, seg in enumerate(segments[:3], 1):
                    print(f"      分段{i}: [{seg.get('speaker', 'UNKNOWN')}] {seg.get('text', '')[:50]}...")
        else:
            print(f"   [ERROR] {method_name} 转写失败: {result.get('error')}")
        
        print("-" * 60)

def batch_process_example():
    """批量处理示例"""
    print("\n=== 批量处理示例 ===\n")
    
    api = SpeakerDiarizationAPI()
    
    # 音频文件列表
    audio_files = [
        "C:\\Users\\dasongge\\Desktop\\都杨录音\\132.194.32.180_5090-18602479552-20230713172426.mp3",
        "C:\\Users\\dasongge\\Desktop\\都杨录音\\132.194.32.158_5090-18841572853-20230730144139.mp3",
        # 添加更多文件...
    ]
    
    results = []
    
    for i, audio_file in enumerate(audio_files, 1):
        if not os.path.exists(audio_file):
            print(f"[ERROR] 文件{i}不存在: {audio_file}")
            continue
            
        print(f"[PROCESS] 处理文件{i}: {os.path.basename(audio_file)}")
        
        result = api.transcribe_audio(
            audio_file_path=audio_file,
            method="hybrid",  # 使用混合方法
            output_format="json"  # 只生成JSON格式
        )
        
        if result.get('success'):
            results.append({
                'file': os.path.basename(audio_file),
                'task_id': result.get('task_id'),
                'segments': result.get('total_segments', 0),
                'speakers': result.get('speakers', []),
                'duration': result.get('audio_duration', 0)
            })
            print(f"   [OK] 处理完成")
        else:
            print(f"   [ERROR] 处理失败: {result.get('error')}")
        
        # 避免请求过于频繁
        time.sleep(1)
    
    # 输出批量处理结果
    print(f"\n[SUMMARY] 批量处理结果汇总:")
    print(f"   成功处理: {len(results)} 个文件")
    for result in results:
        print(f"   - {result['file']}: {result['segments']}分段, {len(result['speakers'])}个说话人, {result['duration']:.1f}秒")

if __name__ == "__main__":
    # 运行演示
    demo_api_usage()
    
    # 运行批量处理示例
    batch_process_example()
    
    print("\n[COMPLETE] API使用演示完成!")
    print("\n[GUIDE] 更多使用方法:")
    print("   1. 直接使用 SpeakerDiarizationAPI 类")
    print("   2. 调用 transcribe_audio() 方法进行转写")
    print("   3. 支持的方法: advanced, keyword_matching, hybrid")
    print("   4. 支持的格式: json, txt, srt, all")
    print("   5. 自动下载转写结果文件")
