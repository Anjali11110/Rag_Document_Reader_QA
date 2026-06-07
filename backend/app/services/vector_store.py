import chromadb
from chromadb.config import Settings as ChromaSettings
from google import genai
from app.config import settings
from datetime import datetime, timezone

_chroma_client = None
_genai_client = None


def get_genai_client() -> genai.Client:
    global _genai_client
    if _genai_client is None:
        _genai_client = genai.Client(
            api_key=settings.gemini_api_key,
            http_options={"api_version": "v1"},
        )
    return _genai_client


def get_chroma_client() -> chromadb.PersistentClient:
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(
            path=settings.chroma_db_path,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
    return _chroma_client


def get_or_create_collection(collection_name: str):
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )


EMBEDDING_MODEL = "gemini-embedding-2"


def embed_texts(texts: list[str]) -> list[list[float]]:
    client = get_genai_client()
    embeddings = []
    for text in texts:
        result = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=text,
        )
        embeddings.append(list(result.embeddings[0].values))
    return embeddings


def embed_query(query: str) -> list[float]:
    client = get_genai_client()
    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=query,
    )
    return list(result.embeddings[0].values)


def add_documents(
    collection_name: str,
    document_id: str,
    document_name: str,
    chunks: list[str],
) -> int:
    collection = get_or_create_collection(collection_name)
    now = datetime.now(timezone.utc).isoformat()

    embeddings = embed_texts(chunks)

    ids = [f"{document_id}_{i}" for i in range(len(chunks))]
    metadatas = [
        {
            "document_id": document_id,
            "document_name": document_name,
            "chunk_index": i,
            "created_at": now,
        }
        for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas,
    )
    return len(chunks)


def query_documents(
    collection_name: str,
    query: str,
    top_k: int = 5,
) -> list[dict]:
    collection = get_or_create_collection(collection_name)
    count = collection.count()
    if count == 0:
        return []

    query_embedding = embed_query(query)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, count),
        include=["documents", "metadatas", "distances"],
    )

    output = []
    if not results["documents"] or not results["documents"][0]:
        return output

    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        output.append(
            {
                "content": doc,
                "document_name": meta.get("document_name", "unknown"),
                "chunk_index": meta.get("chunk_index", 0),
                "score": round(1 - dist, 4),
            }
        )
    return output


def delete_document(collection_name: str, document_id: str) -> bool:
    collection = get_or_create_collection(collection_name)
    collection.delete(where={"document_id": document_id})
    return True


def list_documents(collection_name: str) -> list[dict]:
    collection = get_or_create_collection(collection_name)
    results = collection.get(include=["metadatas"])
    if not results["metadatas"]:
        return []

    seen: dict[str, dict] = {}
    for meta in results["metadatas"]:
        doc_id = meta.get("document_id", "")
        if doc_id not in seen:
            seen[doc_id] = {
                "id": doc_id,
                "name": meta.get("document_name", ""),
                "collection_name": collection_name,
                "chunk_count": 0,
                "created_at": meta.get("created_at", ""),
            }
        seen[doc_id]["chunk_count"] += 1

    return list(seen.values())


def get_collection_stats(collection_name: str) -> dict:
    docs = list_documents(collection_name)
    collection = get_or_create_collection(collection_name)
    return {
        "name": collection_name,
        "document_count": len(docs),
        "chunk_count": collection.count(),
    }


def list_collections() -> list[str]:
    client = get_chroma_client()
    return [c.name for c in client.list_collections()]
