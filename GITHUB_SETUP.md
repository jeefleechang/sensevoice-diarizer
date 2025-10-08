# GitHub仓库设置指南

## 📋 创建GitHub仓库

### 1. 创建新仓库
1. 登录GitHub
2. 点击右上角的"+"号，选择"New repository"
3. 填写仓库信息：
   - Repository name: `sensevoice-speaker-diarization`
   - Description: `基于SenseVoice的多功能音频转写系统，支持语音转写、角色分离、情感识别、时间戳和音量分析`
   - 选择Public或Private
   - 不要初始化README（我们已经有了）

### 2. 上传代码
```bash
# 初始化Git仓库
git init

# 添加远程仓库
git remote add origin https://github.com/your-username/sensevoice-speaker-diarization.git

# 添加所有文件
git add .

# 提交更改
git commit -m "Initial commit: SenseVoice Speaker Diarization System"

# 推送到GitHub
git push -u origin main
```

## 🏷️ 仓库设置

### 1. 仓库描述
- **Name**: SenseVoice Speaker Diarization System
- **Description**: 基于SenseVoice的多功能音频转写系统，支持语音转写、角色分离、情感识别、时间戳和音量分析
- **Website**: 如果有演示网站，可以添加URL
- **Topics**: 添加相关标签
  - `speech-recognition`
  - `speaker-diarization`
  - `emotion-recognition`
  - `docker`
  - `python`
  - `sensevoice`
  - `funasr`
  - `audio-processing`

### 2. 仓库设置
- **Issues**: 启用Issues功能
- **Projects**: 启用Projects功能
- **Wiki**: 根据需要启用
- **Discussions**: 启用Discussions功能

## 📄 仓库文件结构

```
sensevoice-speaker-diarization/
├── .github/
│   └── workflows/
│       └── ci-cd.yml          # CI/CD配置
├── docs/                      # 文档目录
│   ├── API.md                # API文档
│   ├── CONFIG.md             # 配置说明
│   └── TROUBLESHOOTING.md    # 故障排除
├── models/                    # 模型文件目录
├── web_uploads/              # 上传文件目录
├── web_outputs/              # 输出文件目录
├── transcription_results/    # 转写结果目录
├── Dockerfile                # Docker构建文件
├── docker-compose.yml        # Docker Compose配置
├── .dockerignore            # Docker忽略文件
├── .gitignore               # Git忽略文件
├── requirements.txt         # Python依赖
├── config.yaml              # 配置文件
├── README.md                # 项目说明
├── LICENSE                  # 许可证
├── CONTRIBUTING.md          # 贡献指南
├── DOCKER_DEPLOYMENT.md     # Docker部署指南
├── COMMERCIAL_ASSESSMENT_REPORT.md # 商业评估报告
├── docker-deploy.sh         # Linux部署脚本
├── docker-deploy.bat        # Windows部署脚本
├── nginx.conf               # Nginx配置
└── 核心Python文件...
```

## 🚀 GitHub Actions设置

### 1. 启用Actions
- 在仓库设置中启用GitHub Actions
- 确保CI/CD工作流文件在正确位置

### 2. 设置Secrets（如果需要）
- `DOCKER_USERNAME`: Docker Hub用户名
- `DOCKER_PASSWORD`: Docker Hub密码
- `DEPLOY_TOKEN`: 部署令牌

## 📊 仓库统计

### 1. 添加徽章
在README.md中添加徽章：

```markdown
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-green.svg)
![Docker](https://img.shields.io/badge/docker-supported-blue.svg)
![Build Status](https://github.com/your-username/sensevoice-speaker-diarization/workflows/CI/badge.svg)
```

### 2. 添加统计信息
- 使用GitHub API获取仓库统计
- 添加下载量统计
- 添加使用量统计

## 🔒 安全设置

### 1. 分支保护
- 保护main分支
- 要求Pull Request审查
- 要求状态检查通过

### 2. 安全策略
- 添加SECURITY.md文件
- 设置安全联系人
- 启用依赖检查

## 📈 推广策略

### 1. 社区建设
- 创建Discussions分类
- 设置Issue模板
- 添加贡献指南

### 2. 文档完善
- 详细的README
- API文档
- 部署指南
- 故障排除

### 3. 示例和演示
- 提供使用示例
- 创建演示视频
- 添加截图

## 🎯 发布管理

### 1. 版本标签
```bash
# 创建版本标签
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0
```

### 2. 发布说明
- 在GitHub Releases中创建发布
- 添加详细的发布说明
- 包含新功能和修复

### 3. 更新日志
- 维护CHANGELOG.md文件
- 记录每个版本的变更
- 遵循语义化版本控制

## 📞 社区管理

### 1. Issue管理
- 设置Issue模板
- 及时回复问题
- 标记和分类Issue

### 2. Pull Request管理
- 设置PR模板
- 代码审查流程
- 合并策略

### 3. 社区指导
- 行为准则
- 贡献指南
- 技术支持

## 🔍 监控和分析

### 1. 仓库分析
- 使用GitHub Insights
- 监控仓库活动
- 分析用户行为

### 2. 性能监控
- 监控构建状态
- 跟踪部署状态
- 性能指标

---

**注意**: 上传到GitHub前，请确保：
1. 移除敏感信息
2. 检查许可证合规性
3. 完善文档
4. 测试所有功能
