import io
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel, Field
from pypdf import PdfReader
from app.rag_engine import SafeRAGEngine

app = FastAPI(
    title="DPDP & PII-Safe Enterprise RAG API",
    description="Privacy-first Retrieval-Augmented Generation microservice with PII redaction and citation guardrails.",
    version="1.0.0",
)

rag_engine = SafeRAGEngine()


class TextIngestRequest(BaseModel):
    source_name: str = Field(..., example="hr_policy_2026.txt")
    content: str = Field(..., min_length=10)


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, example="What is the remote work reimbursement policy?")
    top_k: int = Field(default=3, ge=1, le=10)


@app.get("/health")
def health_check():
    return {"status": "healthy", "indexed_chunks": rag_engine.collection.count()}


@app.post("/ingest/text")
def ingest_text(payload: TextIngestRequest):
    return rag_engine.ingest_text(payload.content, payload.source_name)


@app.post("/ingest/pdf")
async def ingest_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    raw_bytes = await file.read()
    reader = PdfReader(io.BytesIO(raw_bytes))
    extracted_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    return rag_engine.ingest_text(extracted_text, file.filename)


@app.post("/query")
def query_knowledge_base(payload: QueryRequest):
    return rag_engine.query(payload.question, payload.top_k)
