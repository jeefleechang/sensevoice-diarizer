# 说话人分离API使用指南

## 概述

说话人分离服务提供了RESTful API接口，支持通过HTTP请求进行音频转写和说话人分离。

## 服务信息

- **服务地址**: `http://127.0.0.1:5000`
- **API端点**: `/api/transcribe`
- **支持格式**: JSON响应
- **超时时间**: 300秒（5分钟）

## API接口

### 转写接口

**请求方式**: `POST /api/transcribe`

**请求参数**:
- `file`: 音频文件（multipart/form-data）
- `method`: 说话人分离方法（可选，默认hybrid）
- `output_format`: 输出格式（可选，默认all）

**支持的说话人分离方法**:
- `advanced`: 高级方法 - 使用CAM++/3D-Speaker深度学习模型
- `keyword_matching`: 关键词匹配 - 基于预定义关键词进行角色识别
- `hybrid`: 混合方法 - 优先使用高级方法，失败时自动回退到关键词匹配

**支持的输出格式**:
- `json`: JSON格式
- `txt`: 文本格式
- `srt`: 字幕格式
- `all`: 所有格式

## 使用示例

### Python示例

#### 1. 简单调用

```python
import requests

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

#### 2. 完整客户端类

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
                    print(f"✅ 已保存: {filename}")
            except Exception as e:
                print(f"❌ 下载{format_type}文件失败: {e}")

# 使用示例
api = SpeakerDiarizationAPI()
result = api.transcribe("audio.mp3", method="advanced")
```

### cURL示例

```bash
# 基本转写请求
curl -X POST \
  -F "file=@audio.mp3" \
  -F "method=hybrid" \
  -F "output_format=all" \
  http://127.0.0.1:5000/api/transcribe

# 使用高级方法
curl -X POST \
  -F "file=@audio.mp3" \
  -F "method=advanced" \
  -F "output_format=json" \
  http://127.0.0.1:5000/api/transcribe
```

### JavaScript示例

```javascript
async function transcribeAudio(audioFile, method = 'hybrid') {
    const formData = new FormData();
    formData.append('file', audioFile);
    formData.append('method', method);
    formData.append('output_format', 'all');
    
    try {
        const response = await fetch('http://127.0.0.1:5000/api/transcribe', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            console.log('转写成功!', result);
            
            // 下载结果文件
            for (const [format, url] of Object.entries(result.files)) {
                const fileResponse = await fetch(`http://127.0.0.1:5000${url}`);
                const blob = await fileResponse.blob();
                
                const link = document.createElement('a');
                link.href = URL.createObjectURL(blob);
                link.download = `${result.task_id}_result.${format}`;
                link.click();
            }
        } else {
            console.error('转写失败:', result.error);
        }
        
        return result;
    } catch (error) {
        console.error('请求异常:', error);
        return { success: false, error: error.message };
    }
}

// 使用示例
const fileInput = document.getElementById('audioFile');
const file = fileInput.files[0];
transcribeAudio(file, 'hybrid');
```

## 响应格式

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
        "speakers": {
            "客服": 8,
            "客户": 7
        },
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

## 批量处理示例

```python
import os
import time
from SpeakerDiarizationAPI import SpeakerDiarizationAPI

def batch_process(audio_directory, method="hybrid"):
    """批量处理音频文件"""
    api = SpeakerDiarizationAPI()
    results = []
    
    for filename in os.listdir(audio_directory):
        if filename.endswith(('.mp3', '.wav', '.m4a')):
            audio_path = os.path.join(audio_directory, filename)
            print(f"处理: {filename}")
            
            result = api.transcribe(audio_path, method)
            if result.get('success'):
                results.append({
                    'file': filename,
                    'task_id': result['task_id'],
                    'segments': result['total_segments'],
                    'speakers': result['speakers']
                })
                print(f"✅ 成功: {result['total_segments']}分段")
            else:
                print(f"❌ 失败: {result.get('error')}")
            
            # 避免请求过于频繁
            time.sleep(1)
    
    return results

# 使用示例
results = batch_process("/path/to/audio/files", method="hybrid")
print(f"批量处理完成，成功处理 {len(results)} 个文件")
```

## 错误处理

### 常见错误

1. **连接错误**: 确保API服务正在运行
2. **文件格式错误**: 支持mp3, wav, m4a等格式
3. **文件过大**: 建议单个文件不超过100MB
4. **超时错误**: 长音频文件可能需要更长时间处理

### 错误处理示例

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

## 性能优化建议

1. **并发处理**: 使用多线程或异步处理多个文件
2. **文件压缩**: 上传前压缩音频文件
3. **缓存结果**: 避免重复处理相同文件
4. **批量请求**: 一次处理多个文件

## 注意事项

1. 确保API服务正常运行
2. 音频文件格式正确
3. 网络连接稳定
4. 处理大文件时注意超时设置
5. 合理控制请求频率，避免服务器过载