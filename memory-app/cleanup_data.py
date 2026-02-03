# -*- coding: utf-8 -*-
"""
清理 Memory System 测试数据
"""
import asyncio
from neo4j import AsyncGraphDatabase
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
import redis.asyncio as redis
from config import AppConfig


async def clear_neo4j(config):
    """清理 Neo4j 知识图谱数据"""
    print("清理 Neo4j 知识图谱...")
    driver = AsyncGraphDatabase.driver(
        config.neo4j.uri,
        auth=(config.neo4j.user, config.neo4j.password)
    )

    async with driver.session() as session:
        # 删除所有关系
        await session.run("MATCH ()-[r]->() DELETE r")
        # 删除所有节点
        await session.run("MATCH (n) DELETE n")
        print("[OK] Neo4j 已清理")

    await driver.close()


async def clear_qdrant(config):
    """清理 Qdrant 向量存储"""
    print("清理 Qdrant 向量存储...")
    client = QdrantClient(
        host=config.qdrant.host,
        port=config.qdrant.port,
        check_compatibility=False
    )

    collection_name = config.qdrant.collection_name

    # 检查集合是否存在
    collections = client.get_collections().collections
    collection_names = [c.name for c in collections]

    if collection_name in collection_names:
        # 删除并重新创建集合
        client.delete_collection(collection_name)
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE)
        )
        print(f"[OK] Qdrant 集合 {collection_name} 已清理并重建")
    else:
        print(f"[INFO] Qdrant 集合 {collection_name} 不存在")


async def clear_redis(config):
    """清理 Redis 缓存"""
    print("清理 Redis 缓存...")
    r = redis.Redis(
        host=config.redis.host,
        port=config.redis.port,
        decode_responses=True
    )

    # 删除所有 session 相关的键
    keys = await r.keys("session:*")
    if keys:
        await r.delete(*keys)
        print(f"[OK] 已删除 {len(keys)} 个 Redis 键")
    else:
        print("[INFO] Redis 中没有 session 数据")

    await r.close()


async def clear_api_sessions():
    """通过 API 清理会话（如果 API 正在运行）"""
    print("检查 API 状态...")
    import urllib.request
    try:
        with urllib.request.urlopen("http://localhost:8000/health", timeout=2) as response:
            if response.status == 200:
                print("[INFO] API 正在运行，会话将在下次启动时重置")
    except:
        print("[INFO] API 未运行或不可访问")


async def main():
    """执行所有清理操作"""
    print("=" * 50)
    print("Memory System 数据清理")
    print("=" * 50)

    # 加载配置
    config = AppConfig.from_env()

    try:
        # 清理各个存储
        await clear_neo4j(config)
        await clear_qdrant(config)
        await clear_redis(config)
        await clear_api_sessions()

        print("\n" + "=" * 50)
        print("清理完成！所有测试数据已清除。")
        print("=" * 50)

    except Exception as e:
        print(f"\n[ERROR] 清理失败: {e}")


if __name__ == "__main__":
    asyncio.run(main())
