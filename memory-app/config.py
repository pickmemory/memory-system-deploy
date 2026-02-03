"""
Memory System Configuration
Loads environment variables and provides configuration settings
"""
import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Neo4jConfig:
    uri: str
    user: str
    password: str

    @classmethod
    def from_env(cls) -> "Neo4jConfig":
        return cls(
            uri=os.getenv("NEO4J_URI", "bolt://localhost:7687"),
            user=os.getenv("NEO4J_USER", "neo4j"),
            password=os.getenv("NEO4J_PASSWORD", "memoryPassword123")
        )


@dataclass
class QdrantConfig:
    host: str
    port: int
    collection_name: str = "agent_memories"

    @classmethod
    def from_env(cls) -> "QdrantConfig":
        return cls(
            host=os.getenv("QDRANT_HOST", "localhost"),
            port=int(os.getenv("QDRANT_PORT", "6333"))
        )


@dataclass
class RedisConfig:
    host: str
    port: int
    db: int

    @classmethod
    def from_env(cls) -> "RedisConfig":
        return cls(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", "6379")),
            db=int(os.getenv("REDIS_DB", "0"))
        )


@dataclass
class OllamaConfig:
    base_url: str
    embedding_model: str
    llm_model: str

    @classmethod
    def from_env(cls) -> "OllamaConfig":
        return cls(
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            embedding_model=os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text"),
            llm_model=os.getenv("OLLAMA_LLM_MODEL", "llama3.2")
        )


@dataclass
class MemoryConfig:
    max_session_duration: int
    consolidation_interval: int
    temporal_validity_enabled: bool

    @classmethod
    def from_env(cls) -> "MemoryConfig":
        return cls(
            max_session_duration=int(os.getenv("MEMORY_MAX_SESSION_DURATION", "3600")),
            consolidation_interval=int(os.getenv("MEMORY_CONSOLIDATION_INTERVAL", "86400")),
            temporal_validity_enabled=os.getenv("TEMPORAL_VALIDITY_ENABLED", "true").lower() == "true"
        )


@dataclass
class AppConfig:
    neo4j: Neo4jConfig
    qdrant: QdrantConfig
    redis: RedisConfig
    ollama: OllamaConfig
    memory: MemoryConfig
    log_level: str

    @classmethod
    def from_env(cls) -> "AppConfig":
        return cls(
            neo4j=Neo4jConfig.from_env(),
            qdrant=QdrantConfig.from_env(),
            redis=RedisConfig.from_env(),
            ollama=OllamaConfig.from_env(),
            memory=MemoryConfig.from_env(),
            log_level=os.getenv("LOG_LEVEL", "INFO")
        )
