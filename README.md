# DPDP & PII-Safe Enterprise RAG API

A privacy-first **Retrieval-Augmented Generation (RAG)** microservice built with **FastAPI**, **ChromaDB**, and **Docker**. It enforces **DPDP data privacy rules** by redacting sensitive personal identifiers before indexing and blocks ungrounded answers using cosine-similarity thresholds.

---

## Why This Project?

Standard enterprise chatbots expose raw documents to external models and can invent false policies. This microservice acts as a secure middleware layer:

* **DPDP Privacy Guardrails:** Automatically masks Indian and global identifiers (Aadhaar, PAN, phone numbers, emails) prior to vector embedding and LLM inference.
* **Anti-Hallucination Filtering:** Rejects queries with low vector similarity (`< 0.35`) so the assistant refuses safely instead of fabricating facts.
* **Verifiable Citations & Latency Tracking:** Returns source document names, chunk indices, similarity scores, and end-to-end latency (`latency_ms`) on every call.
* **Offline & Cloud Flexibility:** Works out of the box using local Sentence-Transformers (`all-MiniLM-L6-v2`) or connects to an OpenAI-compatible API when `OPENAI_API_KEY` is set.

---
<img width="1908" height="8389" alt="screencapture-itchy-glasses-play-loca-lt-docs-2026-12-10-12_39_53" src="https://github.com/user-attachments/assets/f6e02042-e725-40a4-a71e-441ab66ba4fe" />

## Architecture & Repository Layout

```text
dpdp-safe-rag-fastapi/
├── app/
│   ├── pii_guard.py      # Regex-based PII detection & masking
│   ├── rag_engine.py     # Chunking, ChromaDB indexing & similarity guardrails
│   └── main.py           # FastAPI REST endpoints (/health, /ingest, /query)
├── requirements.txt
├── Dockerfile
├── swagger_test_demo.png # Live API verification screenshot
└── README.md
<img width="1908" height="8389" alt="screencapture-itchy-glasses-play-loca-lt-docs-2026-12-10-12_39_53" src="https://github.com/user-attachments/assets/02bed2f2-87b8-4afc-85eb-fa5e2b81a034" />
