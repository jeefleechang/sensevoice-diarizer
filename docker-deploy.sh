# Docker构建和部署脚本

# 构建Docker镜像
docker build -t sensevoice-diarization:latest .

# 运行容器（开发模式）
docker run -d \
  --name sensevoice-dev \
  -p 5000:5000 \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/web_uploads:/app/web_uploads \
  -v $(pwd)/web_outputs:/app/web_outputs \
  -v $(pwd)/config.yaml:/app/config.yaml \
  sensevoice-diarization:latest

# 运行容器（生产模式）
docker run -d \
  --name sensevoice-prod \
  -p 5000:5000 \
  --restart unless-stopped \
  -v sensevoice-models:/app/models \
  -v sensevoice-uploads:/app/web_uploads \
  -v sensevoice-outputs:/app/web_outputs \
  sensevoice-diarization:latest

# 使用Docker Compose
docker-compose up -d

# 查看日志
docker logs -f sensevoice-dev

# 停止容器
docker stop sensevoice-dev
docker rm sensevoice-dev

# 清理
docker system prune -f
