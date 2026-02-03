# Memory System - Docker 完整管理指南

## 🎯 新功能：一体化 Docker 部署

现在所有服务（包括 API）都通过 Docker Compose 管理！

---

## 📦 完整服务列表

| 服务 | 容器名 | 端口 | 状态 |
|------|--------|------|------|
| **Neo4j** | memory-neo4j | 7474, 7687 | ✅ 运行中 |
| **Qdrant** | memory-qdrant | 6333, 6334 | ✅ 运行中 |
| **Redis** | memory-redis | 6379 | ✅ 运行中 |
| **Ollama** | memory-ollama | 11434 | ✅ 运行中 |
| **Memory API** | memory-api | 8000 | 🆕 新增 |

---

## 🚀 一键启动所有服务

### 方式一：后台启动（推荐）

```bash
cd memory-system-deploy
docker-compose up -d
```

### 方式二：前台启动（查看日志）

```bash
docker-compose up
```

### 只启动特定服务

```bash
# 只启动基础服务（不含 API）
docker-compose up -d neo4j qdrant redis ollama

# 只启动 API（需要基础服务先运行）
docker-compose up -d memory-api
```

---

## 🔨 首次构建 API 镜像

### 自动构建（推荐）

```bash
# 构建并启动所有服务
docker-compose up -d --build
```

### 手动构建

```bash
# 只构建 API 镜像
docker-compose build memory-api

# 构建并启动
docker-compose up -d memory-api
```

**注意**: 首次构建需要下载 PyTorch (~915MB) 和 sentence-transformers 模型，可能需要 5-15 分钟。

### 构建优化技巧

如果构建时间过长，可以使用缓存优化：

```bash
# 使用 BuildKit 加速
DOCKER_BUILDKIT=1 docker-compose build memory-api
```

---

## 📊 服务依赖关系

```
memory-api (新)
    ├── depends_on: neo4j (health check)
    ├── depends_on: qdrant
    ├── depends_on: redis
    └── depends_on: ollama
```

API 会自动等待 Neo4j 健康检查通过后再启动。

---

## 🔍 验证部署

### 检查所有容器

```bash
docker ps
```

预期输出：
```
CONTAINER ID   IMAGE                  STATUS
memory-api     memory-system-deploy-memory-api   Up X seconds (healthy)
memory-neo4j   neo4j:5.26-community              Up X seconds (healthy)
memory-qdrant  qdrant/qdrant:v1.12.0             Up X seconds
memory-redis   redis:7-alpine                    Up X seconds
memory-ollama  ollama/ollama:latest              Up X seconds
```

### 测试 API

```bash
# 健康检查
curl http://localhost:8000/health

# 应返回：
# {
#   "status": "healthy",
#   "components": {...}
# }
```

---

## 🛠️ 常用命令

### 启动和停止

```bash
# 启动所有服务
docker-compose up -d

# 停止所有服务
docker-compose stop

# 重启所有服务
docker-compose restart

# 重启特定服务
docker-compose restart memory-api
```

### 查看日志

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f memory-api

# 查看最近 100 行
docker-compose logs --tail=100 memory-api
```

### 更新和重建

```bash
# 重新构建 API（代码更新后）
docker-compose up -d --build memory-api

# 重新拉取镜像
docker-compose pull

# 完全重建
docker-compose down
docker-compose up -d --build
```

### 清理

```bash
# 停止并删除容器（保留数据）
docker-compose down

# 删除容器和数据卷（危险！）
docker-compose down -v
```

---

## 🔧 环境变量配置

API 服务的环境变量在 `docker-compose.yml` 中配置：

```yaml
environment:
  - NEO4J_URI=bolt://neo4j:7687  # 使用 Docker 网络内部地址
  - QDRANT_HOST=qdrant             # 容器名
  - REDIS_HOST=redis
  - OLLAMA_BASE_URL=http://ollama:11434
```

如需修改，编辑 `docker-compose.yml` 后重启：

```bash
docker-compose up -d memory-api
```

---

## 📈 性能优化

### 资源限制

可以在 `docker-compose.yml` 中添加资源限制：

```yaml
memory-api:
  # ... 其他配置
  deploy:
    resources:
      limits:
        cpus: '2'
        memory: 4G
      reservations:
        cpus: '1'
        memory: 2G
```

### 镜像大小优化

当前镜像包含 PyTorch 和 sentence-transformers，约 2-3GB。

如需更小的镜像，可以考虑：
- 使用 `python:3.11-alpine` 基础镜像
- 多阶段构建
- 预构建模型并挂载到容器

---

## 🐛 故障排除

### API 无法启动

**检查日志**:
```bash
docker-compose logs memory-api
```

**常见问题**:
1. Neo4j 健康检查未通过 → 等待 Neo4j 完全启动
2. 端口 8000 被占用 → 修改 docker-compose.yml 中的端口映射
3. 依赖服务未运行 → 先启动基础服务

### 构建失败

**网络问题**: 使用国内镜像
```bash
# 编辑 Dockerfile，在 pip install 前添加：
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

**磁盘空间不足**: 清理 Docker 缓存
```bash
docker system prune -a
```

### API 健康检查失败

```bash
# 手动检查
docker exec memory-api curl http://localhost:8000/health

# 查看详细日志
docker-compose logs --tail=50 memory-api
```

---

## 📝 开发工作流

### 本地开发

如果要在本地运行 API（不用 Docker）：

```bash
cd memory-app
python api.py
```

### Docker 生产部署

```bash
# 构建生产镜像
docker-compose -f docker-compose.yml build

# 启动
docker-compose up -d
```

### 热重载（开发模式）

修改 `Dockerfile` 添加开发模式支持：

```dockerfile
# 开发模式（挂载代码卷）
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

并在 `docker-compose.yml` 中：

```yaml
volumes:
  - ./memory-app:/app
```

---

## 🎯 最佳实践

1. **使用 restart 策略**: API 配置了 `restart: unless-stopped`
2. **健康检查**: API 和 Neo4j 都配置了健康检查
3. **依赖管理**: API 等待 Neo4j 健康后再启动
4. **日志管理**: 使用 `docker-compose logs` 统一查看
5. **数据持久化**: 数据卷已配置，重启不丢失数据

---

## ✅ 验收清单

部署完成后检查：

- [ ] `docker ps` 显示 5 个容器运行
- [ ] `curl http://localhost:8000/health` 返回成功
- [ ] `docker-compose logs memory-api` 无错误日志
- [ ] Neo4j Browser 可访问 (http://localhost:7474)
- [ ] 所有服务健康检查通过

---

## 🎉 完成！

现在你的 Memory System 完全由 Docker 管理：

```bash
# 一条命令启动所有服务
docker-compose up -d

# 一条命令查看所有状态
docker ps

# 一条命令查看所有日志
docker-compose logs -f
```

**享受全自动化的 Memory System！** 🚀
