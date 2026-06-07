import uuid
import json
from google import genai
from google.genai import types
from app.config import settings
from app.services.vector_store import query_documents
from app.models.schemas import Source

_client = None

SYSTEM_PROMPT = (
    "You are a helpful assistant that answers questions based on the provided context documents.\n"
    "Instructions:\n"
    "- Answer only based on the provided context. If the context doesn't contain enough information, say so clearly.\n"
    "- Be concise and accurate.\n"
    "- When referencing information, mention the source document name.\n"
    "- If asked something outside the context, politely redirect to what's available."
)


def get_client() -> genai.Client:
    global _client
    if _client is None:
        # v1beta required for system_instruction support in generate_content
        _client = genai.Client(api_key=settings.gemini_api_key)
    return _client


def build_context_prompt(query: str, sources: list[dict]) -> str:
    context_blocks = []
    for i, s in enumerate(sources, 1):
        context_blocks.append(
            f"[Source {i}: {s['document_name']} (chunk {s['chunk_index']})]:\n{s['content']}"
        )
    context = "\n\n---\n\n".join(context_blocks)
    return f"Context:\n{context}\n\nQuestion: {query}"


def answer_query(
    query: str,
    collection_name: str = "default",
    conversation_id: str | None = None,
) -> dict:
    if not conversation_id:
        conversation_id = str(uuid.uuid4())

    raw_sources = query_documents(
        collection_name=collection_name,
        query=query,
        top_k=settings.top_k_results,
    )

    if not raw_sources:
        return {
            "answer": "No documents found in the knowledge base. Please upload some documents first.",
            "sources": [],
            "conversation_id": conversation_id,
        }

    prompt = build_context_prompt(query, raw_sources)
    client = get_client()

    response = client.models.generate_content(
        model=settings.gemini_model,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            max_output_tokens=2048,
        ),
        contents=prompt,
    )

    sources = [
        Source(
            document_name=s["document_name"],
            chunk_index=s["chunk_index"],
            content=s["content"],
            score=s["score"],
        )
        for s in raw_sources
    ]

    return {
        "answer": response.text,
        "sources": sources,
        "conversation_id": conversation_id,
    }


def stream_answer_query(
    query: str,
    collection_name: str = "default",
    conversation_id: str | None = None,
):
    if not conversation_id:
        conversation_id = str(uuid.uuid4())

    raw_sources = query_documents(
        collection_name=collection_name,
        query=query,
        top_k=settings.top_k_results,
    )

    sources = [
        {
            "document_name": s["document_name"],
            "chunk_index": s["chunk_index"],
            "content": s["content"],
            "score": s["score"],
        }
        for s in raw_sources
    ]

    yield f"data: {json.dumps({'type': 'sources', 'sources': sources, 'conversation_id': conversation_id})}\n\n"

    if not raw_sources:
        yield f"data: {json.dumps({'type': 'token', 'token': 'No documents found. Please upload documents first.'})}\n\n"
        yield f"data: {json.dumps({'type': 'done'})}\n\n"
        return

    prompt = build_context_prompt(query, raw_sources)
    client = get_client()

    for chunk in client.models.generate_content_stream(
        model=settings.gemini_model,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            max_output_tokens=2048,
        ),
        contents=prompt,
    ):
        if chunk.text:
            yield f"data: {json.dumps({'type': 'token', 'token': chunk.text})}\n\n"

    yield f"data: {json.dumps({'type': 'done'})}\n\n"
