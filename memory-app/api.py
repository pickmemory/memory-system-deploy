# -*- coding: utf-8 -*-
"""
Memory System REST API
Simple FastAPI interface for the memory system
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import asyncio

from memory_system_v2 import IntegratedMemorySystem, get_memory_system
from config import AppConfig

app = FastAPI(title="Memory System API", version="1.0.0")

# Global memory system instance
memory_system: Optional[IntegratedMemorySystem] = None


class StoreFactRequest(BaseModel):
    """Request to store a fact"""
    fact: str
    entity: Optional[str] = None
    relationships: Optional[List[Dict[str, Any]]] = None
    metadata: Optional[Dict[str, Any]] = None


class RetrieveMemoriesRequest(BaseModel):
    """Request to retrieve memories"""
    query: str
    entity_filter: Optional[str] = None
    limit: int = 5


class SessionRequest(BaseModel):
    """Request to start a session"""
    session_id: str


@app.on_event("startup")
async def startup():
    """Initialize memory system on startup"""
    global memory_system
    print("Starting Memory System API...")
    config = AppConfig.from_env()
    memory_system = IntegratedMemorySystem(config)
    await memory_system.initialize()
    print("[OK] Memory System API ready")


@app.on_event("shutdown")
async def shutdown():
    """Close memory system on shutdown"""
    global memory_system
    if memory_system:
        await memory_system.close()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Memory System API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "POST /session": "Start a new session",
            "POST /fact": "Store a fact",
            "POST /retrieve": "Retrieve memories",
            "GET /entity/{entity_id}": "Get entity context",
            "GET /health": "Health check"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "vector_store": "ok",
            "knowledge_graph": "ok",
            "session": "active" if memory_system and memory_system.current_session_id else "inactive"
        }
    }


@app.post("/session")
async def start_session(request: SessionRequest):
    """Start a new memory session"""
    global memory_system
    if not memory_system:
        raise HTTPException(status_code=503, detail="Memory system not initialized")

    memory_system.start_session(request.session_id)
    return {
        "message": "Session started",
        "session_id": request.session_id
    }


@app.post("/fact")
async def store_fact(request: StoreFactRequest):
    """Store a fact in memory"""
    global memory_system
    if not memory_system:
        raise HTTPException(status_code=503, detail="Memory system not initialized")

    try:
        memory_id = await memory_system.store_fact(
            fact=request.fact,
            entity=request.entity,
            relationships=request.relationships,
            metadata=request.metadata
        )

        return {
            "message": "Fact stored successfully",
            "memory_id": memory_id,
            "fact": request.fact[:100] + "..." if len(request.fact) > 100 else request.fact
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/retrieve")
async def retrieve_memories(request: RetrieveMemoriesRequest):
    """Retrieve memories based on semantic search"""
    global memory_system
    if not memory_system:
        raise HTTPException(status_code=503, detail="Memory system not initialized")

    try:
        results = await memory_system.retrieve_memories(
            query=request.query,
            entity_filter=request.entity_filter,
            limit=request.limit
        )

        return {
            "message": f"Found {len(results)} memories",
            "query": request.query,
            "count": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/entity/{entity_id}")
async def get_entity(entity_id: str):
    """Get entity context and history"""
    global memory_system
    if not memory_system:
        raise HTTPException(status_code=503, detail="Memory system not initialized")

    try:
        context = await memory_system.get_entity_history(entity_id)

        return {
            "entity_id": entity_id,
            "context": context
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
