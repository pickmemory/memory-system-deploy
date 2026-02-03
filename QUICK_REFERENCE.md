# Memory System - 快速参考卡

## 🚀 一键启动

```bash
# 启动所有服务
cd memory-system-deploy
docker-compose up -d

# 启动 API
cd memory-app
python api.py

# 运行测试
python test_simple.py
```

## 🔑 重要凭证

| 服务 | 地址 | 凭证 |
|------|------|------|
| Neo4j Browser | http://localhost:7474 | neo4j / memoryPassword123 |
| Qdrant Console | http://localhost:6333/dashboard | 无需认证 |
| API 接口 | http://localhost:8000 | 无需认证 |
| Ollama API | http://localhost:11434 | 无需认证 |

## 📡 API 端点

```bash
# 健康检查
GET http://localhost:8000/health

# 启动会话
POST http://localhost:8000/session
{"session_id": "user_123"}

# 存储事实
POST http://localhost:8000/fact
{
  "fact": "User likes Python",
  "entity": "user_123"
}

# 检索记忆
POST http://localhost:8000/retrieve
{
  "query": "programming preferences",
  "limit": 5
}

# 实体上下文
GET http://localhost:8000/entity/user_123
```

## 🔧 常用命令

```bash
# 查看服务状态
docker ps

# 查看日志
docker-compose logs -f [service_name]

# 重启服务
docker-compose restart

# 停止服务
docker-compose stop

# Neo4j 查询
docker exec -it memory-neo4j cypher-shell -u neo4j -p memoryPassword123

# Redis CLI
docker exec -it memory-redis redis-cli

# Ollama 模型列表
docker exec memory-ollama ollama list
```

## 📊 架构概览

```
┌─────────────────────────────────┐
│       Agent 应用                │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│     IntegratedMemorySystem      │
│   (memory_systems skill 实现)   │
├─────────────────────────────────┤
│  Layer 2: Redis     (会话)      │
│  Layer 3: Qdrant    (向量)      │
│  Layer 4: Neo4j     (实体)      │
│  Layer 5: Neo4j     (时序)      │
└─────────────────────────────────┘
```

## ⚡ 快速测试

```python
import asyncio
from memory_system_v2 import IntegratedMemorySystem
from config import AppConfig

async def test():
    config = AppConfig.from_env()
    memory = IntegratedMemorySystem(config)
    await memory.initialize()
    memory.start_session("test")

    await memory.store_fact("Hello, world!", entity="test")
    results = await memory.retrieve_memories("greeting")
    print(results)

    await memory.close()

asyncio.run(test())
```

## 📈 性能基准

- Vector RAG: 60-70% 准确率，<0.5s 延迟
- Graph RAG: 75-85% 准确率，可变延迟
- Temporal KG: 94.8% 准确率，~2.5s 延迟

## 🆘 故障排除

| 问题 | 解决方案 |
|------|---------|
| Neo4j unhealthy | 等待 30-60s 或 `docker restart memory-neo4j` |
| 端口冲突 | 编辑 docker-compose.yml 修改端口 |
| API 无响应 | 检查 `docker ps` 和 `python api.py` 是否运行 |
| 内存不足 | 调整 Neo4j 内存限制或关闭其他应用 |

## 📚 文档索引

- `FINAL_REPORT.md` - 完整部署报告
- `SETUP_GUIDE.md` - 详细安装指南
- `memory-app/README.md` - 项目文档
- `~/.factory/skills/memory-systems/SKILL.md` - Skill 规范

---

**状态**: ✅ 完全就绪
**版本**: 1.0.0
**日期**: 2026-02-02
