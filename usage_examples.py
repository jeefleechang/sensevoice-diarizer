"""
SenseVoice音频转写服务使用示例
演示如何使用API和命令行接口
"""

import os
import requests
import json
from pathlib import Path

def test_command_line_interface():
    """测试命令行接口"""
    print("=== 测试命令行接口 ===")
    
    # 测试音频文件路径
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.158_5090-18841572853-20230730144139.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return False
    
    # 构建命令
    cmd = f'python transcription_service.py "{test_audio}" -o test_output'
    
    print(f"执行命令: {cmd}")
    print("请手动运行上述命令进行测试")
    
    return True

def test_api_interface():
    """测试API接口"""
    print("\n=== 测试API接口 ===")
    
    # API服务器地址
    api_base = "http://localhost:5000"
    
    # 测试健康检查
    try:
        response = requests.get(f"{api_base}/health", timeout=5)
        if response.status_code == 200:
            print("+ API服务健康检查通过")
            print(f"  响应: {response.json()}")
        else:
            print(f"- API服务健康检查失败: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"- 无法连接到API服务: {e}")
        print("请先启动API服务: python api_server.py")
        return False
    
    # 测试配置接口
    try:
        response = requests.get(f"{api_base}/config")
        if response.status_code == 200:
            print("+ 配置接口测试通过")
            config = response.json()
            print(f"  模型路径: {config.get('model_path')}")
            print(f"  支持格式: {config.get('supported_formats')}")
        else:
            print(f"- 配置接口测试失败: {response.status_code}")
    except Exception as e:
        print(f"- 配置接口测试异常: {e}")
    
    # 测试文件列表接口
    try:
        response = requests.get(f"{api_base}/files")
        if response.status_code == 200:
            print("+ 文件列表接口测试通过")
            files = response.json().get('files', [])
            print(f"  当前文件数量: {len(files)}")
        else:
            print(f"- 文件列表接口测试失败: {response.status_code}")
    except Exception as e:
        print(f"- 文件列表接口测试异常: {e}")
    
    return True

def test_file_path_transcription():
    """测试文件路径转写"""
    print("\n=== 测试文件路径转写 ===")
    
    api_base = "http://localhost:5000"
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.158_5090-18841572853-20230730144139.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return False
    
    # 准备请求数据
    data = {
        "audio_path": test_audio,
        "output_dir": "api_test_output"
    }
    
    try:
        print("发送转写请求...")
        response = requests.post(
            f"{api_base}/transcribe/path",
            json=data,
            timeout=300  # 5分钟超时
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("+ 文件路径转写成功")
                print(f"  总分段数: {result['statistics']['total_segments']}")
                print(f"  说话人: {list(result['statistics']['speakers'].keys())}")
                print(f"  平均音量: {result['statistics']['avg_volume_level']}%")
                print(f"  生成文件: {list(result['files'].keys())}")
                return True
            else:
                print(f"- 转写失败: {result.get('message')}")
                return False
        else:
            print(f"- 请求失败: {response.status_code}")
            print(f"  响应: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("- 请求超时，转写可能需要更长时间")
        return False
    except Exception as e:
        print(f"- 请求异常: {e}")
        return False

def test_file_upload_transcription():
    """测试文件上传转写"""
    print("\n=== 测试文件上传转写 ===")
    
    api_base = "http://localhost:5000"
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.158_5090-18841572853-20230730144139.mp3"
    
    if not os.path.exists(test_audio):
        print(f"- 测试音频文件不存在: {test_audio}")
        return False
    
    try:
        print("上传文件进行转写...")
        
        with open(test_audio, 'rb') as f:
            files = {'audio_file': f}
            data = {'output_dir': 'upload_test_output'}
            
            response = requests.post(
                f"{api_base}/transcribe",
                files=files,
                data=data,
                timeout=300  # 5分钟超时
            )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print("+ 文件上传转写成功")
                print(f"  总分段数: {result['statistics']['total_segments']}")
                print(f"  说话人: {list(result['statistics']['speakers'].keys())}")
                print(f"  平均音量: {result['statistics']['avg_volume_level']}%")
                print(f"  生成文件: {list(result['files'].keys())}")
                return True
            else:
                print(f"- 转写失败: {result.get('message')}")
                return False
        else:
            print(f"- 请求失败: {response.status_code}")
            print(f"  响应: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("- 请求超时，转写可能需要更长时间")
        return False
    except Exception as e:
        print(f"- 请求异常: {e}")
        return False

def create_api_client_example():
    """创建API客户端示例"""
    print("\n=== 创建API客户端示例 ===")
    
    client_code = '''
"""
SenseVoice音频转写API客户端示例
"""

import requests
import json
from pathlib import Path

class SenseVoiceAPIClient:
    """SenseVoice API客户端"""
    
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
    
    def health_check(self):
        """健康检查"""
        try:
            response = requests.get(f"{self.base_url}/health")
            return response.status_code == 200, response.json()
        except Exception as e:
            return False, {"error": str(e)}
    
    def transcribe_by_path(self, audio_path, output_dir="transcription_results"):
        """通过文件路径转写"""
        data = {
            "audio_path": audio_path,
            "output_dir": output_dir
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/transcribe/path",
                json=data,
                timeout=300
            )
            return response.status_code == 200, response.json()
        except Exception as e:
            return False, {"error": str(e)}
    
    def transcribe_by_upload(self, audio_file_path, output_dir="transcription_results"):
        """通过文件上传转写"""
        try:
            with open(audio_file_path, 'rb') as f:
                files = {'audio_file': f}
                data = {'output_dir': output_dir}
                
                response = requests.post(
                    f"{self.base_url}/transcribe",
                    files=files,
                    data=data,
                    timeout=300
                )
            return response.status_code == 200, response.json()
        except Exception as e:
            return False, {"error": str(e)}
    
    def list_files(self, output_dir="transcription_results"):
        """列出生成的文件"""
        try:
            response = requests.get(f"{self.base_url}/files", params={"output_dir": output_dir})
            return response.status_code == 200, response.json()
        except Exception as e:
            return False, {"error": str(e)}
    
    def download_file(self, filename, save_path=None):
        """下载文件"""
        try:
            response = requests.get(f"{self.base_url}/download/{filename}")
            if response.status_code == 200:
                if save_path is None:
                    save_path = filename
                
                with open(save_path, 'wb') as f:
                    f.write(response.content)
                return True, {"message": f"文件已保存到: {save_path}"}
            else:
                return False, {"error": f"下载失败: {response.status_code}"}
        except Exception as e:
            return False, {"error": str(e)}

# 使用示例
if __name__ == "__main__":
    # 创建客户端
    client = SenseVoiceAPIClient()
    
    # 健康检查
    success, result = client.health_check()
    if success:
        print("API服务正常")
    else:
        print(f"API服务异常: {result}")
        exit(1)
    
    # 转写音频
    audio_file = "your_audio_file.mp3"
    success, result = client.transcribe_by_path(audio_file)
    
    if success and result.get("success"):
        print("转写成功!")
        print(f"分段数: {result['statistics']['total_segments']}")
        print(f"说话人: {list(result['statistics']['speakers'].keys())}")
    else:
        print(f"转写失败: {result.get('message', '未知错误')}")
'''
    
    with open("api_client_example.py", "w", encoding="utf-8") as f:
        f.write(client_code)
    
    print("+ API客户端示例已创建: api_client_example.py")

def main():
    """主函数"""
    print("SenseVoice音频转写服务使用示例")
    print("=" * 60)
    
    # 测试命令行接口
    test_command_line_interface()
    
    # 测试API接口
    test_api_interface()
    
    # 创建API客户端示例
    create_api_client_example()
    
    print("\n=== 使用说明 ===")
    print("1. 命令行接口:")
    print("   python transcription_service.py <音频文件路径> -o <输出目录>")
    print()
    print("2. API接口:")
    print("   python api_server.py  # 启动API服务")
    print("   然后使用HTTP请求调用接口")
    print()
    print("3. 配置文件:")
    print("   python config_manager.py  # 管理配置")
    print()
    print("4. API客户端:")
    print("   python api_client_example.py  # 使用客户端示例")

if __name__ == "__main__":
    main()

