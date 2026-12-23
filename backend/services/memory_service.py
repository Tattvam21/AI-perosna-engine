# backend/services/memory_service.py

from datetime import datetime
from typing import Optional

from services.memory_classifier_service import MemoryDecision, classify_memory

_embedder = None
_collection = None


def get_embedder():
    global _embedder
    if _embedder is None:
        from sentence_transformers import SentenceTransformer
        _embedder = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedder


def get_collection():
    global _collection
    if _collection is None:
        import chromadb
        client = chromadb.Client()
        _collection = client.get_or_create_collection("persona_memory")
    return _collection


def should_store_as_memory(text: str) -> bool:
    return classify_memory(text).store


def decide_memory_storage(text: str) -> MemoryDecision:
    return classify_memory(text)

def store_memory(
    persona_id: str,
    content: str,
    source: str = "user",
    priority: str = "normal",
    label: Optional[int] = None,
):
    embedding = get_embedder().encode(content).tolist()

    metadata = {
        "persona_id": persona_id,
        "source": source,
        "timestamp": datetime.utcnow().isoformat(),
        "priority": priority,
    }
    if label is not None:
        metadata["label"] = label

    get_collection().add(
        documents=[content],
        embeddings=[embedding],
        metadatas=[metadata],    # ✅ CORRECT
        ids=[f"{persona_id}-{datetime.utcnow().timestamp()}"]
    )


def retrieve_memories(persona_id: str, query: str, k: int = 3):
    query_embedding = get_embedder().encode(query).tolist()

    results = get_collection().query(
        query_embeddings=[query_embedding],
        n_results=k,
        where={"persona_id": persona_id}
    )

    if not results or not results["documents"]:
        return []

    return results["documents"][0]
