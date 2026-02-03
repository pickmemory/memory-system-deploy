# -*- coding: utf-8 -*-
"""
测试 Memory System API
"""
import requests
import json

API_BASE = "http://localhost:8000"

print("=" * 50)
print("Memory System API 测试")
print("=" * 50)

# 1. 健康检查
print("\n1. 健康检查...")
response = requests.get(f"{API_BASE}/health")
print(f"状态: {response.status_code}")
print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")

# 2. 启动会话
print("\n2. 启动会话...")
response = requests.post(f"{API_BASE}/session", json={"session_id": "test_session_001"})
print(f"状态: {response.status_code}")
print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")

# 3. 存储事实
print("\n3. 存储事实...")
fact_data = {
    "fact": "测试数据：用户偏好使用Python进行数据科学",
    "entity": "user_test",
    "metadata": {"type": "preference", "topic": "python"}
}
response = requests.post(f"{API_BASE}/fact", json=fact_data)
print(f"状态: {response.status_code}")
print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")

# 4. 存储更多事实
print("\n4. 存储更多事实...")
facts = [
    {"fact": "Alice 是软件工程师，专精于后端开发", "entity": "alice"},
    {"fact": "Bob 是前端开发专家，熟悉 Vue.js", "entity": "bob"},
    {"fact": "用户正在学习知识图谱技术", "entity": "user_test"}
]

for i, fact in enumerate(facts, 1):
    response = requests.post(f"{API_BASE}/fact", json=fact)
    print(f"  事实 {i}: {response.status_code} - {response.json().get('message', 'OK')}")

# 5. 检索记忆
print("\n5. 检索记忆...")
response = requests.post(f"{API_BASE}/retrieve", json={"query": "Python 编程", "limit": 5})
print(f"状态: {response.status_code}")
result = response.json()
print(f"找到 {result['count']} 条记忆:")
for mem in result['results']:
    print(f"  - [{mem['score']:.2f}] {mem['text']}")

# 6. 获取实体上下文
print("\n6. 获取实体上下文 (user_test)...")
response = requests.get(f"{API_BASE}/entity/user_test")
print(f"状态: {response.status_code}")
result = response.json()
print(f"实体: {result['entity_id']}")
if result.get('context'):
    print(f"上下文: {json.dumps(result['context'], ensure_ascii=False, indent=2)}")

print("\n" + "=" * 50)
print("测试完成！")
print("=" * 50)
