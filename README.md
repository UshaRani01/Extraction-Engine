# Enterprise AI Agent for Invoice & PO Verification

This project is a production-style starter for autonomous Accounts Payable verification using:
- FastAPI backend
- LangGraph multi-agent workflow
- OCR adapters (PaddleOCR, Azure Document Intelligence, Gemini OCR)
- LLM-based classification and extraction
- RAG policy checks with Qdrant
- PostgreSQL-ready data layer
- React dashboard
- Dockerized local deployment

## Agent Flow

1. OCR Agent
2. Classification Agent
3. Extraction Agent
4. Validation Agent
5. Report Agent
6. Email Agent

## Quick Start

1. Copy environment template:

```bash
cp .env.example .env
```

2. Start everything:

```bash
docker compose up --build
```

3. Open apps:
- API: http://localhost:8000/docs
- Dashboard: http://localhost:5173

## Backend Local (without Docker)

```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Frontend Local (without Docker)

```bash
cd frontend
npm install
npm run dev -- --host
```

## Core API Endpoints

- `POST /v1/verify`: Upload invoice, PO, delivery note and run end-to-end verification
- `GET /v1/runs`: List recent verification runs
- `POST /v1/policies`: Upsert policy text chunks into Qdrant for RAG checks
- `GET /health`: Health check

## Notes

- OCR providers are abstracted and selectable via `OCR_STRATEGY`.
- LLM calls are provider-aware and have safe fallbacks if keys are missing.
- Validation includes quantity, price, currency, GST, missing items, duplicate invoice hash checks.
- Human-in-the-loop can be added by pausing after validation and requiring approval before email dispatch.
- Audit logging and cost tracking are scaffolded in the report payload and DB models.
