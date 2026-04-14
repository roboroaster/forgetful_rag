# Forgetful RAG

An internal knowledge-base backend where document relevance **decays over time** unless documents are frequently accessed, simulating how real organizational knowledge ages.

## Architecture

- **FastAPI** — async web framework with Pydantic validation
- **ChromaDB** — vector database with persistent local storage
- **LangChain** — orchestration for embeddings + LLM chain
- **Langfuse** — observability, tracing, and cost tracking
- **Multi-provider LLM** — supports OpenAI and Google Gemini (AI Studio)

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

# 4. Run the server
uvicorn app.main:app --reload

# 5. Open API docs
open http://localhost:8000/docs
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/v1/ingest` | Upload a document into the knowledge base |
| `POST` | `/api/v1/query` | Ask a question (RAG pipeline with time-decay reranking) |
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
