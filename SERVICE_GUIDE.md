# 说话人分离服务使用指南

## 概述

本系统提供了完整的说话人分离服务，支持多种说话人分离方法，可以通过API接口或Web界面使用。

## 支持的说话人分离方法

### 1. 🚀 Advanced Method (高级方法)
- **描述**: 使用CAM++/3D-Speaker等深度学习模型进行说话人分离
- **特点**: VAD检测、深度学习分离、高精度识别、多说话人支持
- **适用场景**: 需要高精度说话人分离的场景
- **优势**: 识别准确率高，支持复杂场景
- **劣势**: 处理速度较慢，需要更多计算资源

### 2. ⚡ Keyword Matching Method (关键词匹配)
- **描述**: 基于预定义关键词进行客服和客户角色识别
- **特点**: 快速处理、稳定可靠、角色识别、轻量级
- **适用场景**: 客服对话、需要快速处理的场景
- **优势**: 处理速度快，资源消耗少，稳定可靠
- **劣势**: 依赖关键词，可能无法识别新角色

### 3. 🔄 Hybrid Method (混合方法)
- **描述**: 优先使用高级方法，失败时自动回退到关键词匹配
- **特点**: 智能选择、自动回退、最佳兼容性、高成功率
- **适用场景**: 需要最佳兼容性和稳定性的场景
- **优势**: 兼顾准确性和稳定性，自动回退机制
- **劣势**: 处理时间可能较长

## 启动方式

### 1. 使用启动器 (推荐)
```bash
python start_service.py
```

启动器提供以下选项：
- **API服务**: 启动REST API服务
- **Web界面**: 启动浏览器界面
- **API客户端演示**: 运行客户端演示
- **退出**: 退出程序

### 2. 直接启动API服务
```bash
python speaker_diarization_api.py
```

### 3. 直接启动Web界面
```bash
python web_interface.py
```

## 使用方法

### 1. Web界面使用

1. 启动Web界面服务
2. 在浏览器中访问 `http://localhost:5000`
3. 选择音频文件
4. 选择说话人分离方法
5. 设置输出选项
6. 点击"开始转写"
7. 下载结果文件

**Web界面特点**:
- 直观的图形界面
- 实时显示处理进度
- 支持多种输出格式
- 自动下载结果文件

### 2. API接口使用

#### 基础API调用
```python
import requests

# 转写音频
files = {'file': open('audio.mp3', 'rb')}
data = {
    'method': 'advanced',
    'output_format': 'all',
    'include_volume': 'true',
    'include_emotion': 'true'
}

response = requests.post('http://localhost:5000/api/transcribe', files=files, data=data)
result = response.json()

if result['success']:
    task_id = result['task_id']
    # 下载结果
    for format_type in ['json', 'txt', 'srt']:
        if format_type in result['files']:
            download_url = result['files'][format_type]
            file_response = requests.get(f'http://localhost:5000{download_url}')
            with open(f'result.{format_type}', 'wb') as f:
                f.write(file_response.content)
```

#### 使用Python客户端
```python
from speaker_diarization_client import SpeakerDiarizationClient

# 创建客户端
client = SpeakerDiarizationClient('http://localhost:5000')

# 转写音频
result = client.transcribe_audio(
    audio_file='audio.mp3',
    method='advanced',
    output_format='all'
)

# 下载结果
if result['success']:
    task_id = result['task_id']
    client.download_result(task_id, 'json', 'result.json')
```

### 3. cURL命令使用

```bash
# 转写音频
curl -X POST http://localhost:5000/api/transcribe \
  -F "file=@audio.mp3" \
  -F "method=advanced" \
  -F "output_format=all"

# 下载结果
curl -O http://localhost:5000/api/download/{task_id}/json
```

## API接口文档

### 主要接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/health` | GET | 健康检查 |
| `/api/methods` | GET | 获取支持的方法 |
| `/api/methods/{method}` | GET | 获取方法详情 |
| `/api/transcribe` | POST | 音频转写 |
| `/api/download/{task_id}/{format}` | GET | 下载结果 |
| `/api/task/{task_id}` | GET | 获取任务状态 |
| `/api/config` | GET/POST | 获取/更新配置 |

