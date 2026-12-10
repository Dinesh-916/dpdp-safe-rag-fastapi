#DPDP & PII-Safe Enterprise RAG API

A privacy-first Retrieval-Augmented Generation (RAG) microservice built with FastAPI, ChromaDB, and Docker. It enforces DPDP data privacy rules by redacting sensitive personal identifiers before indexing and blocks ungrounded answers using cosine-similarity thresholds.

Why This Project?

Standard enterprise chatbots expose raw documents to external models and can invent false policies. This microservice acts as a secure middleware layer:
• DPDP Privacy Guardrails: Automatically masks Indian and global identifiers (Aadhaar, PAN, phone numbers, emails) prior to vector embedding and LLM inference.
• Anti-Hallucination Filtering: Rejects queries with low vector similarity (< 0.35) so the assistant refuses safely instead of fabricating facts.
• Verifiable Citations & Latency Tracking: Returns source document names, chunk indices, similarity scores, and end-to-end latency (latency_ms) on every call.
• Offline & Cloud Flexibility: Works out of the box using local Sentence-Transformers (all-MiniLM-L6-v2) or connects to an OpenAI-compatible API when OPENAI_API_KEY is set.

Architecture & Repository Layout

Show Code
Download diagram SVG

How to Run & Test (Both Versions)


Version 1: Local Machine or Docker

1. Clone and install dependencies:bash
git clone https://github.com
cd dpdp-safe-rag-fastapi
pip install -r requirements.txt
Use code with caution.
2. Start the FastAPI server:bash
uvicorn app.main:app --reload
Use code with caution.
Open http://127.0.0 in your browser to access Swagger UI.
3. Or run via Docker:bash
docker build -t dpdp-safe-rag .
docker run -p 8000:8000 dpdp-safe-rag
Use code with caution.

Version 2: Google Colab (Cloud Notebook)

Run these two cells in a Google Colab notebook to launch the API and expose Swagger UI via localtunnel:
python
# Cell 1: Clone repository and install packages
!git clone https://github.com
%cd dpdp-safe-rag-fastapi
!pip install -q -r requirements.txt
Use code with caution.
python
# Cell 2: Start FastAPI and expose port 8000 via localtunnel
import subprocess, time, re

uvicorn_proc = subprocess.Popen(
    ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE
)
time.sleep(5)

!npm install -g localtunnel
print("Your IP address (paste this to unlock localtunnel if prompted):")
!curl icanhazip.com

lt_proc = subprocess.Popen(
    ["lt", "--port", "8000"],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True
)

for line in lt_proc.stdout:
    match = re.search(r"https://[a-zA-Z0-9-]+\.loca\.lt", line)
    if match:
        print(f"\nOpen Swagger UI here: {match.group(0)}/docs")
        break
Use code with caution.
(Copy the printed IP address and paste it into the localtunnel password prompt to open Swagger UI).

Sample API Verification Workflow

1. Ingest Document with PII (POST /ingest/text):json
{
  "source_name": "hr_policy_2026.txt",
  "content": "Remote staff get Rs 3,000 monthly internet allowance. Contact Ravi at +91 9876543210 or ravi@company.com with PAN ABCDE1234F."
}
Use code with caution.
Verifies that PAN, PHONE_IN, and EMAIL are stripped before storage.
2. Query Grounded Policy (POST /query):json
{
  "question": "What is the monthly internet allowance and contact info?",
  "top_k": 3
}
Use code with caution.
Returns the allowance with [REDACTED_PHONE_IN], [REDACTED_EMAIL], and [REDACTED_PAN] plus citations.
3. Test Hallucination Guardrail (POST /query):json
{
  "question": "What is the company car lease policy?",
  "top_k": 3
}
Use code with caution.
Returns "grounded": false and refuses to answer outside the indexed context.

Live Swagger UI Test Results
<img width="1908" height="8389" alt="screencapture-itchy-glasses-play-loca-lt-docs-2026-12-10-12_39_53" src="https://github.com/user-attachments/assets/fa44387e-b9b0-4ea9-aec8-8a2144a59e85" />
