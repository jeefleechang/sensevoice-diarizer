# 说话人分离API独立调用程序使用指南

## 🚀 快速开始

### 1. 启动API服务

首先确保API服务正在运行：

```bash
python web_interface_full.py
```

服务启动后会显示：
```
=== 说话人分离Web界面 - 完整版 ===
访问地址: http://localhost:5000
支持的说话人分离方法:
  advanced: 高级方法 - 使用CAM++/3D-Speaker深度学习模型进行说话人分离
  keyword_matching: 关键词匹配 - 基于预定义关键词进行客服和客户角色识别
  hybrid: 混合方法 - 优先使用高级方法，失败时自动回退到关键词匹配
 * Running on http://127.0.0.1:5000
```

### 2. 使用独立调用程序

我为您创建了多个独立的调用程序：

#### A. 简单快速调用 (`quick_api_client.py`)

```bash
# 基本用法
python quick_api_client.py audio.mp3

# 指定方法
python quick_api_client.py audio.mp3 hybrid
python quick_api_client.py audio.mp3 advanced
python quick_api_client.py audio.mp3 keyword_matching
```

#### B. 完整功能调用 (`api_client_standalone.py`)

```bash
# 基本用法
python api_client_standalone.py audio.mp3

# 指定方法
python api_client_standalone.py audio.mp3 hybrid
python api_client_standalone.py audio.mp3 advanced
```

#### C. 高级客户端 (`api_client.py`)

```bash
# 命令行模式
python api_client.py audio.mp3 -m hybrid -f all

# 交互式模式
python api_client.py --interactive
```

## 📋 支持的方法

| 方法 | 描述 | 特点 |
|------|------|------|
| `hybrid` | 混合方法 | 优先使用高级方法，失败时自动回退到关键词匹配 |
| `advanced` | 高级方法 | 使用CAM++/3D-Speaker深度学习模型 |
| `keyword_matching` | 关键词匹配 | 基于预定义关键词进行角色识别 |

## 📊 输出格式

程序会自动下载以下格式的结果文件：
- **JSON格式**: 完整的结构化数据
- **TXT格式**: 人类可读的文本格式
- **SRT格式**: 字幕格式，支持视频播放器

## 🔧 使用示例

### 示例1: 基本转写

```bash
python api_client_standalone.py "C:\path\to\audio.mp3"
```

输出：
```
=== 说话人分离API独立调用程序 ===

1. 检查API服务状态...
[SUCCESS] API服务正常运行

2. 开始转写音频文件: audio.mp3
   使用方法: hybrid

[INFO] 开始转写: audio.mp3
[INFO] 使用方法: hybrid
[INFO] 发送请求到API服务...
[SUCCESS] 转写成功!
[RESULT] 任务ID: abc123-def456-ghi789
[RESULT] 方法: 混合方法
[RESULT] 分段数: 15
[RESULT] 说话人: 客服, 客户
[RESULT] 音频时长: 122.60秒
[RESULT] 平均音量: 48.9%

[DOWNLOAD] 下载结果文件:
  [OK] abc123-def456-ghi789_result.json
  [OK] abc123-def456-ghi789_result.txt
  [OK] abc123-def456-ghi789_result.srt

[COMPLETE] 转写完成!
```

### 示例2: 使用高级方法

```bash
python api_client_standalone.py "C:\path\to\audio.mp3" advanced
```

### 示例3: 交互式模式

```bash
python api_client.py --interactive
```

然后按提示操作：
```
=== 交互式说话人分离客户端 ===
输入 'help' 查看帮助，输入 'quit' 退出

> transcribe audio.mp3
说话人分离方法 (advanced/keyword_matching/hybrid) [hybrid]: advanced
输出格式 (json/txt/srt/all) [all]: all
...
```

## ⚠️ 注意事项

1. **服务状态**: 确保API服务正在运行 (`http://127.0.0.1:5000`)
2. **文件格式**: 支持mp3, wav, m4a等音频格式
3. **文件大小**: 建议单个文件不超过100MB
4. **处理时间**: 长音频文件可能需要更长时间处理
5. **网络连接**: 确保网络连接稳定

## 🛠️ 故障排除

### 问题1: 连接失败
```
[ERROR] 无法连接到API服务
```
**解决方案**: 确保API服务正在运行
```bash
python web_interface_full.py
```

### 问题2: 文件不存在
```
[ERROR] 文件不存在: audio.mp3
```
**解决方案**: 检查文件路径是否正确

### 问题3: 请求超时
```
[ERROR] 请求超时
```
**解决方案**: 
- 检查音频文件是否过大
- 确保网络连接稳定
- 等待更长时间

## 📁 文件说明

| 文件名 | 描述 |
|--------|------|
| `quick_api_client.py` | 简单快速的API调用程序 |
| `api_client_standalone.py` | 功能完整的独立调用程序 |
| `api_client.py` | 高级客户端，支持交互式模式 |
| `api_client_demo.py` | 演示版本 |

## 🎯 推荐使用

- **日常使用**: `api_client_standalone.py`
- **快速测试**: `quick_api_client.py`
- **高级功能**: `api_client.py`

现在您可以轻松地通过命令行调用说话人分离API服务了！🎉
