import os
import time
from typing import Dict, Any, List
import chromadb
from chromadb.utils import embedding_functions
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.pii_guard import redact_pii


class SafeRAGEngine:
    def __init__(self, persist_dir: str = "./chroma_data"):
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        self.collection = self.client.get_or_create_collection(
            name="enterprise_docs",
            embedding_function=self.embed_fn,
            metadata={"hnsw:space": "cosine"},
        )
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=80,
        )

    def ingest_text(self, raw_text: str, source_name: str) -> Dict[str, Any]:
        sanitized_text, redacted_types = redact_pii(raw_text)
        chunks = self.splitter.split_text(sanitized_text)

        if not chunks:
            return {"status": "empty", "chunks_indexed": 0, "pii_redacted": redacted_types}

        ids = [f"{source_name}_chunk_{i}_{int(time.time())}" for i in range(len(chunks))]
        metadatas = [{"source": source_name, "chunk_index": i} for i in range(len(chunks))]

        self.collection.add(documents=chunks, metadatas=metadatas, ids=ids)
        return {
            "status": "indexed",
            "source": source_name,
            "chunks_indexed": len(chunks),
            "pii_redacted": redacted_types,
        }

    def query(self, user_query: str, top_k: int = 3) -> Dict[str, Any]:
        start_time = time.perf_counter()
        clean_query, query_pii = redact_pii(user_query)

        if self.collection.count() == 0:
            return {
                "answer": "Knowledge base is empty. Please ingest documents first.",
                "citations": [],
                "guardrails": {"query_pii_redacted": query_pii, "grounded": False},
                "latency_ms": round((time.perf_counter() - start_time) * 1000, 2),
            }

        results = self.collection.query(query_texts=[clean_query], n_results=top_k)
        docs: List[str] = results.get("documents", [[]])[0]
        metas: List[Dict[str, Any]] = results.get("metadatas", [[]])[0]
        distances: List[float] = results.get("distances", [[]])[0]

        # Hallucination guardrail: reject low-similarity matches
        grounded_chunks = []
        citations = []
        for doc, meta, dist in zip(docs, metas, distances):
            similarity = round(1 - dist, 3)
            if similarity >= 0.35:
                grounded_chunks.append(doc)
                citations.append({
                    "source": meta.get("source"),
                    "chunk_index": meta.get("chunk_index"),
                    "similarity_score": similarity,
                })

        if not grounded_chunks:
            return {
                "answer": "Insufficient grounded context in indexed documents to answer safely.",
                "citations": [],
                "guardrails": {"query_pii_redacted": query_pii, "grounded": False},
                "latency_ms": round((time.perf_counter() - start_time) * 1000, 2),
            }

        context_block = "\n\n".join(grounded_chunks)
        answer = self._generate_response(clean_query, context_block)

        return {
            "answer": answer,
            "citations": citations,
            "guardrails": {"query_pii_redacted": query_pii, "grounded": True},
            "latency_ms": round((time.perf_counter() - start_time) * 1000, 2),
        }

    def _generate_response(self, query: str, context: str) -> str:
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            resp = client.chat.completions.create(
                model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
                temperature=0.0,
                messages=[
                    {
                        "role": "system",
                        "content": "Answer strictly using the provided context. Do not invent facts.",
                    },
                    {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"},
                ],
            )
            return resp.choices[0].message.content or ""

        # Fallback grounded synthesis when running offline without an API key
        return f"Grounded Summary (Local Mode):\n{context}"
