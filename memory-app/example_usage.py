"""
Example Usage of Memory System
Demonstrates all memory layers from memory-systems skill
"""
import asyncio
from datetime import datetime, timedelta
from memory_system import IntegratedMemorySystem, get_memory_system
from config import AppConfig


async def main():
    """Demonstrate memory system capabilities"""
    config = AppConfig.from_env()
    memory_system = IntegratedMemorySystem(config)

    try:
        # Initialize
        await memory_system.initialize()

        # Start a session
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        memory_system.start_session(session_id)

        print("\n" + "="*60)
        print("MEMORY SYSTEM DEMONSTRATION")
        print("="*60)

        # Example 1: Store facts with entity tracking
        print("\n📝 Storing facts with entities...")
        await memory_system.store_fact(
            fact="John works as a software engineer at TechCorp",
            entity="john_doe",
            relationships=[
                {
                    "type": "WORKS_AT",
                    "target": "techcorp",
                    "properties": {"since": "2020"}
                }
            ]
        )

        await memory_system.store_fact(
            fact="Sarah is a product manager at TechCorp",
            entity="sarah_smith",
            relationships=[
                {
                    "type": "WORKS_AT",
                    "target": "techcorp"
                },
                {
                    "type": "COLLEAGUE_OF",
                    "target": "john_doe"
                }
            ]
        )

        await memory_system.store_fact(
            fact="TechCorp is a technology company based in San Francisco",
            entity="techcorp",
            relationships=[
                {
                    "type": "LOCATED_IN",
                    "target": "san_francisco"
                }
            ]
        )

        # Example 2: Semantic retrieval
        print("\n🔍 Semantic search for 'software engineer'...")
        results = await memory_system.retrieve_memories(
            query="software engineer",
            limit=3
        )
        for i, result in enumerate(results, 1):
            print(f"  {i}. [{result['score']:.2f}] {result['text']}")

        # Example 3: Entity-based retrieval
        print("\n👤 Entity context for 'john_doe'...")
        john_context = await memory_system.get_entity_history("john_doe")
        if john_context.get("entity"):
            print(f"  Entity: {john_context['entity']}")
            print(f"  Relationships: {len(john_context.get('relationships', []))}")

        # Example 4: Temporal query (time-travel)
        print("\n⏰ Demonstrating temporal validity...")
        past_time = datetime.now() - timedelta(days=30)
        future_time = datetime.now() + timedelta(days=30)

        # Store fact with temporal validity
        await memory_system.store_fact(
            fact="John was a frontend developer before 2023",
            entity="john_doe",
            metadata={
                "valid_from": (datetime.now() - timedelta(days=365)).isoformat(),
                "valid_until": (datetime.now() - timedelta(days=365)).isoformat()
            }
        )

        # Example 5: Session memory
        print("\n💾 Session-based tracking...")
        results = await memory_system.retrieve_memories(
            query="TechCorp",
            limit=5
        )
        print(f"  Found {len(results)} memories in current session")

        # Example 6: Memory consolidation
        print("\n🔄 Running consolidation...")
        await memory_system.consolidate()

        print("\n" + "="*60)
        print("DEMONSTRATION COMPLETE")
        print("="*60)

    finally:
        await memory_system.close()


if __name__ == "__main__":
    asyncio.run(main())
