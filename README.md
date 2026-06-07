# RAG Document Reader

A full-stack **Retrieval-Augmented Generation (RAG)** application that lets you upload documents and chat with them using Google Gemini AI. Upload PDFs or text files, ask questions, and get accurate answers streamed in real-time with cited sources.

---

## Features

- **Document Ingestion** — Upload PDF, TXT, and Markdown files
- **Semantic Search** — ChromaDB vector store with Gemini embeddings
- **Streaming Responses** — Server-Sent Events (SSE) for real-time answers
- **Source Citations** — Every answer references the relevant document chunks
- **Multiple Collections** — Organize documents into separate knowledge bases
- **Containerized** — Full Docker Compose setup for easy deployment

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Browser (React + Vite)                │
│         Chat UI  │  Document Sidebar  │  Source Cards    │
└────────────────────────────┬────────────────────────────┘
                             │ /api proxy
                             ▼
┌─────────────────────────────────────────────────────────┐
│                  Backend (FastAPI · port 8000)           │
│                                                         │
│   ┌──────────────┐   ┌───────────────┐                  │
│   │  RAG Service │   │  Doc Processor│                  │
│   │  (Gemini LLM)│   │  (PDF / Text) │                  │
│   └──────┬───────┘   └──────┬────────┘                  │
│          │                  │                           │
│   ┌──────▼──────────────────▼────────┐                  │
│   │        Vector Store              │                  │
│   │   ChromaDB + Gemini Embeddings   │                  │
│   └──────────────────────────────────┘                  │
└─────────────────────────────────────────────────────────┘
```

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| Backend | Python 3.10, FastAPI, Uvicorn |
| LLM & Embeddings | Google Gemini 2.5 Flash + Gemini Embedding |
| Vector Store | ChromaDB (local, persistent) |
| Containerization | Docker, Docker Compose, Nginx |

---

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- A [Google AI Studio](https://aistudio.google.com/) API key

---

### Option 1 — Docker Compose (Recommended)

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd document_reader

# 2. Set your API key
echo "GEMINI_API_KEY=your_key_here" > backend/.env

# 3. Start both services
docker compose up --build

# Frontend → http://localhost:3000
# Backend  → http://localhost:8000
```

---

### Option 2 — Local Development

**Backend**

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key_here

# Start the backend
uvicorn app.main:app --reload --port 8000
```

**Frontend** (in a new terminal)

```bash
cd frontend
npm install
npm run dev

# Open http://localhost:5173
```

---

## Usage

1. **Upload Documents** — Click the sidebar and upload one or more PDF or TXT files.
2. **Create Collections** — Optionally name a collection to keep knowledge bases separate.
3. **Ask Questions** — Type a question in the chat box and hit Enter.
4. **View Sources** — Each answer shows the source chunks it was generated from.

---

## API Reference

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/documents/upload` | Upload and index a document |
| `GET` | `/api/documents/` | List all indexed documents |
| `DELETE` | `/api/documents/{id}` | Remove a document by ID |
| `GET` | `/api/documents/collections/` | List all collections |
| `POST` | `/api/chat/` | Non-streaming chat query |
| `POST` | `/api/chat/stream` | Streaming chat query (SSE) |
| `GET` | `/health` | Health check |

---

## Configuration

All backend configuration is done via `backend/.env`.

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | **required** | Google AI Studio API key |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model for generation |
| `CHROMA_DB_PATH` | `./chroma_db` | Path for ChromaDB persistence |
| `UPLOAD_DIR` | `./uploads` | Directory for uploaded files |
| `MAX_CHUNK_SIZE` | `1000` | Characters per text chunk |
| `CHUNK_OVERLAP` | `200` | Overlap characters between chunks |
| `TOP_K_RESULTS` | `5` | Number of chunks retrieved per query |

---

## Project Structure

```
document_reader/
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI app & CORS setup
│   │   ├── config.py             # Pydantic settings
│   │   ├── models/
│   │   │   └── schemas.py        # Request/response models
│   │   ├── routers/
│   │   │   ├── chat.py           # Chat endpoints (stream + non-stream)
│   │   │   └── documents.py      # Document CRUD endpoints
│   │   └── services/
│   │       ├── document_processor.py  # PDF/text extraction & chunking
│   │       ├── rag_service.py         # RAG query + Gemini generation
│   │       └── vector_store.py        # ChromaDB + Gemini embeddings
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── api/client.ts         # API client with SSE support
│   │   ├── components/
│   │   │   ├── ChatInput.tsx
│   │   │   ├── DocumentSidebar.tsx
│   │   │   ├── MessageList.tsx
│   │   │   └── SourceCard.tsx
│   │   ├── hooks/useChat.ts      # Chat state management
│   │   ├── types/index.ts        # TypeScript interfaces
│   │   └── App.tsx
│   ├── nginx.conf
│   ├── Dockerfile
│   └── package.json
│
└── docker-compose.yml
```

---

## License

MIT
