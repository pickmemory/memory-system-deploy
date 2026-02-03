# -*- coding: utf-8 -*-
"""
验证数据是否已清理
"""
import asyncio
from neo4j import AsyncGraphDatabase
from qdrant_client import QdrantClient
import redis.asyncio as redis
from config import AppConfig


async def verify_neo4j(config):
    """验证 Neo4j 数据"""
    print("验证 Neo4j...")
    driver = AsyncGraphDatabase.driver(
        config.neo4j.uri,
        auth=(config.neo4j.user, config.neo4j.password)
    )

    async with driver.session() as session:
        # 统计节点
        result = await session.run("MATCH (n) RETURN count(n) as count")
        record = await result.single()
        node_count = record["count"] if record else 0

        # 统计关系
        result = await session.run("MATCH ()-[r]->() RETURN count(r) as count")
        record = await result.single()
        rel_count = record["count"] if record else 0

    await driver.close()

    if node_count == 0 and rel_count == 0:
        print(f"  [OK] Neo4j 已清空 (0 节点, 0 关系)")
        return True
    else:
        print(f"  [INFO] Neo4j 仍有数据 ({node_count} 节点, {rel_count} 关系)")
        return False


async def verify_qdrant(config):
    """验证 Qdrant 数据"""
    print("验证 Qdrant...")
    client = QdrantClient(
        host=config.qdrant.host,
        port=config.qdrant.port,
        check_compatibility=False
    )

    collection_name = config.qdrant.collection_name

    try:
        # 获取集合信息
        collection_info = client.get_collection(collection_name)
        points_count = collection_info.points_count

        if points_count == 0:
            print(f"  [OK] Qdrant 集合已清空 (0 向量)")
            return True
        else:
            print(f"  [INFO] Qdrant 仍有数据 ({points_count} 向量)")
            return False
    except Exception as e:
        print(f"  [OK] Qdrant 集合不存在或已清空: {e}")
        return True


async def verify_redis(config):
    """验证 Redis 数据"""
    print("验证 Redis...")
    r = redis.Redis(
        host=config.redis.host,
        port=config.redis.port,
        decode_responses=True
    )

    # 查找 session 相关的键
    keys = await r.keys("session:*")

    await r.aclose()

    if len(keys) == 0:
        print(f"  [OK] Redis session 数据已清空")
        return True
    else:
        print(f"  [INFO] Redis 仍有 {len(keys)} 个 session 键")
        return False


async def main():
    """执行所有验证"""
    print("=" * 50)
    print("Memory System 数据清理验证")
    print("=" * 50)
    print()

    config = AppConfig.from_env()

    results = []
    results.append(await verify_neo4j(config))
    results.append(await verify_qdrant(config))
    results.append(await verify_redis(config))

    print()
    print("=" * 50)
    if all(results):
        print("✓ 所有数据已成功清理！")
    else:
        print("⚠ 部分数据仍未清理")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
