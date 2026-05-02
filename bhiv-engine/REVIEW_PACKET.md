# REVIEW_PACKET.md

## BHIV Transparent Intelligence Engine
### Task 2 — Domain-Aligned Transparent Intelligence Engine (Biotech / HMI)

---

## 1. What This System Is

This is a **domain-aligned, governed RAG system** for Biotech / Human-Machine Interface (HMI) research environments.

It is not a general-purpose chatbot. Every output is:
- Grounded exclusively in domain documentation (no hallucination from model priors)
- Structured to a mandatory output schema (not conversational text)
- Governed by confidence thresholds and safety flags
- Fully auditable (every query produces a complete audit trail)

The design principle is the same as Task 1: **a system that cannot be understood cannot be trusted** — but now applied to a domain where trust has regulatory and safety consequences.

---

## 2. Domain Alignment — BHIV Context

**BHIV** = Biotech / Human Interface (or Human-Machine Interface) systems.

The system is loaded with six synthetic but realistic documents covering the full BHIV domain surface:

| Document | Domain Area | Why It's Here |
|---|---|---|
| `clinical_trial_protocol.md` | Clinical | Defines the Parkinson's/HMI trial, eligibility, biosignal thresholds, AE reporting |
| `lab_calibration_sop.md` | Biotech | Instrument calibration SOP (BioAcq-9000), ISO 13485 aligned |
| `biosignal_processing_guidelines.md` | HMI | LFP/EMG/accelerometry pipeline standards, signal quality index, mandatory output schema |
| `hmi_safety_interlocks.md` | HMI | Hardware/firmware/software interlock hierarchy (IEC 60601-1, 14708-1) |
| `gene_therapy_protocol.md` | Biotech | AAV9-GBA handling, BSL-2 procedures, FDA/NIH regulatory references |
| `governance_framework.md` | Regulatory | AI system classification (A/B/C), confidence policy, audit requirements, 21 CFR Part 11 |

These documents are not arbitrary — they represent the actual knowledge layers that an AI system operating in a BHIV context would need to be aligned to.

---

## 3. What Changed from Task 1

Task 1 built a working RAG system. Task 2 makes it **system-grade**.

| Dimension | Task 1 (Infra RAG) | Task 2 (BHIV Engine) |
|---|---|---|
| Domain | Generic infrastructure | Biotech / HMI (BHIV-aligned) |
| Output type | Conversational text | Structured, schema-validated JSON |
| Confidence scoring | None | Computed from retrieval scores, shown to user |
| Governance layer | None | Full: flags, thresholds, human review triggers |
| Audit trail | Basic timings | Complete: timestamps, tokens, scores, flags, sources |
| Safety awareness | None | Human review required on safety-critical queries |
| Signal classification | None | Automatic: LFP, EMG, ACCEL, CLINICAL_PROTOCOL, etc. |
| Domain classification | None | Automatic: biotech, hmi, clinical, regulatory |

---

## 4. Structured Output Schema

Every `/query` response conforms to this schema. No exceptions.

```json
{
  "query": "string",
  "answer": "string",
  "confidence": 0.0–1.0,
  "domain": "biotech | hmi | clinical | regulatory",
  "signal_type": "LFP_SIGNAL | EMG_SIGNAL | CLINICAL_PROTOCOL | ...",
  "system_class": "A | B | C",
  "flags": ["REVIEW_RECOMMENDED", "SENSITIVE_TOPIC_DETECTED", ...],
  "requires_human_review": true | false,
  "threshold_passed": true | false,
  "retrieved_chunks": [
    {
      "rank": 1,
      "text": "...",
      "source": "hmi_safety_interlocks.md",
      "chunk_index": 3,
      "similarity_score": 0.82
    }
  ],
  "sources": ["hmi_safety_interlocks.md", "governance_framework.md"],
  "audit_trail": {
    "timestamp_utc": "2024-01-15T10:32:00.123Z",
    "model": "mistralai/mistral-7b-instruct",
    "retrieval_time_ms": 42.1,
    "llm_time_ms": 1823.4,
    "prompt_tokens": 512,
    "completion_tokens": 184,
    "top_chunk_score": 0.82,
    "chunks_retrieved": 4,
    "confidence_thresholds": { "high": 0.85, "moderate": 0.70, "low": 0.50 }
  }
}
```

