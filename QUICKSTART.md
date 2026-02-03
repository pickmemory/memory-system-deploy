# 🎯 Memory System - 快速使用卡

## 🚀 一切就绪！

5 个 Docker 容器正在运行：
```
memory-api      ✅ http://localhost:8000
memory-neo4j    ✅ http://localhost:7474
memory-qdrant   ✅ http://localhost:6333
memory-redis    ✅ localhost:6379
memory-ollama   ✅ http://localhost:11434
```

---

## ⚡ 5 分钟快速上手

### 步骤 1: 测试 API（30 秒）

```bash
curl http://localhost:8000/health
```

### 步骤 2: 查看 API 文档（1 分钟）

浏览器打开：http://localhost:8000/docs

这里有完整的交互式 API 文档！

### 步骤 3: 存储第一条记忆（1 分钟）

```bash
curl -X POST http://localhost:8000/session \
  -H "Content-Type: application/json" \
  -d '{"session_id": "demo"}'

curl -X POST http://localhost:8000/fact \
  -H "Content-Type: application/json" \
  -d '{"fact": "我喜欢用 Python 编程", "entity": "user_123"}'
```

### 步骤 4: 检索记忆（30 秒）

```bash
curl -X POST http://localhost:8000/retrieve \
  -H "Content-Type: application/json" \
  -d '{"query": "编程", "limit": 5}'
```

### 步骤 5: 查看 Neo4j 图谱（2 分钟）

浏览器打开：http://localhost:7474
- 用户名: `neo4j`
- 密码: `memoryPassword123`

运行查询：
```cypher
MATCH (n) RETURN n LIMIT 25
```

---

## 📝 Python 集成示例

```python
import requests

API = "http://localhost:8000"

# 启动会话
requests.post(f"{API}/session", json={"session_id": "demo"})

# 存储记忆
requests.post(f"{API}/fact", json={
    "fact": "Alice 是软件工程师",
    "entity": "alice"
})

# 检索记忆
results = requests.post(f"{API}/retrieve", json={
    "query": "工程师"
}).json()

print(f"找到 {results['count']} 条记忆")
for r in results['results']:
    print(f"  - {r['text']}")
```

---

## 🔧 常用命令

```bash
# 查看服务状态
docker ps

# 查看 API 日志
docker-compose logs -f memory-api

# 重启 API
docker-compose restart memory-api

# 停止所有服务
docker-compose stop

# 启动所有服务
docker-compose up -d
```

---

## 📚 完整文档

- **使用指南**: `HOW_TO_USE.md`
- **Docker 指南**: `DOCKER_GUIDE.md`
- **部署报告**: `FINAL_REPORT.md`

---

## 🎊 开始使用！

1. API 文档: http://localhost:8000/docs
2. Neo4j 图谱: http://localhost:7474
3. Qdrant 控制台: http://localhost:6333/dashboard

**祝你使用愉快！** 🚀
