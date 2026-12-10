# DPDP & PII-Safe Enterprise RAG API

A privacy-first **Retrieval-Augmented Generation (RAG)** microservice built with **FastAPI**, **ChromaDB**, and **Docker**. Designed to align with **DPDP data protection standards** by redacting sensitive Personally Identifiable Information (Aadhaar, PAN, phone numbers, emails) before vector indexing and enforcing cosine-similarity hallucination guardrails.

## Key Features
- **Automated PII Redaction:** Strips Indian and global identifiers prior to embedding and LLM inference.
- **Hallucination Guardrails:** Blocks low-similarity responses (`cosine similarity < 0.35`) and attaches source chunk citations.
- **Latency Observability:** Reports end-to-end retrieval and generation latency in milliseconds on every query.
- **Dual Execution Mode:** Runs fully offline using local Sentence-Transformers or connects to an OpenAI-compatible LLM when `OPENAI_API_KEY` is configured.

## Project Structure
```text
dpdp-safe-rag-fastapi/
├── app/
│   ├── pii_guard.py
│   ├── rag_engine.py
│   └── main.py
├── requirements.txt
├── Dockerfile
└── README.md
