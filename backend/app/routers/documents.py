import os
import shutil
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.config import settings
from app.services.document_processor import (
    generate_document_id,
    extract_text,
    chunk_text,
)
from app.services.vector_store import (
    add_documents,
    delete_document,
    list_documents,
    get_collection_stats,
    list_collections,
)
from app.models.schemas import (
    UploadResponse,
    DeleteResponse,
    DocumentInfo,
    CollectionInfo,
)

router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    collection_name: str = Form(default="default"),
):
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    document_id = generate_document_id()
    save_path = os.path.join(settings.upload_dir, f"{document_id}{ext}")

    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        text = extract_text(save_path, file.filename)
        if not text.strip():
            raise HTTPException(status_code=400, detail="Document appears to be empty.")

        chunks = chunk_text(text)
        if not chunks:
            raise HTTPException(status_code=400, detail="Could not extract text chunks.")

        chunk_count = add_documents(
            collection_name=collection_name,
            document_id=document_id,
            document_name=file.filename,
            chunks=chunks,
        )

        return UploadResponse(
            message="Document uploaded and indexed successfully.",
            document_id=document_id,
            chunk_count=chunk_count,
            collection_name=collection_name,
        )
    except HTTPException:
        raise
    except Exception as e:
        os.remove(save_path)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=list[DocumentInfo])
async def list_all_documents(collection_name: str = "default"):
    docs = list_documents(collection_name)
    return [DocumentInfo(**d) for d in docs]


@router.delete("/{document_id}", response_model=DeleteResponse)
async def remove_document(document_id: str, collection_name: str = "default"):
    delete_document(collection_name, document_id)
    return DeleteResponse(message=f"Document {document_id} deleted successfully.")


@router.get("/collections/", response_model=list[CollectionInfo])
async def get_collections():
    names = list_collections()
    return [
        CollectionInfo(**get_collection_stats(name)) for name in names
    ]


@router.get("/collections/{collection_name}/stats", response_model=CollectionInfo)
async def get_collection_info(collection_name: str):
    return CollectionInfo(**get_collection_stats(collection_name))
