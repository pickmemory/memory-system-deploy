# Memory System - Local Deployment

Complete local deployment of memory system based on `memory-systems` skill.

## Architecture

Implements the 5-layer memory architecture from memory-systems skill:

1. **Working Memory** (Context Window) - Zero-latency access
2. **Short-Term Memory** (Redis) - Session-persistent
3. **Long-Term Memory** (Qdrant) - Semantic vector search
4. **Entity Memory** (Neo4j) - Relationship tracking
5. **Temporal Knowledge Graph** (Neo4j) - Time-aware queries

## Components

| Component | Purpose | Access |
|-----------|---------|--------|
| **Neo4j** | Graph database (Layer 4 & 5) | http://localhost:7474 |
| **Qdrant** | Vector store (Layer 3) | http://localhost:6333 |
| **Redis** | Session cache (Layer 2) | localhost:6379 |
| **Ollama** | Local LLM (Optional) | http://localhost:11434 |

## Quick Start

### 1. Start Services

```bash
cd memory-system-deploy
docker-compose up -d
```

### 2. Install Dependencies

```bash
cd memory-app
pip install -r requirements.txt
cp .env.example .env
```

### 3. Run Example

```bash
python example_usage.py
```

## Configuration

Edit `.env` file:

```env
# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=memoryPassword123

# Qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
```

## Memory System API

```python
from memory_system import get_memory_system

# Initialize
memory = await get_memory_system()
memory.start_session("session_123")

# Store facts with entities
await memory.store_fact(
    fact="User prefers dark mode",
    entity="user_123"
)

# Semantic retrieval
results = await memory.retrieve_memories(
    query="user preferences",
    limit=5
)

# Entity context
context = await memory.get_entity_history("user_123")
```

## Features

- ✅ Semantic search (vector RAG)
- ✅ Entity tracking and relationships
- ✅ Temporal validity (time-travel queries)
- ✅ Session-scoped memory
- ✅ Memory consolidation
- ✅ Multi-layer architecture

## Monitoring

Check service status:

```bash
docker ps
docker logs memory-neo4j
docker logs memory-qdrant
docker logs memory-redis
```

Neo4j Browser: http://localhost:7474
- Username: neo4j
- Password: memoryPassword123

## Benchmark Performance

Based on DMR benchmark from memory-systems skill:

| Architecture | Accuracy | Latency |
|--------------|----------|---------|
| Temporal KG | ~95% | ~2.5s |
| Vector RAG | ~70% | Fast |
| Graph RAG | ~85% | Variable |

## Troubleshooting

**Neo4j unhealthy?** Wait 30s for startup:
```bash
docker logs memory-neo4j
```

**Port conflicts?** Edit `docker-compose.yml` ports

**Memory issues?** 32GB RAM is sufficient for development

## Next Steps

1. Deploy Ollama for local embeddings (downloading ~3.2GB)
2. Configure embedding models in `.env`
3. Integrate with your agent application
4. Implement memory consolidation policies
