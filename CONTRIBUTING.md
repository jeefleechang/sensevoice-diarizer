# 贡献指南

感谢您对SenseVoice说话人分离系统的关注！我们欢迎各种形式的贡献。

## 🤝 如何贡献

### 报告问题
- 使用GitHub Issues报告bug
- 提供详细的复现步骤
- 包含系统环境信息
- 附上相关的日志文件

### 功能建议
- 在GitHub Issues中提出新功能建议
- 描述功能的使用场景
- 提供详细的功能说明

### 代码贡献
1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📋 开发规范

### 代码风格
- 使用Python PEP 8代码规范
- 函数和类需要添加文档字符串
- 变量名使用有意义的英文名称
- 添加适当的注释

### 提交信息
- 使用清晰的提交信息
- 格式: `类型: 简短描述`
- 类型包括: feat, fix, docs, style, refactor, test, chore

### 测试
- 新功能需要添加相应的测试
- 确保所有测试通过
- 保持测试覆盖率

## 🛠️ 开发环境设置

### 本地开发
```bash
# 克隆项目
git clone https://github.com/your-username/sensevoice-speaker-diarization.git
cd sensevoice-speaker-diarization

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 运行测试
python -m pytest tests/
```

### Docker开发
```bash
# 构建开发镜像
docker build -t sensevoice-dev .

# 运行开发容器
docker run -it --rm \
  -v $(pwd):/app \
  -p 5000:5000 \
  sensevoice-dev bash
```

## 📝 文档贡献

### 文档类型
- API文档
- 用户指南
- 开发者文档
- 配置说明
- 故障排除

### 文档规范
- 使用Markdown格式
- 保持内容准确和最新
- 添加适当的示例代码
- 使用清晰的结构和标题

## 🐛 Bug报告模板

```markdown
**Bug描述**
简要描述bug

**复现步骤**
1. 执行步骤1
2. 执行步骤2
3. 看到错误

**预期行为**
描述期望的行为

**实际行为**
描述实际发生的行为

**环境信息**
- 操作系统: 
- Python版本: 
- Docker版本: 
- 浏览器: 

**附加信息**
添加任何其他相关信息
```

## ✨ 功能请求模板

```markdown
**功能描述**
简要描述请求的功能

**使用场景**
描述功能的使用场景

**详细说明**
详细描述功能的实现方式

**替代方案**
描述考虑过的替代方案

**附加信息**
添加任何其他相关信息
```

## 🔍 代码审查

### 审查要点
- 代码质量和风格
- 功能正确性
- 性能影响
- 安全性考虑
- 文档完整性

### 审查流程
1. 自动检查（CI/CD）
2. 人工审查
3. 测试验证
4. 合并决策

## 📞 联系方式

- GitHub Issues: [项目Issues](https://github.com/your-username/sensevoice-speaker-diarization/issues)
- GitHub Discussions: [技术讨论](https://github.com/your-username/sensevoice-speaker-diarization/discussions)
- 邮箱: your-email@example.com

## 🙏 致谢

感谢所有贡献者的努力和贡献！

---

**注意**: 请确保您的贡献符合项目的许可证要求。
