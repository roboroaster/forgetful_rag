# Forgetful RAG

An internal knowledge-base backend where document relevance **decays over time** unless documents are frequently accessed, simulating how real organizational knowledge ages.

## Architecture

- **FastAPI** — async web framework with Pydantic validation
- **ChromaDB** — vector database with persistent local storage
- **LangChain** — orchestration for embeddings + LLM chain
- **Langfuse** — observability, tracing, and cost tracking
- **Multi-provider LLM** — supports OpenAI and Google Gemini (AI Studio)

## Frontend UI (New!)

Forgetful RAG now features a premium, modern chat-centric interface.

### Tech Stack
- **React 18** — with **Vite** for blazing fast HMR and builds.
- **Tailwind CSS v3** — for utility-first, monochrome styling.
- **Framer Motion** — for fluid micro-animations and page transitions.
- **Lucide React** — for crisp, clean iconography.

![Chat Interface](readme_images/sample_chat_view.png)

### Key Features
- **Interactive Chat Interface**: A sleek, dark-mode chat experience mirroring state-of-the-art LLMs.
- **Source Explorer Modal**: Click on "View Sources" beneath any AI response to open a beautiful modal revealing the raw text chunks retrieved by the algorithm.
- **Live RAG Telemetry**: A dynamic dashboard (available as a right-hand sidebar or a bottom status bar) that updates in real-time to show the Average Decay, Freshness, and Popularity scores of the current context window.

![Source Explorer](readme_images/source_chunk_view.png)
![Telemetry Sidebar](readme_images/new_chat_view.png)
![Knowledge Base Ingestion](readme_images/manage_knowledge_base_view.png)

## Provider Configuration

Forgetful RAG supports two LLM providers. Set `LLM_PROVIDER` in your `.env` to choose:

| `LLM_PROVIDER` | Chat Model | Embedding Model | Required Key |
|----------------|------------|-----------------|--------------|
| `openai` (default) | `gpt-4o-mini` | `text-embedding-3-small` | `OPENAI_API_KEY` |
| `google` | `gemini-2.0-flash` | `models/embedding-001` | `GOOGLE_API_KEY` |

**Example — using Google Gemini:**
```bash
LLM_PROVIDER=google
GOOGLE_API_KEY=your-google-api-key
```

> **⚠️ Embedding dimension caveat:** OpenAI and Google produce different embedding dimensions. A ChromaDB collection created with one provider's embeddings **cannot** be queried with the other. Switching providers requires re-ingesting all documents (or using a different `CHROMA_COLLECTION_NAME`).

## Quick Start

```bash
# 1. Create environment
python -m venv .venv && source .venv/bin/activate

# 2. Install dependencies
pip install -e ".[dev]"

# 3. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 4. Run the backend server
uvicorn app.main:app --reload

# 5. Run the frontend (in a new terminal tab)
cd frontend
npm install
npm run dev

# 6. Open the app
# Backend API docs: http://localhost:8000/docs
# Frontend UI: http://localhost:5173
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/v1/ingest` | Upload raw text into the knowledge base |
| `POST` | `/api/v1/ingest/file` | Upload a document file (PDF, DOCX, XLSX, TXT) into the knowledge base |
| `POST` | `/api/v1/query` | Ask a question (RAG pipeline with time-decay reranking) |
| `GET` | `/api/v1/documents` | List all unique documents stored in the knowledge base |
| `PATCH` | `/api/v1/documents/{doc_id}/toggle` | Enable or disable a document from being queried in RAG |
| `DELETE` | `/api/v1/documents/{doc_id}` | Hard delete a document and its chunks |
| `GET` | `/api/v1/documents/{doc_id}/download` | Download the original uploaded file or dynamically-reassembled text |
| `GET` | `/api/v1/health` | Liveness check |
| `GET` | `/api/v1/health/ready` | Readiness check (verifies ChromaDB) |

## Time-Decay Algorithm

Documents are ranked using a composite score:

```
final_score = α · similarity + β · freshness + γ · popularity
```

- **freshness** = `exp(-λ · days_since_last_access)` with a configurable half-life (default: 30 days)
- **popularity** = `log(1 + access_count) / log(1 + max_count)` normalised within each batch
- Default weights: `α=0.50, β=0.35, γ=0.15`

## Testing

```bash
pytest tests/ -v
```

## Docker

```bash
docker compose up --build
```
