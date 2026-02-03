# -*- coding: utf-8 -*-
"""
Simple test to verify memory system components are working
"""
import asyncio
from datetime import datetime
from memory_system_v2 import IntegratedMemorySystem
from config import AppConfig


async def test_connections():
    """Test all component connections"""
    print("Testing Memory System Connections...\n")

    config = AppConfig.from_env()
    memory_system = IntegratedMemorySystem(config)

    try:
        # Initialize all components
        print("1. Initializing components...")
        await memory_system.initialize()

        # Start a session
        session_id = f"test_{datetime.now().strftime('%H%M%S')}"
        memory_system.start_session(session_id)
        print(f"   OK Session started: {session_id}\n")

        # Test Vector Store
        print("2. Testing Vector Store (Qdrant)...")
        await memory_system.store_fact(
            fact="This is a test memory about Python programming",
            entity="test_entity"
        )
        print("   OK Stored test memory")

        results = await memory_system.retrieve_memories(
            query="programming",
            limit=1
        )
        print(f"   OK Retrieved {len(results)} memory\n")

        # Test Graph
        print("3. Testing Knowledge Graph (Neo4j)...")
        await memory_system.store_fact(
            fact="Alice knows Bob",
            entity="alice",
            relationships=[
                {"type": "KNOWS", "target": "bob"}
            ]
        )
        print("   OK Created entity and relationship")

        context = await memory_system.get_entity_history("alice")
        print(f"   OK Retrieved entity context: {len(context.get('relationships', []))} relationships\n")

        print("="*50)
        print("SUCCESS ALL TESTS PASSED!")
        print("="*50)
        print("\nYour Memory System is ready to use!")
        print("\nNext steps:")
        print("  - Try running: python example_usage.py")
        print("  - Check Neo4j Browser: http://localhost:7474")
        print("  - Check Qdrant Console: http://localhost:6333/dashboard")

    except Exception as e:
        print(f"\nX Error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        await memory_system.close()


if __name__ == "__main__":
    asyncio.run(test_connections())
