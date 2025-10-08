# 说话人分离API使用总结

## 🎯 快速开始

### 1. 服务地址
```
http://127.0.0.1:5000
```

### 2. API端点
```
POST /api/transcribe
```

### 3. 最简单的使用方式

```python
import requests

# 转写音频文件
def transcribe_audio(audio_file_path, method="hybrid"):
    api_url = "http://127.0.0.1:5000/api/transcribe"
    
    with open(audio_file_path, 'rb') as f:
        files = {'file': (os.path.basename(audio_file_path), f, 'audio/mpeg')}
        data = {'method': method, 'output_format': 'all'}
        
        response = requests.post(api_url, files=files, data=data, timeout=300)
    
    return response.json()

# 使用示例
result = transcribe_audio("audio.mp3", method="hybrid")
if result.get('success'):
    print(f"转写成功! 任务ID: {result['task_id']}")
    print(f"分段数: {result['total_segments']}")
    print(f"说话人: {', '.join(result['speakers'])}")
```

## 📋 支持的参数

### 说话人分离方法 (method)
- `advanced`: 高级方法 - 使用CAM++/3D-Speaker深度学习模型
- `keyword_matching`: 关键词匹配 - 基于预定义关键词进行角色识别  
- `hybrid`: 混合方法 - 优先使用高级方法，失败时自动回退到关键词匹配

### 输出格式 (output_format)
- `json`: JSON格式
- `txt`: 文本格式
- `srt`: 字幕格式
- `all`: 所有格式

## 🔧 完整客户端类

```python
import requests
import os
from typing import Dict, Any

class SpeakerDiarizationAPI:
    def __init__(self, base_url="http://127.0.0.1:5000"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def transcribe(self, audio_file_path: str, method: str = "hybrid") -> Dict[str, Any]:
        """转写音频文件"""
        if not os.path.exists(audio_file_path):
            return {"success": False, "error": f"文件不存在: {audio_file_path}"}
        
        try:
            with open(audio_file_path, 'rb') as f:
                files = {'file': (os.path.basename(audio_file_path), f, 'audio/mpeg')}
                data = {'method': method, 'output_format': 'all'}
                
                response = self.session.post(
                    f"{self.base_url}/api/transcribe",
                    files=files,
                    data=data,
                    timeout=300
                )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    # 下载结果文件
                    self._download_files(result.get('files', {}), result.get('task_id'))
                return result
            else:
                return {"success": False, "error": f"HTTP {response.status_code}"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _download_files(self, files: Dict[str, str], task_id: str):
        """下载转写结果文件"""
        for format_type, url in files.items():
            try:
                response = self.session.get(f"{self.base_url}{url}")
                if response.status_code == 200:
                    filename = f"{task_id}_result.{format_type}"
                    with open(filename, 'wb') as f:
                        f.write(response.content)
                    print(f"已保存: {filename}")
            except Exception as e:
                print(f"下载{format_type}文件失败: {e}")

# 使用示例
api = SpeakerDiarizationAPI()
result = api.transcribe("audio.mp3", method="advanced")
```

## 📊 响应格式

### 成功响应
```json
{
    "success": true,
    "task_id": "uuid-string",
    "method_name": "混合方法",
    "total_segments": 15,
    "speakers": ["客服", "客户"],
    "audio_duration": 122.6,
    "avg_volume": 48.9,
    "files": {
        "json": "/download/task_id/json",
        "txt": "/download/task_id/txt",
        "srt": "/download/task_id/srt"
    },
    "statistics": {
        "speakers": {"客服": 8, "客户": 7},
        "emotions": ["友好", "同意", "询问"],
        "avg_volume": 48.9,
        "audio_duration": 122.6
    }
}
```

### 错误响应
```json
{
    "success": false,
    "error": "错误信息描述"
}
```

## 🚀 批量处理示例

```python
def batch_process(audio_files, method="hybrid"):
    """批量处理音频文件"""
    api = SpeakerDiarizationAPI()
    results = []
    
    for audio_file in audio_files:
        if not os.path.exists(audio_file):
            continue
            
        print(f"处理: {os.path.basename(audio_file)}")
        result = api.transcribe(audio_file, method)
        
        if result.get('success'):
            results.append({
                'file': os.path.basename(audio_file),
                'task_id': result['task_id'],
                'segments': result['total_segments'],
                'speakers': result['speakers']
            })
            print(f"成功: {result['total_segments']}分段")
        else:
            print(f"失败: {result.get('error')}")
    
    return results

# 使用示例
audio_files = ["file1.mp3", "file2.mp3", "file3.mp3"]
results = batch_process(audio_files, method="hybrid")
print(f"批量处理完成，成功处理 {len(results)} 个文件")
```

## ⚠️ 注意事项

1. **服务状态**: 确保API服务正在运行 (`http://127.0.0.1:5000`)
2. **文件格式**: 支持mp3, wav, m4a等音频格式
3. **文件大小**: 建议单个文件不超过100MB
4. **超时设置**: 长音频文件可能需要更长时间处理
5. **请求频率**: 避免过于频繁的请求，建议间隔1秒以上

## 🔍 错误处理

```python
def safe_transcribe(audio_file_path, method="hybrid", max_retries=3):
    """带重试机制的转写函数"""
    api = SpeakerDiarizationAPI()
    
    for attempt in range(max_retries):
        try:
            result = api.transcribe(audio_file_path, method)
            if result.get('success'):
                return result
            else:
                print(f"尝试 {attempt + 1} 失败: {result.get('error')}")
                
        except Exception as e:
            print(f"尝试 {attempt + 1} 异常: {e}")
        
        if attempt < max_retries - 1:
            time.sleep(2 ** attempt)  # 指数退避
    
    return {"success": False, "error": "所有重试都失败了"}
```

## 📁 文件说明

- `api_usage_guide.py`: 完整的API使用演示和客户端类
- `simple_api_client.py`: 简化的API调用示例
- `API_USAGE_GUIDE.md`: 详细的API使用文档

## 🎉 演示结果

刚才的演示显示：
- ✅ 服务正常运行
- ✅ 三种方法都成功测试
- ✅ 自动下载JSON、TXT、SRT格式文件
- ✅ 批量处理功能正常
- ✅ 错误处理机制完善

现在您可以通过API方式轻松集成说话人分离功能到您的应用程序中！
