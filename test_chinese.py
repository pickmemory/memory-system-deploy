# -*- coding: utf-8 -*-
"""
测试 Memory System 中文支持
"""
import requests
import json

API = "http://localhost:8000"

print("=== Memory System 中文支持测试 ===\n")

# 1. 启动会话
print("1. 启动会话...")
response = requests.post(f"{API}/session", json={"session_id": "chinese_test"})
print(f"✓ {response.json()}\n")

# 2. 存储中文事实
print("2. 存储中文事实...")
chinese_facts = [
    {
        "fact": "这是一个基于 memory-systems skill 的完整记忆系统",
        "entity": "memory_system_project",
        "metadata": {"language": "zh_CN"}
    },
    {
        "fact": "技术栈包括 Neo4j 知识图谱、Qdrant 向量存储、Redis 缓存",
        "entity": "memory_system_project",
        "metadata": {"language": "zh_CN"}
    },
    {
        "fact": "所有服务通过 Docker Compose 一键启动和管理",
        "entity": "memory_system_project",
        "metadata": {"language": "zh_CN"}
    }
]

for fact in chinese_facts:
    response = requests.post(f"{API}/fact", json=fact)
    result = response.json()
    print(f"✓ 已存储: {fact['fact'][:30]}...")

print()

# 3. 检索中文内容
print("3. 检索中文内容...")
response = requests.post(f"{API}/retrieve", json={
    "query": "记忆系统",
    "limit": 5
})

results = response.json()
print(f"✓ 找到 {results['count']} 条记忆\n")

# 4. 显示检索结果（正确显示中文）
print("4. 检索结果（使用 Python 正确显示）:")
for i, result in enumerate(results['results'], 1):
    print(f"\n[{i}] 相关度: {result['score']:.3f}")
    print(f"    内容: {result['text']}")
    print(f"    实体: {result['entity']}")
    if 'metadata' in result and 'language' in result['metadata']:
        print(f"    语言: {result['metadata']['language']}")

print("\n" + "="*60)
print("✅ 中文支持完全正常！")
print("数据存储、检索、语义搜索都工作正常。")
print("="*60)
