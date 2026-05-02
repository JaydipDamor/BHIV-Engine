# backend/api.py
# FastAPI — exposes /query returning fully governed, schema-compliant output.

import os, sys, time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

from backend.retriever import Retriever
from backend.llm import ask_llm
from backend.governance import build_governance_output
from config import TOP_K_RESULTS, LLM_MODEL, EMBEDDING_MODEL, APP_VERSION, SYSTEM_CLASS

app = FastAPI(
    title="BHIV Transparent Intelligence Engine",
    description="Domain-aligned RAG system for Biotech/HMI with governed, structured outputs.",
    version=APP_VERSION,
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

try:
    retriever = Retriever()
    print("✓ Retriever initialized.")
except Exception as e:
    print(f"✗ Retriever failed: {e}. Run: python backend/ingest.py")
    retriever = None


# ── Request / Response Schemas ────────────────────────────────────────────────

class QueryRequest(BaseModel):
    question: str
    top_k: int = TOP_K_RESULTS


class AuditTrail(BaseModel):
    timestamp_utc: str
    model: str
    retrieval_time_ms: float
    llm_time_ms: float
    prompt_tokens: int
    completion_tokens: int
    top_chunk_score: float
    chunks_retrieved: int
    confidence_thresholds: dict


class RetrievedChunk(BaseModel):
    rank: int
    text: str
    source: str
    chunk_index: int
    similarity_score: float


class StructuredOutput(BaseModel):
    """
    The governed output schema.
    Every field is mandatory — no free-text-only responses.
    """
    query: str
    answer: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    domain: str
    signal_type: str
    system_class: str
    flags: list[str]
    requires_human_review: bool
    threshold_passed: bool
    retrieved_chunks: list[RetrievedChunk]
    sources: list[str]
    audit_trail: AuditTrail


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "service": "BHIV Transparent Intelligence Engine",
        "version": APP_VERSION,
        "status": "running",
        "retriever_ready": retriever is not None,
        "model": LLM_MODEL,
        "embedding_model": EMBEDDING_MODEL,
        "system_class": SYSTEM_CLASS,
    }


@app.get("/stats")
def stats():
    if retriever is None:
        raise HTTPException(503, "Retriever not ready. Run backend/ingest.py.")
    return retriever.stats()


@app.post("/query", response_model=StructuredOutput)
def query(req: QueryRequest):
    """
    Main endpoint. Returns a fully governed, schema-compliant structured output.
    Every response includes: answer, confidence, domain, signal type,
    governance flags, human review requirement, retrieved chunks, and audit trail.
    """
    if retriever is None:
        raise HTTPException(503, "Retriever not ready. Run backend/ingest.py.")
    if not req.question.strip():
        raise HTTPException(400, "Question cannot be empty.")

    # Step 1 — Retrieve
    t0 = time.time()
    chunks = retriever.search(req.question, top_k=req.top_k)
    retrieval_ms = round((time.time() - t0) * 1000, 1)

    # Step 2 — Generate
    t1 = time.time()
    llm_result = ask_llm(req.question, chunks)
    llm_ms = round((time.time() - t1) * 1000, 1)

    # Step 3 — Govern
    output = build_governance_output(
        query=req.question,
        answer=llm_result["answer"],
        chunks=chunks,
        llm_meta=llm_result,
        retrieval_ms=retrieval_ms,
        llm_ms=llm_ms,
    )

    return StructuredOutput(**output)
