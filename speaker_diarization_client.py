#!/usr/bin/env python3
"""
说话人分离API客户端示例
演示如何使用API服务进行音频转写
"""

import requests
import json
import os
import time
from typing import Dict, Optional

class SpeakerDiarizationClient:
    """说话人分离API客户端"""
    
    def __init__(self, base_url: str = "http://localhost:5000"):
        """
        初始化客户端
        
        Args:
            base_url: API服务地址
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def health_check(self) -> Dict:
        """健康检查"""
        try:
            response = self.session.get(f"{self.base_url}/api/health")
            return response.json()
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_supported_methods(self) -> Dict:
        """获取支持的说话人分离方法"""
        try:
            response = self.session.get(f"{self.base_url}/api/methods")
            return response.json()
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_method_details(self, method: str) -> Dict:
        """获取特定方法的详细信息"""
        try:
            response = self.session.get(f"{self.base_url}/api/methods/{method}")
            return response.json()
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def transcribe_audio(self, audio_file: str, method: str = 'keyword_matching', 
                        output_format: str = 'json', include_volume: bool = True, 
                        include_emotion: bool = True) -> Dict:
        """
        转写音频文件
        
        Args:
            audio_file: 音频文件路径
            method: 说话人分离方法 (advanced/keyword_matching/hybrid)
            output_format: 输出格式 (json/txt/srt/all)
            include_volume: 是否包含音量分析
            include_emotion: 是否包含情感分析
            
        Returns:
            转写结果
        """
        try:
            if not os.path.exists(audio_file):
                return {'success': False, 'error': f'音频文件不存在: {audio_file}'}
            
            # 准备文件和数据
            with open(audio_file, 'rb') as f:
                files = {'file': f}
                data = {
                    'method': method,
                    'output_format': output_format,
                    'include_volume': str(include_volume).lower(),
                    'include_emotion': str(include_emotion).lower()
                }
                
                response = self.session.post(
                    f"{self.base_url}/api/transcribe",
                    files=files,
                    data=data
                )
            
            return response.json()
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def download_result(self, task_id: str, format_type: str, save_path: str) -> bool:
        """
        下载转写结果
        
        Args:
            task_id: 任务ID
            format_type: 文件格式 (json/txt/srt)
            save_path: 保存路径
            
        Returns:
            是否成功
        """
        try:
            response = self.session.get(f"{self.base_url}/api/download/{task_id}/{format_type}")
            
            if response.status_code == 200:
                with open(save_path, 'wb') as f:
                    f.write(response.content)
                return True
            else:
                print(f"下载失败: {response.json()}")
                return False
                
        except Exception as e:
            print(f"下载异常: {e}")
            return False
    
    def get_task_status(self, task_id: str) -> Dict:
        """获取任务状态"""
        try:
            response = self.session.get(f"{self.base_url}/api/task/{task_id}")
            return response.json()
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_config(self) -> Dict:
        """获取当前配置"""
        try:
            response = self.session.get(f"{self.base_url}/api/config")
            return response.json()
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def update_config(self, config_data: Dict) -> Dict:
        """更新配置"""
        try:
            response = self.session.post(
                f"{self.base_url}/api/config",
                json=config_data
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'error': str(e)}


def demo_api_usage():
    """演示API使用方法"""
    print("=== 说话人分离API客户端演示 ===")
    
    # 创建客户端
    client = SpeakerDiarizationClient()
    
    # 1. 健康检查
    print("\n1. 健康检查")
    health = client.health_check()
    if health.get('success'):
        print(f"   + 服务状态: {health.get('status')}")
        print(f"   + 版本: {health.get('version')}")
        print(f"   + 支持的方法: {health.get('supported_methods')}")
    else:
        print(f"   - 健康检查失败: {health.get('error')}")
        return
    
    # 2. 获取支持的方法
    print("\n2. 获取支持的说话人分离方法")
    methods = client.get_supported_methods()
    if methods.get('success'):
        print(f"   + 支持的方法:")
        for method, info in methods.get('methods', {}).items():
            print(f"     {method}: {info['name']} - {info['description']}")
    else:
        print(f"   - 获取方法失败: {methods.get('error')}")
    
    # 3. 获取方法详情
    print("\n3. 获取方法详情")
    for method in ['advanced', 'keyword_matching', 'hybrid']:
        details = client.get_method_details(method)
        if details.get('success'):
            info = details.get('details', {})
            print(f"   + {method}:")
            print(f"     名称: {info.get('name')}")
            print(f"     描述: {info.get('description')}")
            print(f"     特性: {', '.join(info.get('features', []))}")
    
    # 4. 获取当前配置
    print("\n4. 获取当前配置")
    config = client.get_config()
    if config.get('success'):
        config_data = config.get('config', {})
        print(f"   + 当前说话人分离方法: {config_data.get('speaker_diarization_method')}")
        print(f"   + 设备: {config_data.get('device')}")
        print(f"   + 模型路径: {config_data.get('model_path')}")
    
    # 5. 测试音频转写
    print("\n5. 测试音频转写")
    test_audio = r"C:\Users\dasongge\Desktop\都杨录音\132.194.32.180_5090-18602479552-20230713172426.mp3"
    
    if os.path.exists(test_audio):
        print(f"   + 测试音频: {test_audio}")
        
        # 测试不同方法
        for method in ['keyword_matching', 'hybrid']:
            print(f"\n   --- 测试方法: {method} ---")
            
            result = client.transcribe_audio(
                audio_file=test_audio,
                method=method,
                output_format='all',
                include_volume=True,
                include_emotion=True
            )
            
            if result.get('success'):
                print(f"     + 转写成功!")
                print(f"       任务ID: {result.get('task_id')}")
                print(f"       方法: {result.get('method_name')}")
                print(f"       分段数: {result.get('total_segments')}")
                print(f"       说话人: {result.get('speakers')}")
                print(f"       情感: {result.get('emotions')}")
                print(f"       平均音量: {result.get('avg_volume'):.1f}%")
                
                # 下载结果文件
                task_id = result.get('task_id')
                if task_id:
                    print(f"     + 下载结果文件:")
                    
                    for format_type in ['json', 'txt', 'srt']:
                        if format_type in result.get('files', {}):
                            save_path = f"api_demo_{method}_{task_id}.{format_type}"
                            if client.download_result(task_id, format_type, save_path):
                                print(f"       {format_type}: {save_path}")
                            else:
                                print(f"       {format_type}: 下载失败")
            else:
                print(f"     - 转写失败: {result.get('error')}")
    else:
        print(f"   - 测试音频文件不存在: {test_audio}")
    
    print(f"\n=== 演示完成 ===")


def create_api_documentation():
    """创建API文档"""
    doc = """
