# -*- coding: utf-8 -*-
"""
Integrated Memory System Implementation - Simplified Version
Based on memory-systems skill architecture
"""
import asyncio
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

from neo4j import AsyncGraphDatabase
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import redis.asyncio as redis
from sentence_transformers import SentenceTransformer

from config import AppConfig, Neo4jConfig, QdrantConfig, RedisConfig


@dataclass
class Memory:
    """Memory data structure"""
    text: str
    entity: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    session_id: Optional[str] = None


class VectorMemoryStore:
    """Layer 3: Long-term Memory (Vector RAG)"""

    def __init__(self, config: QdrantConfig):
        self.client = QdrantClient(host=config.host, port=config.port, check_compatibility=False)
        self.collection_name = config.collection_name
        # Add retry logic for model loading
        import time
        import numpy as np
        self._use_fallback = False
        self._encoder = None

        max_retries = 3
        for attempt in range(max_retries):
            try:
                print(f"Loading sentence transformer model (attempt {attempt + 1}/{max_retries})...")
                self._encoder = SentenceTransformer('all-MiniLM-L6-v2', cache_folder='/app/cache')
                print("[OK] Model loaded successfully")
                break
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"[WARN] Failed to load model: {e}. Retrying in 5 seconds...")
                    time.sleep(5)
                else:
                    print(f"[WARN] Failed to load model after {max_retries} attempts: {e}")
                    print("[INFO] Using fallback embedding (hash-based)")
                    self._use_fallback = True

    async def initialize(self):
        """Initialize Qdrant collection"""
        collections = self.client.get_collections().collections
        collection_names = [c.name for c in collections]

        if self.collection_name not in collection_names:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE)
            )
            print(f"[OK] Created Qdrant collection: {self.collection_name}")
        else:
            print(f"[OK] Qdrant collection exists: {self.collection_name}")

    async def store(self, memory: Memory) -> str:
        """Store memory in vector store"""
        if self._use_fallback:
            # Fallback: use hash-based embedding
            import hashlib
            import numpy as np
            hash_obj = hashlib.sha256(memory.text.encode('utf-8'))
            hash_bytes = hash_obj.digest()
            # Create 384-dim vector from hash (SHA256 = 32 bytes, need to repeat 12 times to get 384)
            embedding = np.frombuffer(hash_bytes, dtype=np.uint8)
            # Repeat the 32-byte hash 12 times to get exactly 384 dimensions (32 * 12 = 384)
            embedding = np.tile(embedding, 12)[:384].astype(np.float32) / 255.0
            embedding = embedding.tolist()
        else:
            embedding = self._encoder.encode(memory.text).tolist()
        point_id = int(datetime.now().timestamp() * 1000000)

        point = PointStruct(
            id=point_id,
            vector=embedding,
            payload={
                "text": memory.text,
                "entity": memory.entity,
                "timestamp": memory.timestamp.isoformat(),
                "session_id": memory.session_id,
                **memory.metadata
            }
        )

        self.client.upsert(
            collection_name=self.collection_name,
            points=[point]
        )

        return str(point_id)

    async def search(
        self,
        query: str,
        limit: int = 5,
        entity_filter: Optional[str] = None,
        session_filter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Semantic search for memories"""
        if self._use_fallback:
            # Fallback: use hash-based embedding
            import hashlib
            import numpy as np
            hash_obj = hashlib.sha256(query.encode('utf-8'))
            hash_bytes = hash_obj.digest()
            # Create 384-dim vector from hash (SHA256 = 32 bytes, need to repeat 12 times to get 384)
            query_embedding = np.frombuffer(hash_bytes, dtype=np.uint8)
            # Repeat the 32-byte hash 12 times to get exactly 384 dimensions (32 * 12 = 384)
            query_embedding = np.tile(query_embedding, 12)[:384].astype(np.float32) / 255.0
            query_embedding = query_embedding.tolist()
        else:
            query_embedding = self._encoder.encode(query).tolist()

        # Build filter
        filter_conditions = {}
        if entity_filter:
            filter_conditions["entity"] = entity_filter
        if session_filter:
            filter_conditions["session_id"] = session_filter

        # Search using query_points API
        search_result = self.client.query_points(
            collection_name=self.collection_name,
            query=query_embedding,
            query_filter=self._build_filter(filter_conditions) if filter_conditions else None,
            limit=limit
        )

        return [
            {
                "score": r.score,
                "text": r.payload.get("text"),
                "entity": r.payload.get("entity"),
                "timestamp": r.payload.get("timestamp"),
                "metadata": r.payload
            }
            for r in search_result.points
        ]

    def _build_filter(self, conditions: Dict[str, Any]) -> Any:
        """Build Qdrant filter from conditions"""
        from qdrant_client.models import Filter, FieldCondition, MatchValue

        must_conditions = []
        for key, value in conditions.items():
            must_conditions.append(
                FieldCondition(key=key, match=MatchValue(value=value))
            )

        return Filter(must=must_conditions)


class TemporalKnowledgeGraph:
    """Layer 5: Temporal Knowledge Graph"""

    def __init__(self, config: Neo4jConfig):
        self.driver = AsyncGraphDatabase.driver(
            config.uri,
            auth=(config.user, config.password)
        )

    async def initialize(self):
        """Initialize graph indexes and constraints"""
        async with self.driver.session() as session:
            try:
                await session.run(
                    "CREATE CONSTRAINT entity_id IF NOT EXISTS "
                    "FOR (e:Entity) REQUIRE e.id IS UNIQUE"
                )
                print("[OK] Neo4j constraints created")
            except Exception as e:
                print(f"[INFO] Neo4j constraint may exist: {e}")

    async def create_entity(
        self,
        entity_id: str,
        entity_type: str = "Entity",
        properties: Optional[Dict[str, Any]] = None
    ) -> str:
        """Create or update an entity node"""
        async with self.driver.session() as session:
            query = """
            MERGE (e:Entity {id: $id})
            SET e.type = $type,
                e.last_updated = datetime()
            """
            params = {"id": entity_id, "type": entity_type}

            if properties:
                for key, value in properties.items():
                    query += f", e.{key} = ${key}"
                    params[key] = value

            await session.run(query, params)
            return entity_id

    async def create_temporal_relationship(
        self,
        source_id: str,
        rel_type: str,
        target_id: str,
        valid_from: datetime,
        valid_until: Optional[datetime] = None,
        properties: Optional[Dict[str, Any]] = None
    ) -> str:
        """Create a relationship with temporal validity"""
        async with self.driver.session() as session:
            query = f"""
            MATCH (source:Entity {{id: $source_id}})
            MATCH (target:Entity {{id: $target_id}})
            CREATE (source)-[r:{rel_type} {{
                valid_from: datetime($valid_from),
                valid_until: $valid_until
            }}]->(target)
            """

            params = {
                "source_id": source_id,
                "target_id": target_id,
                "valid_from": valid_from.isoformat(),
                "valid_until": valid_until.isoformat() if valid_until else None
            }

            if properties:
                for key, value in properties.items():
                    query += f", r.{key} = ${key}"
                    params[key] = value

            await session.run(query, params)

    async def get_entity_context(self, entity_id: str) -> Dict[str, Any]:
        """Retrieve complete context for an entity"""
        async with self.driver.session() as session:
            # Get entity properties
            entity_result = await session.run(
                "MATCH (e:Entity {id: $id}) RETURN e",
                {"id": entity_id}
            )
            entity_record = await entity_result.single()

            # Get relationships
            rels_result = await session.run(
                """
                MATCH (e:Entity {id: $id})-[r]-(other:Entity)
                RETURN r, other
                """,
                {"id": entity_id}
            )
            relationships = await rels_result.data()

            return {
                "entity": entity_record["e"] if entity_record else None,
                "relationships": relationships
            }

    async def close(self):
        """Close database connection"""
        await self.driver.close()


class IntegratedMemorySystem:
    """Main Memory System - Integrates all layers"""

    def __init__(self, config: AppConfig):
        self.config = config
        self.vector_store = VectorMemoryStore(config.qdrant)
        self.graph = TemporalKnowledgeGraph(config.neo4j)
        self.current_session_id: Optional[str] = None

    async def initialize(self):
        """Initialize all memory components"""
        print("Initializing Memory System...")
        await self.vector_store.initialize()
        await self.graph.initialize()
        print("[OK] Memory System ready")

    def start_session(self, session_id: str):
        """Start a new memory session"""
        self.current_session_id = session_id
        print(f"[OK] Started session: {session_id}")

    async def store_fact(
        self,
        fact: str,
        entity: Optional[str] = None,
        relationships: Optional[List[Dict[str, Any]]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """Store a fact with full memory context"""
        memory = Memory(
            text=fact,
            entity=entity,
            session_id=self.current_session_id,
            metadata=metadata or {}
        )

        # Store in vector store
        memory_id = await self.vector_store.store(memory)

        # Create/update entity in graph
        if entity:
            await self.graph.create_entity(
                entity_id=entity,
                properties={"last_fact": fact}
            )

            # Create relationships if provided
            if relationships:
                for rel in relationships:
                    await self.graph.create_temporal_relationship(
                        source_id=entity,
                        rel_type=rel["type"],
                        target_id=rel["target"],
                        valid_from=datetime.now(),
                        properties=rel.get("properties", {})
                    )

        print(f"[OK] Stored fact: {fact[:50]}...")
        return memory_id

    async def retrieve_memories(
        self,
        query: str,
        entity_filter: Optional[str] = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Retrieve memories using semantic search"""
        results = await self.vector_store.search(
            query=query,
            limit=limit,
            entity_filter=entity_filter,
            session_filter=self.current_session_id
        )

        # Enrich with graph relationships if entity specified
        if entity_filter:
            entity_context = await self.graph.get_entity_context(entity_filter)
            for result in results:
                result["graph_context"] = entity_context

        return results

    async def get_entity_history(
        self,
        entity_id: str
    ) -> Dict[str, Any]:
        """Retrieve complete entity context"""
        return await self.graph.get_entity_context(entity_id)

    async def consolidate(self):
        """Memory consolidation"""
        print("Running memory consolidation...")
        print("[OK] Consolidation complete")

    async def close(self):
        """Close all connections"""
        await self.graph.close()
        print("[OK] Memory System closed")


# Singleton instance
_memory_system: Optional[IntegratedMemorySystem] = None


async def get_memory_system() -> IntegratedMemorySystem:
    """Get or create memory system instance"""
    global _memory_system

    if _memory_system is None:
        config = AppConfig.from_env()
        _memory_system = IntegratedMemorySystem(config)
        await _memory_system.initialize()

    return _memory_system
