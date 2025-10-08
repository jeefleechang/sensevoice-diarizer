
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
