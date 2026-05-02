# BHIV Transparent Intelligence Engine

> *A system that cannot be understood cannot be trusted.*

A domain-aligned, governed RAG system for Biotech / Human-Machine Interface (HMI) research environments. Every query returns a structured, schema-validated output — not a conversational answer.

---

## What makes this system-grade

| Property | What it means |
|---|---|
| **Domain-aligned** | Grounded in BHIV documents: clinical protocols, calibration SOPs, HMI safety interlocks, gene therapy procedures, governance framework |
| **Structured output** | Every response conforms to a mandatory JSON schema. No free-text-only responses. |
| **Confidence scoring** | Derived from retrieval similarity. Governs whether output is delivered or suppressed. |
| **Governance flags** | `REVIEW_RECOMMENDED`, `HUMAN_REVIEW_REQUIRED`, `SENSITIVE_TOPIC_DETECTED`, `NO_ANSWER_LOW_CONFIDENCE` |
| **Audit trail** | Every query logs: timestamp, model, retrieval time, LLM time, tokens, chunk scores, sources, flags |
| **Safety awareness** | Queries touching dosing, interlocks, adverse events, or regulatory actions automatically require human review |

---

## Architecture

```
User Question
     │
     ▼
┌────────────────────────────────────────────────────────────────┐
│  Streamlit Frontend                                            │
│  - Governance panel (confidence, domain, signal type, flags)   │
│  - Answer with human-review warning if flagged                 │
│  - Retrieved chunks with similarity scores                     │
│  - Full audit trail (expandable)                               │
└───────────────────────────┬────────────────────────────────────┘
                            │ POST /query
                            ▼
┌────────────────────────────────────────────────────────────────┐
│  FastAPI Backend                                               │
│                                                                │
│  1. Retriever → ChromaDB (cosine similarity, top-k chunks)     │
│  2. LLM → OpenRouter API (context-only, temp=0.1)             │
│  3. Governance Engine:                                         │
│     - Compute confidence from retrieval scores                 │
│     - Classify domain and signal type                         │
│     - Raise flags, enforce thresholds                         │
│     - Build audit trail                                        │
│  4. Return structured, schema-validated output                 │
└────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────────────┐
│  ChromaDB (local, persistent)                                  │
│  sentence-transformers: all-MiniLM-L6-v2                       │
│  6 BHIV domain documents, ~150 chunks                          │
└────────────────────────────────────────────────────────────────┘
```

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Add your OPENROUTER_API_KEY
```

Get a free key: https://openrouter.ai/keys

### 3. Ingest documents

```bash
python backend/ingest.py
```

### 4. Run

```bash
# Terminal 1 — Backend
uvicorn backend.api:app --reload --port 8000

# Terminal 2 — Frontend
streamlit run frontend/app.py
```

Open: http://localhost:8501

---

## Switching models

Edit `.env`:

```env
LLM_MODEL=mistralai/mistral-7b-instruct   # default (free)
LLM_MODEL=google/gemma-3-27b-it           # free
LLM_MODEL=deepseek/deepseek-r1            # free
LLM_MODEL=openai/gpt-4o-mini              # paid
```

Restart backend after changing. No code edits needed.

---

## API

### `POST /query`

```json
{ "question": "What is the interlock condition for IL-1.1?", "top_k": 4 }
```

Response (structured, schema-validated):
```json
{
  "query": "...",
  "answer": "...",
  "confidence": 0.87,
  "domain": "hmi",
  "signal_type": "SAFETY_INTERLOCK",
  "system_class": "A",
  "flags": [],
  "requires_human_review": false,
  "threshold_passed": true,
  "retrieved_chunks": [ { "rank": 1, "source": "hmi_safety_interlocks.md", "similarity_score": 0.87, ... } ],
  "sources": ["hmi_safety_interlocks.md"],
  "audit_trail": { "timestamp_utc": "...", "model": "...", "retrieval_time_ms": 41.2, ... }
}
```

---

## Documents

| File | Contents |
|---|---|
| `clinical_trial_protocol.md` | Phase II Parkinson's/HMI trial: eligibility, biosignal thresholds, AE reporting |
| `lab_calibration_sop.md` | BioAcq-9000 calibration SOP, ISO 13485, acceptance criteria |
| `biosignal_processing_guidelines.md` | LFP/EMG/accelerometry pipeline, signal quality index, mandatory schema |
| `hmi_safety_interlocks.md` | Hardware/firmware/software interlock hierarchy, audit requirements |
| `gene_therapy_protocol.md` | AAV9-GBA BSL-2 handling, storage, administration, disposal |
| `governance_framework.md` | AI system classes A/B/C, confidence policy, audit trail requirements |

---

## See also

→ **[REVIEW_PACKET.md](./REVIEW_PACKET.md)** — Design decisions, assumptions, domain alignment rationale, and honest gap assessment.