### 转写接口参数

| 参数 | 类型 | 必需 | 默认值 | 描述 |
|------|------|------|--------|------|
| file | File | 是 | - | 音频文件 |
| method | String | 否 | keyword_matching | 说话人分离方法 |
| output_format | String | 否 | json | 输出格式 |
| include_volume | Boolean | 否 | true | 是否包含音量分析 |
| include_emotion | Boolean | 否 | true | 是否包含情感分析 |

### 响应格式

#### 成功响应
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

#### 错误响应
```json
{
  "success": false,
  "error": "错误信息"
}
```

## 输出格式

### 1. JSON格式
完整的结构化数据，包含所有转写信息：
- 分段信息
- 说话人识别
- 情感分析
- 音量分析
- 时间戳

### 2. TXT格式
可读的文本格式：
- 分段标题
- 时间信息
- 说话人信息
- 情感信息
- 音量信息
- 转写内容

### 3. SRT格式
字幕格式：
- 分段编号
- 时间范围
- 说话人标签
- 转写内容

## 配置说明

### 配置文件 (config.yaml)

```yaml
speaker_diarization:
  enabled: true
  method: "advanced"  # advanced, keyword_matching, hybrid
  confidence_threshold: 0.6
  
  # 高级说话人分离配置
  advanced_config:
    diarization_method: "cam_plus"  # cam_plus, 3d_speaker, pyannote
    device: "cpu"
    vad_model_path: "models/vad"
    diarization_model_path: "models/diarization"
    sensevoice_model_path: "models/sensevoice/large"
```

### 动态配置更新

通过API接口可以动态更新配置：
```python
config_data = {
    "speaker_diarization_method": "advanced",
    "device": "cpu"
}
client.update_config(config_data)
```

## 支持的文件格式

- **WAV**: 无损音频格式
- **MP3**: 压缩音频格式
- **M4A**: Apple音频格式
- **FLAC**: 无损压缩格式
- **AAC**: 高级音频编码
- **OGG**: 开源音频格式

**文件大小限制**: 最大100MB

## 性能优化建议

### 1. 方法选择
- **高精度需求**: 选择 `advanced` 方法
- **快速处理**: 选择 `keyword_matching` 方法
- **平衡需求**: 选择 `hybrid` 方法

### 2. 设备配置
- **CPU**: 适合轻量级处理
- **GPU**: 适合大规模处理（需要CUDA支持）

### 3. 文件优化
- 使用适当的采样率（16kHz推荐）
- 控制文件大小（建议<50MB）
- 选择清晰的音频质量

## 故障排除

### 1. 服务启动失败
- 检查依赖是否安装完整
- 检查端口5000是否被占用
- 检查系统文件是否完整

### 2. 转写失败
- 检查音频文件格式是否支持
- 检查文件大小是否超限
- 检查网络连接是否正常

### 3. 方法不可用
- 检查模型文件是否存在
- 检查配置是否正确
- 尝试使用其他方法

### 4. 下载失败
- 检查任务ID是否正确
- 检查文件是否已过期
- 检查网络连接

## 扩展开发

### 1. 添加新的说话人分离方法
1. 在 `advanced_speaker_diarization.py` 中添加新方法
2. 在 `SUPPORTED_METHODS` 中添加方法信息
3. 更新配置文件支持

### 2. 自定义输出格式
1. 在服务类中添加新的保存方法
2. 在API接口中添加格式支持
3. 更新Web界面选项

### 3. 集成其他服务
1. 使用API接口集成
2. 使用Python客户端集成
3. 使用cURL命令集成

## 技术支持

如有问题，请检查：
1. 系统日志
2. API响应错误信息
3. 配置文件设置
4. 依赖安装状态

## 更新日志

### v1.0.0
- 支持三种说话人分离方法
- 提供API接口和Web界面
- 支持多种输出格式
- 完整的错误处理和日志记录
