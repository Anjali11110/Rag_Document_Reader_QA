from pydantic import BaseModel
from typing import Optional


class ChatRequest(BaseModel):
    message: str
    collection_name: str = "default"
    conversation_id: Optional[str] = None


class Source(BaseModel):
    document_name: str
    chunk_index: int
    content: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    conversation_id: str


class DocumentInfo(BaseModel):
    id: str
    name: str
    collection_name: str
    chunk_count: int
    created_at: str


class UploadResponse(BaseModel):
    message: str
    document_id: str
    chunk_count: int
    collection_name: str


class DeleteResponse(BaseModel):
    message: str


class CollectionInfo(BaseModel):
    name: str
    document_count: int
    chunk_count: int
