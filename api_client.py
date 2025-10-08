#!/usr/bin/env python3
"""
独立的说话人分离API调用程序
支持命令行参数和交互式使用
"""

import requests
import os
import sys
import argparse
import json
import time
from typing import Dict, Any, Optional

class SpeakerDiarizationClient:
    """说话人分离API客户端"""
    
    def __init__(self, base_url: str = "http://127.0.0.1:5000"):
        """
        初始化API客户端
        
        参数:
            base_url: API服务地址
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        
    def check_service(self) -> bool:
        """检查服务是否可用"""
        try:
            response = self.session.get(f"{self.base_url}/", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def transcribe(self, audio_file_path: str, method: str = "hybrid", 
                   output_format: str = "all", save_files: bool = True) -> Dict[str, Any]:
        """
        转写音频文件
        
        参数:
            audio_file_path: 音频文件路径
            method: 说话人分离方法 (advanced/keyword_matching/hybrid)
            output_format: 输出格式 (json/txt/srt/all)
            save_files: 是否保存文件到本地
            
        返回:
            转写结果字典
        """
        if not os.path.exists(audio_file_path):
            return {"success": False, "error": f"音频文件不存在: {audio_file_path}"}
        
        print(f"[INFO] 开始转写: {os.path.basename(audio_file_path)}")
        print(f"[INFO] 使用方法: {method}")
        print(f"[INFO] 输出格式: {output_format}")
        
        try:
            with open(audio_file_path, 'rb') as f:
                files = {'file': (os.path.basename(audio_file_path), f, 'audio/mpeg')}
                data = {
                    'method': method,
                    'output_format': output_format
                }
                
                print("[INFO] 发送请求到API服务...")
                response = self.session.post(
                    f"{self.base_url}/api/transcribe",
                    files=files,
                    data=data,
                    timeout=300  # 5分钟超时
                )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    print("[SUCCESS] 转写成功!")
                    self._print_result_summary(result)
                    
                    # 下载文件
                    if save_files and result.get('files'):
                        self._download_files(result['files'], result['task_id'])
                    
                    return result
                else:
                    print(f"[ERROR] 转写失败: {result.get('error')}")
                    return result
            else:
                print(f"[ERROR] 请求失败: HTTP {response.status_code}")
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
    
    def _print_result_summary(self, result: Dict[str, Any]):
        """打印结果摘要"""
        print(f"[RESULT] 任务ID: {result.get('task_id')}")
        print(f"[RESULT] 方法: {result.get('method_name')}")
        print(f"[RESULT] 分段数: {result.get('total_segments')}")
        print(f"[RESULT] 说话人: {', '.join(result.get('speakers', []))}")
        print(f"[RESULT] 音频时长: {result.get('audio_duration', 0):.2f}秒")
        print(f"[RESULT] 平均音量: {result.get('avg_volume', 0):.1f}%")
        
        # 显示统计信息
        stats = result.get('statistics', {})
        if stats:
            print(f"[STATS] 情感类型: {', '.join(stats.get('emotions', []))}")
            speaker_counts = stats.get('speakers', {})
            if speaker_counts:
                print(f"[STATS] 说话人分布: {speaker_counts}")
    
    def _download_files(self, files: Dict[str, str], task_id: str):
        """下载转写结果文件"""
        print(f"[DOWNLOAD] 下载转写结果文件...")
        
        for format_type, url in files.items():
            try:
                response = self.session.get(f"{self.base_url}{url}", timeout=30)
                if response.status_code == 200:
                    filename = f"{task_id}_result.{format_type}"
                    with open(filename, 'wb') as f:
                        f.write(response.content)
                    print(f"[DOWNLOAD] 已保存: {filename}")
                else:
                    print(f"[ERROR] {format_type.upper()}格式下载失败: {response.status_code}")
            except Exception as e:
                print(f"[ERROR] {format_type.upper()}格式下载异常: {e}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='说话人分离API调用程序')
    parser.add_argument('audio_file', help='音频文件路径')
    parser.add_argument('-m', '--method', choices=['advanced', 'keyword_matching', 'hybrid'], 
                       default='hybrid', help='说话人分离方法 (默认: hybrid)')
    parser.add_argument('-f', '--format', choices=['json', 'txt', 'srt', 'all'], 
                       default='all', help='输出格式 (默认: all)')
    parser.add_argument('-u', '--url', default='http://127.0.0.1:5000', 
                       help='API服务地址 (默认: http://127.0.0.1:5000)')
    parser.add_argument('--no-save', action='store_true', 
                       help='不保存文件到本地')
    parser.add_argument('--interactive', action='store_true', 
                       help='交互式模式')
    
    args = parser.parse_args()
    
    # 创建客户端
    client = SpeakerDiarizationClient(args.url)
    
    # 检查服务状态
    print(f"[INFO] 检查API服务状态: {args.url}")
    if not client.check_service():
        print(f"[ERROR] API服务不可用: {args.url}")
        print("[INFO] 请确保API服务正在运行:")
        print("       python web_interface_full.py")
        sys.exit(1)
    
    print("[SUCCESS] API服务正常运行")
    
    if args.interactive:
        # 交互式模式
        interactive_mode(client)
    else:
        # 命令行模式
        result = client.transcribe(
            audio_file_path=args.audio_file,
            method=args.method,
            output_format=args.format,
            save_files=not args.no_save
        )
        
        if result.get('success'):
            print("\n[COMPLETE] 转写完成!")
        else:
            print(f"\n[FAILED] 转写失败: {result.get('error')}")
            sys.exit(1)

def interactive_mode(client: SpeakerDiarizationClient):
    """交互式模式"""
    print("\n=== 交互式说话人分离客户端 ===")
    print("输入 'help' 查看帮助，输入 'quit' 退出")
    
    while True:
        try:
            command = input("\n> ").strip()
            
            if command.lower() in ['quit', 'exit', 'q']:
                print("[INFO] 退出程序")
                break
            elif command.lower() == 'help':
                print_help()
            elif command.lower() == 'status':
                if client.check_service():
                    print("[SUCCESS] API服务正常运行")
                else:
                    print("[ERROR] API服务不可用")
            elif command.startswith('transcribe '):
                parts = command.split(' ', 1)
                if len(parts) < 2:
                    print("[ERROR] 请提供音频文件路径")
                    continue
                
                audio_file = parts[1].strip()
                if not os.path.exists(audio_file):
                    print(f"[ERROR] 文件不存在: {audio_file}")
                    continue
                
                # 询问参数
                method = input("说话人分离方法 (advanced/keyword_matching/hybrid) [hybrid]: ").strip() or "hybrid"
                output_format = input("输出格式 (json/txt/srt/all) [all]: ").strip() or "all"
                
                result = client.transcribe(audio_file, method, output_format)
                
                if result.get('success'):
                    print("\n[SUCCESS] 转写完成!")
                else:
                    print(f"\n[ERROR] 转写失败: {result.get('error')}")
            else:
                print("[ERROR] 未知命令，输入 'help' 查看帮助")
                
        except KeyboardInterrupt:
            print("\n[INFO] 退出程序")
            break
        except Exception as e:
            print(f"[ERROR] 异常: {e}")

def print_help():
    """打印帮助信息"""
    print("""
可用命令:
  transcribe <音频文件路径>  - 转写音频文件
  status                   - 检查API服务状态
  help                     - 显示此帮助信息
  quit/exit/q              - 退出程序

示例:
  transcribe audio.mp3
  transcribe /path/to/audio.wav
""")

if __name__ == "__main__":
    main()