# 说话人分离API文档

## 服务地址
- 默认地址: http://localhost:5000
- 健康检查: GET /api/health

## 支持的说话人分离方法

### 1. advanced (高级方法)
- **描述**: 使用CAM++/3D-Speaker等深度学习模型进行说话人分离
- **特点**: VAD检测、深度学习分离、高精度识别、多说话人支持
- **适用场景**: 需要高精度说话人分离的场景

### 2. keyword_matching (关键词匹配)
- **描述**: 基于预定义关键词进行客服和客户角色识别
- **特点**: 快速处理、稳定可靠、角色识别、轻量级
- **适用场景**: 客服对话、需要快速处理的场景

### 3. hybrid (混合方法)
- **描述**: 优先使用高级方法，失败时自动回退到关键词匹配
- **特点**: 智能选择、自动回退、最佳兼容性、高成功率
- **适用场景**: 需要最佳兼容性和稳定性的场景

## API接口

### 1. 健康检查
```
GET /api/health
```

### 2. 获取支持的方法
```
GET /api/methods
```

### 3. 获取方法详情
```
GET /api/methods/{method_name}
```

### 4. 音频转写
```
POST /api/transcribe
Content-Type: multipart/form-data

参数:
- file: 音频文件 (必需)
- method: 说话人分离方法 (可选，默认: keyword_matching)
- output_format: 输出格式 (可选，默认: json)
- include_volume: 是否包含音量分析 (可选，默认: true)
- include_emotion: 是否包含情感分析 (可选，默认: true)
```

### 5. 下载结果
```
GET /api/download/{task_id}/{format}
```

### 6. 获取任务状态
```
GET /api/task/{task_id}
```

### 7. 获取配置
```
GET /api/config
```

### 8. 更新配置
```
POST /api/config
Content-Type: application/json

{
  "speaker_diarization_method": "advanced",
  "device": "cpu"
}
```

## 使用示例

### Python客户端
```python
from speaker_diarization_client import SpeakerDiarizationClient

# 创建客户端
client = SpeakerDiarizationClient("http://localhost:5000")

# 转写音频
result = client.transcribe_audio(
    audio_file="audio.mp3",
    method="advanced",
    output_format="all"
)

# 下载结果
if result.get('success'):
    task_id = result['task_id']
    client.download_result(task_id, "json", "result.json")
```

### cURL示例
```bash
# 转写音频
curl -X POST http://localhost:5000/api/transcribe \
  -F "file=@audio.mp3" \
  -F "method=advanced" \
  -F "output_format=all"

# 下载结果
curl -O http://localhost:5000/api/download/{task_id}/json
```

## 响应格式

### 成功响应
```json
{
  "success": true,
  "task_id": "uuid",
  "method": "advanced",
  "method_name": "高级方法",
  "total_segments": 10,
  "speakers": ["SPEAKER_00", "SPEAKER_01"],
  "emotions": ["友好", "同意"],
  "files": {
    "json": "/api/download/{task_id}/json",
    "txt": "/api/download/{task_id}/txt",
    "srt": "/api/download/{task_id}/srt"
  }
}
```

### 错误响应
```json
{
  "success": false,
  "error": "错误信息"
}
```

## 支持的文件格式
- WAV, MP3, M4A, FLAC, AAC, OGG
- 最大文件大小: 100MB

## 输出格式
- **JSON**: 完整的结构化数据
- **TXT**: 可读的文本格式
- **SRT**: 字幕格式
"""
    
    with open('API_DOCUMENTATION.md', 'w', encoding='utf-8') as f:
        f.write(doc)
    
    print("API文档已保存到: API_DOCUMENTATION.md")


if __name__ == "__main__":
    # 创建API文档
    create_api_documentation()
    
    # 运行演示
    demo_api_usage()
