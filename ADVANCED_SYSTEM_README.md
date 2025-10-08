# 高级说话人分离系统

## 系统概述

本系统实现了基于 `fsmn-vad → CAM++/3D-Speaker → SenseVoice → 合并` 的完整高级说话人分离流水线，同时保留了现有的关键词匹配方法作为备选方案。

## 系统架构

### 核心组件

1. **AdvancedSpeakerDiarizationService** - 高级说话人分离服务
   - 支持CAM++、3D-Speaker、pyannote等多种分离方法
   - 集成VAD检测和SenseVoice转写
   - 自动回退机制

2. **HybridTranscriptionService** - 混合转写服务
   - 支持三种方法：advanced、keyword_matching、hybrid
   - 智能方法选择和回退
   - 统一的结果格式

3. **配置管理系统**
   - 支持多种说话人分离方法配置
   - 动态方法切换
   - 完整的参数配置

## 支持的方法

### 1. Advanced Method (高级方法)
- **VAD**: fsmn-vad 语音活动检测
- **Diarization**: CAM++ 或 3D-Speaker 说话人分离
- **Transcription**: SenseVoice 转写
- **Merging**: 结果合并和优化

### 2. Keyword Matching Method (关键词匹配方法)
- 基于预定义关键词的说话人识别
- 客服和客户角色分离
- 现有系统的稳定方法

### 3. Hybrid Method (混合方法)
- 优先使用高级方法
- 失败时自动回退到关键词匹配
- 最佳兼容性和稳定性

## 文件结构

```
gongxingwenti/
├── advanced_speaker_diarization.py    # 高级说话人分离服务
├── hybrid_transcription_service.py     # 混合转写服务
├── transcription_service.py            # 基础转写服务
├── config_manager.py                   # 配置管理
├── config.yaml                         # 配置文件
├── install_advanced_dependencies.py   # 依赖安装脚本
├── test_advanced_system.py             # 系统测试
├── demo_advanced_system.py             # 系统演示
└── models/                             # 模型目录
    ├── vad/                            # VAD模型
    ├── diarization/                    # 说话人分离模型
    └── sensevoice/large/               # SenseVoice模型
```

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
    
    # VAD配置
    vad:
      enabled: true
      model: "fsmn-vad"
      threshold: 0.5
      min_speech_duration: 0.5
      min_silence_duration: 0.3
    
    # 说话人分离配置
    diarization:
      enabled: true
      min_speakers: 1
      max_speakers: 10
      clustering_method: "spectral"
      embedding_model: "cam_plus"
      
    # 结果合并配置
    merging:
      enabled: true
      overlap_threshold: 0.1
      confidence_threshold: 0.6
      fallback_to_keywords: true
```

## 使用方法

### 1. 基础使用

```python
from hybrid_transcription_service import HybridTranscriptionService

# 创建服务
service = HybridTranscriptionService()

# 处理音频
result = service.process_audio('audio.mp3', 'output_dir')
```

### 2. 方法切换

```python
# 切换到高级方法
service.switch_diarization_method('advanced')

# 切换到基础方法
service.switch_diarization_method('keyword_matching')

# 切换到混合方法
service.switch_diarization_method('hybrid')
```

### 3. 获取可用方法

```python
methods = service.get_available_methods()
print(f"可用方法: {methods}")
```

## 安装和部署

### 1. 安装依赖

```bash
python install_advanced_dependencies.py
```

### 2. 测试系统

```bash
python test_advanced_system.py
```

### 3. 运行演示

```bash
python demo_advanced_system.py
```

## 输出格式

### JSON格式
```json
{
  "audio_file": "processed_audio",
  "processing_time": "2025-01-01T00:00:00",
  "method": "高级说话人分离 (cam_plus)",
  "total_segments": 10,
  "segments": [
    {
      "segment_id": 1,
      "text": "转写文本",
      "start_time": 0.0,
      "end_time": 3.5,
      "speaker": "SPEAKER_00",
      "emotion": "中性",
      "volume_info": {
        "volume_level": 75.5,
        "volume_description": "较大",
        "avg_volume_db": -15.2,
        "max_volume_db": -8.5,
        "min_volume_db": -25.1,
        "volume_std": 3.2
      }
    }
  ],
  "statistics": {
    "total_segments": 10,
    "speakers": {"SPEAKER_00": 5, "SPEAKER_01": 5},
    "emotions": ["中性", "友好"],
    "avg_volume": 72.3,
    "audio_duration": 88.52,
    "diarization_method": "cam_plus"
  }
}
```

### TXT格式
```
音频转写结果
处理时间: 2025-01-01T00:00:00
处理方法: advanced_diarization
总分段数: 10
说话人: ['SPEAKER_00', 'SPEAKER_01']
==================================================

分段 1:
时间: 0.00s - 3.50s
说话人: SPEAKER_00
情感: 中性
音量: 较大
内容: 转写文本
------------------------------
```

### SRT格式
```
1
00:00:00,000 --> 00:00:03,500
[SPEAKER_00] 转写文本

2
00:00:03,500 --> 00:00:07,200
[SPEAKER_01] 转写文本
```

## 系统特点

### 1. 多方法支持
- 支持多种说话人分离方法
- 自动回退机制
- 方法间无缝切换

### 2. 完整流水线
- VAD检测
- 说话人分离
- 语音转写
- 结果合并

### 3. 可配置性
- 丰富的配置选项
- 动态参数调整
- 方法选择灵活

### 4. 错误处理
- 完善的异常处理
- 自动回退机制
- 详细的日志记录

### 5. 输出格式
- 多种输出格式
- 结构化数据
- 易于后续处理

## 技术栈

### 核心依赖
- **PyTorch**: 深度学习框架
- **Librosa**: 音频处理
- **SoundFile**: 音频文件操作
- **NumPy**: 数值计算
- **PyYAML**: 配置文件处理

### 高级功能依赖
- **ModelScope**: 模型管理和下载
- **FunASR**: 语音识别
- **pyannote.audio**: 说话人分离
- **SpeechBrain**: 语音处理
- **Transformers**: 预训练模型

## 性能优化

### 1. 模型管理
- 按需加载模型
- 模型缓存机制
- 内存优化

### 2. 处理优化
- 并行处理
- 批处理支持
- 流式处理

### 3. 回退机制
- 智能方法选择
- 自动降级
- 错误恢复

## 扩展性

### 1. 新方法添加
- 插件式架构
- 接口标准化
- 配置驱动

### 2. 模型支持
- 多模型支持
- 模型热切换
- 版本管理

### 3. 输出扩展
- 自定义格式
- 插件支持
- 格式转换

## 总结

本高级说话人分离系统成功实现了：

1. **完整的流水线**: fsmn-vad → CAM++/3D-Speaker → SenseVoice → 合并
2. **多种方法支持**: 高级方法、关键词匹配、混合方法
3. **自动回退机制**: 确保系统稳定性和可靠性
4. **丰富的配置**: 支持多种参数调整和方法选择
5. **多种输出格式**: JSON、TXT、SRT等格式
6. **完善的错误处理**: 异常处理和日志记录
7. **易于使用**: 简单的API接口和配置方式

系统既保留了现有关键词匹配方法的稳定性，又提供了基于深度学习的高级说话人分离能力，为用户提供了灵活的选择和最佳的使用体验。
