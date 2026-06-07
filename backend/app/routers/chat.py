from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from app.models.schemas import ChatRequest, ChatResponse
from app.services.rag_service import answer_query, stream_answer_query

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    result = answer_query(
        query=request.message,
        collection_name=request.collection_name,
        conversation_id=request.conversation_id,
    )
    return ChatResponse(**result)


@router.post("/stream")
async def chat_stream(request: ChatRequest):
    return StreamingResponse(
        stream_answer_query(
            query=request.message,
            collection_name=request.collection_name,
            conversation_id=request.conversation_id,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
