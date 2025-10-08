# Docker部署指南

## 🐳 快速开始

### 1. 使用Docker Compose（推荐）

```bash
# 克隆项目
git clone https://github.com/your-username/sensevoice-speaker-diarization.git
cd sensevoice-speaker-diarization

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 2. 使用Docker命令

```bash
# 构建镜像
docker build -t sensevoice-diarization .

# 运行容器
docker run -d \
  --name sensevoice-app \
  -p 5000:5000 \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/web_uploads:/app/web_uploads \
  -v $(pwd)/web_outputs:/app/web_outputs \
  sensevoice-diarization

# 查看日志
docker logs -f sensevoice-app

# 停止容器
docker stop sensevoice-app
docker rm sensevoice-app
```

## 🔧 配置说明

### 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `API_PORT` | 5000 | API服务端口 |
| `MODEL_PATH` | models/sensevoice/large | 模型路径 |
| `UPLOAD_FOLDER` | web_uploads | 上传文件夹 |
| `OUTPUT_FOLDER` | web_outputs | 输出文件夹 |

### 数据卷挂载

```yaml
volumes:
  - ./models:/app/models              # 模型文件
  - ./web_uploads:/app/web_uploads    # 上传文件
  - ./web_outputs:/app/web_outputs    # 输出文件
  - ./config.yaml:/app/config.yaml    # 配置文件
```

## 🚀 生产环境部署

### 1. 使用Docker Compose

```bash
# 生产环境配置
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### 2. 使用Nginx反向代理

```bash
# 启动完整服务栈
docker-compose --profile production up -d
```

### 3. 使用Docker Swarm

```bash
# 初始化Swarm
docker swarm init

# 部署服务栈
docker stack deploy -c docker-compose.yml sensevoice-stack
```

## 📊 监控和日志

### 健康检查

```bash
# 检查容器状态
docker ps

# 检查健康状态
docker inspect sensevoice-app | grep Health -A 10

# 手动健康检查
curl http://localhost:5000/
```

### 日志管理

```bash
# 查看实时日志
docker logs -f sensevoice-app

# 查看最近100行日志
docker logs --tail 100 sensevoice-app

# 保存日志到文件
docker logs sensevoice-app > app.log
```

## 🔒 安全配置

### 1. 网络安全

```yaml
# 只暴露必要端口
ports:
  - "5000:5000"

# 使用内部网络
networks:
  - sensevoice-network
```

### 2. 数据安全

```yaml
# 使用只读挂载
volumes:
  - ./config.yaml:/app/config.yaml:ro

# 限制文件权限
user: "1000:1000"
```

### 3. 资源限制

```yaml
# 内存限制
deploy:
  resources:
    limits:
      memory: 4G
    reservations:
      memory: 2G
```

## 🛠️ 故障排除

### 常见问题

1. **容器启动失败**
   ```bash
   # 检查日志
   docker logs sensevoice-app
   
   # 检查端口占用
   netstat -tlnp | grep 5000
   ```

2. **模型加载失败**
   ```bash
   # 检查模型文件
   ls -la models/sensevoice/large/
   
   # 重新下载模型
   docker exec -it sensevoice-app python -c "from funasr import AutoModel; AutoModel.from_pretrained('models/sensevoice/large')"
   ```

3. **内存不足**
   ```bash
   # 检查内存使用
   docker stats sensevoice-app
   
   # 增加内存限制
   docker run --memory=8g sensevoice-diarization
   ```

### 性能优化

1. **使用GPU加速**
   ```yaml
   deploy:
     resources:
       reservations:
         devices:
           - driver: nvidia
             count: 1
             capabilities: [gpu]
   ```

2. **多实例负载均衡**
   ```yaml
   deploy:
     replicas: 3
     update_config:
       parallelism: 1
       delay: 10s
   ```

## 📈 扩展部署

### 1. 水平扩展

```bash
# 扩展服务实例
docker-compose up -d --scale sensevoice-app=3
```

### 2. 集群部署

```bash
# 使用Docker Swarm
docker service create \
  --name sensevoice-service \
  --replicas 3 \
  --publish 5000:5000 \
  sensevoice-diarization
```

### 3. Kubernetes部署

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: sensevoice-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: sensevoice-app
  template:
    metadata:
      labels:
        app: sensevoice-app
    spec:
      containers:
      - name: sensevoice-app
        image: sensevoice-diarization:latest
        ports:
        - containerPort: 5000
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
```

## 🔄 更新和维护

### 1. 更新镜像

```bash
# 拉取最新镜像
docker pull sensevoice-diarization:latest

# 重新创建容器
docker-compose up -d --force-recreate
```

### 2. 备份数据

```bash
# 备份模型文件
docker run --rm -v sensevoice-models:/data -v $(pwd):/backup alpine tar czf /backup/models-backup.tar.gz -C /data .

# 备份输出文件
docker run --rm -v sensevoice-outputs:/data -v $(pwd):/backup alpine tar czf /backup/outputs-backup.tar.gz -C /data .
```

### 3. 清理资源

```bash
# 清理未使用的镜像
docker image prune -f

# 清理未使用的容器
docker container prune -f

# 清理未使用的卷
docker volume prune -f
```

## 📞 技术支持

如遇到部署问题，请：

1. 查看本文档的故障排除部分
2. 检查GitHub Issues中的类似问题
3. 创建新的Issue并提供详细信息
4. 联系技术支持团队

---

**注意**: 生产环境部署前请仔细阅读安全配置部分，确保系统安全。
