# SenseVoice 说话人分离与语音转写系统

一个基于 SenseVoice 的专业级说话人分离与语音转写系统，支持多种说话人分离方法和情感识别功能。

## 功能特性

### 🎯 核心功能
- **多种说话人分离方法**：支持高级方法（CAM++/3D-Speaker）、关键词匹配、混合方法
- **语音转写**：基于 SenseVoice 的高精度中文语音识别
- **情感识别**：自动识别语音中的情感状态
- **音量分析**：提供详细的音量统计信息
- **时间戳标记**：精确的时间分段和标记

### 🚀 部署方式
- **Web界面**：友好的Web用户界面
- **REST API**：完整的API接口
- **Docker容器**：一键部署的Docker方案
- **命令行工具**：灵活的命令行接口

### 📊 输出格式
- **JSON格式**：完整的结构化数据
- **TXT格式**：人类可读的文本格式
- **SRT格式**：标准字幕格式

## 快速开始

### 使用Docker（推荐）

1. **克隆仓库**
```bash
git clone https://github.com/jeefleechang/sensevoice-diarizer.git
cd sensevoice-diarizer
```

2. **启动服务**
```bash
# Linux/macOS
./docker-deploy.sh start

# Windows
docker-deploy.bat start
```

3. **访问Web界面**
打开浏览器访问：http://localhost:5000

### 本地安装

1. **安装依赖**
```bash
pip install -r requirements.txt
```

2. **启动Web服务**
```bash
python start_service.py --web
```

3. **启动API服务**
```bash
python start_service.py --api
```

## API使用

### 基本用法

```python
import requests

# 上传音频文件进行转写
with open('audio.mp3', 'rb') as f:
    files = {'file': f}
    data = {'method': 'hybrid', 'output_format': 'all'}
    response = requests.post('http://localhost:5000/api/transcribe', files=files, data=data)
    result = response.json()
```

### 说话人分离方法

- `keyword_matching`：关键词匹配方法（快速）
- `advanced`：高级方法（CAM++/3D-Speaker）
- `hybrid`：混合方法（推荐）

## 配置说明

系统使用 `config.yaml` 进行配置，主要配置项包括：

- **模型配置**：SenseVoice模型路径和设备设置
- **说话人分离**：分离方法选择和参数配置
- **输出设置**：文件格式和保存路径

## 项目结构

```
sensevoice-diarizer/
├── core/                          # 核心功能模块
│   ├── sensevoice_transcription.py    # SenseVoice转写服务
│   ├── speaker_diarization.py         # 说话人分离服务
│   ├── advanced_speaker_diarization.py # 高级说话人分离
│   └── hybrid_transcription_service.py # 混合转写服务
├── web/                           # Web界面
│   ├── web_interface_full.py          # 完整Web界面
│   └── web_interface_simple.py        # 简化Web界面
├── api/                           # API服务
│   ├── speaker_diarization_api.py    # REST API服务
│   └── api_client.py                  # API客户端
├── config/                        # 配置文件
│   ├── config.yaml                    # 主配置文件
│   └── speaker_config_templates.yaml # 说话人配置模板
├── docker/                        # Docker配置
│   ├── Dockerfile                     # Docker镜像配置
│   ├── docker-compose.yml            # Docker Compose配置
│   ├── docker-deploy.sh              # Linux/macOS部署脚本
│   └── docker-deploy.bat             # Windows部署脚本
├── docs/                          # 文档
│   ├── API_USAGE_GUIDE.md            # API使用指南
│   ├── COMMERCIAL_ASSESSMENT_REPORT.md # 商业评估报告
│   └── SERVICE_GUIDE.md              # 服务指南
└── requirements.txt               # Python依赖
```

## 技术架构

### 核心组件
- **SenseVoice**：语音识别和情感识别
- **FunASR**：语音活动检测（VAD）
- **CAM++/3D-Speaker**：高级说话人分离
- **Flask**：Web框架和API服务

### 处理流程
1. **音频预处理**：格式转换和采样率调整
2. **语音活动检测**：识别语音片段
3. **说话人分离**：识别不同说话人
4. **语音转写**：将语音转换为文本
5. **情感识别**：分析语音情感
6. **结果合并**：整合所有信息
7. **格式输出**：生成多种格式结果

## 性能特点

- **高精度**：基于SenseVoice的先进语音识别技术
- **多方法**：支持多种说话人分离算法
- **可扩展**：模块化设计，易于扩展新功能
- **易部署**：Docker容器化，一键部署
- **跨平台**：支持Windows、Linux、macOS

## 商业应用

本系统适用于以下商业场景：
- 客服录音分析
- 会议记录整理
- 语音质检
- 教育培训
- 法律取证
- 医疗记录

## 许可证

本项目基于开源许可证发布，详见 LICENSE 文件。

## 贡献

欢迎提交Issue和Pull Request来改进项目。

## 联系方式

- GitHub: [@jeefleechang](https://github.com/jeefleechang)
- 项目地址: https://github.com/jeefleechang/sensevoice-diarizer

## 致谢

感谢以下开源项目的支持：
- [SenseVoice](https://github.com/FunAudioLLM/SenseVoice)
- [FunASR](https://github.com/alibaba-damo-academy/FunASR)
- [CAM++](https://github.com/Snowdar/asv-subtools)
- [3D-Speaker](https://github.com/alibaba-damo-academy/3D-Speaker)

---

**时震工作室出品** - 专业的说话人分离与语音转写服务