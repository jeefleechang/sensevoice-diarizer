#!/usr/bin/env python3
"""
简洁的说话人分离API客户端示例
"""

import requests
import os

def transcribe_audio_simple(audio_file_path: str, method: str = "hybrid"):
    """
    简单的音频转写函数
    
    参数:
        audio_file_path: 音频文件路径
        method: 说话人分离方法 (advanced/keyword_matching/hybrid)
    
    返回:
        转写结果字典
    """
    api_url = "http://127.0.0.1:5000/api/transcribe"
    
    if not os.path.exists(audio_file_path):
        return {"error": f"文件不存在: {audio_file_path}"}
    
    try:
        with open(audio_file_path, 'rb') as f:
            files = {'file': (os.path.basename(audio_file_path), f, 'audio/mpeg')}
            data = {'method': method, 'output_format': 'all'}
            
            response = requests.post(api_url, files=files, data=data, timeout=300)
            
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                # 下载结果文件
                task_id = result.get('task_id')
                files = result.get('files', {})
                
                for format_type, url in files.items():
                    try:
                        file_response = requests.get(f"http://127.0.0.1:5000{url}")
                        if file_response.status_code == 200:
                            filename = f"{task_id}_result.{format_type}"
                            with open(filename, 'wb') as f:
                                f.write(file_response.content)
                            print(f"✅ 已保存: {filename}")
                    except Exception as e:
                        print(f"❌ 下载{format_type}文件失败: {e}")
                
                return result
            else:
                return {"error": result.get('error')}
        else:
            return {"error": f"HTTP {response.status_code}"}
            
    except Exception as e:
        return {"error": str(e)}

# 使用示例
if __name__ == "__main__":
    # 测试音频文件
    audio_file = "C:\\Users\\dasongge\\Desktop\\都杨录音\\132.194.32.180_5090-18602479552-20230713172426.mp3"
    
    print("=== 简单API调用示例 ===")
    print(f"转写文件: {os.path.basename(audio_file)}")
    
    # 调用转写
    result = transcribe_audio_simple(audio_file, method="hybrid")
    
    if "error" in result:
        print(f"❌ 转写失败: {result['error']}")
    else:
        print("✅ 转写成功!")
        print(f"任务ID: {result.get('task_id')}")
        print(f"分段数: {result.get('total_segments')}")
        print(f"说话人: {', '.join(result.get('speakers', []))}")
        print(f"音频时长: {result.get('audio_duration', 0):.2f}秒")