This schema is based directly on the output schema defined in `biosignal_processing_guidelines.md` and the governance requirements in `governance_framework.md`. The system is consistent with its own documentation.

---

## 5. Governance Model

The system implements the Class A (Advisory) governance tier from `BHIV-GOV-001`:

| Confidence | Behaviour |
|---|---|
| ≥ 0.85 | Answer delivered, no flag |
| 0.70–0.84 | Answer delivered, `REVIEW_RECOMMENDED` flag |
| 0.50–0.69 | Answer delivered, `HUMAN_REVIEW_REQUIRED` flag |
| < 0.50 | Answer suppressed, `NO_ANSWER_LOW_CONFIDENCE` returned |

Additionally, any query touching: adverse events, dosing limits, interlocks, FDA/IRB, or emergency procedures automatically raises `SENSITIVE_TOPIC_DETECTED` + `HUMAN_REVIEW_REQUIRED` — regardless of confidence.

This is not a UX choice. It is a domain safety requirement.

---

## 6. Assumptions Made (No REVIEW_PACKET Provided)

The original task referenced a `REVIEW_PACKET.md` which was not provided. The following assumptions were made and documented here:

| Assumption | Reasoning |
|---|---|
| BHIV = Biotech + HMI | Derived from task description and feedback mention of "biotech / human-interface systems" |
| System Class A (Advisory) | Safest default without knowing deployment context. Class B/C require FDA validation. |
| Synthetic documents | No real patient data available; synthetic docs designed to cover realistic BHIV domain surface |
| Confidence derived from retrieval scores | No ground-truth labels available for supervised confidence calibration |
| Mistral-7b-instruct as default | Free, available on OpenRouter, easily swappable via config |

If a real REVIEW_PACKET is provided, the domain documents and governance thresholds should be updated to reflect the actual context.

---

## 7. What's Still Missing (Honest Assessment)

This is a Class A advisory system. To be production-ready in a real BHIV context:

- **Class B/C validation:** Would require IEC 62304 software lifecycle documentation, formal V&V testing against reference datasets, and FDA pre-submission.
- **Real patient data governance:** PHI/PII detection, de-identification pipeline, 21 CFR Part 11 compliant storage.
- **Model confidence calibration:** Confidence currently derived from retrieval scores as a proxy. True calibration requires held-out labeled dataset.
- **Authentication:** No user identity tracking in current version. Required for audit trail completeness.
- **Document version control:** System should detect and flag when source documents are outdated.

These gaps are documented not to excuse them, but because an honest system surfaces its own limitations.

---

## 8. Running the System

```bash
# 1. Install
pip install -r requirements.txt

# 2. Configure
cp .env.example .env    # Add OPENROUTER_API_KEY

# 3. Ingest documents
python backend/ingest.py

# 4. Start backend (Terminal 1)
uvicorn backend.api:app --reload --port 8000

# 5. Start frontend (Terminal 2)
streamlit run frontend/app.py
```

Open: http://localhost:8501

To switch models: edit `LLM_MODEL` in `.env`. No code changes needed.

---

## 9. Repository Structure

```
bhiv-engine/
├── REVIEW_PACKET.md              ← This document
├── README.md                     ← Setup and usage
├── config.py                     ← All parameters (model, thresholds, paths)
├── backend/
│   ├── ingest.py                 ← Document loading + chunking → ChromaDB
│   ├── retriever.py              ← Vector similarity search
│   ├── llm.py                    ← OpenRouter LLM call
│   ├── governance.py             ← Confidence, flags, schema enforcement
│   └── api.py                    ← FastAPI endpoints + Pydantic schema
├── frontend/
│   └── app.py                    ← Streamlit UI with governance panel
├── data/documents/
│   ├── clinical_trial_protocol.md
│   ├── lab_calibration_sop.md
│   ├── biosignal_processing_guidelines.md
│   ├── hmi_safety_interlocks.md
│   ├── gene_therapy_protocol.md
│   └── governance_framework.md
├── requirements.txt
├── .env.example
├── Makefile
└── .gitignore
```

---

*This document was authored as part of Task 2 submission. It serves as both the mandatory REVIEW_PACKET and a transparent account of design decisions, assumptions, and known gaps.*
