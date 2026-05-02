# backend/governance.py
# Applies BHIV governance rules to every LLM response.
# Computes confidence, raises flags, enforces thresholds, builds audit trail.

import re
from datetime import datetime, timezone
from config import (
    CONFIDENCE_HIGH, CONFIDENCE_MODERATE, CONFIDENCE_LOW, SYSTEM_CLASS
)

# ── Keywords that trigger mandatory human review ──────────────────────────────
HUMAN_REVIEW_KEYWORDS = [
    "adverse event", "sae", "dose", "dosing", "overdose", "interlock",
    "suspend", "emergency", "critical", "death", "grade 4", "grade 5",
    "bypass", "override", "anaphylaxis", "escalate", "fda", "irb",
]

# ── Signal type classifier ────────────────────────────────────────────────────
SIGNAL_TYPE_MAP = {
    "lfp": "LFP_SIGNAL",
    "local field potential": "LFP_SIGNAL",
    "beta power": "LFP_SIGNAL",
    "emg": "EMG_SIGNAL",
    "electromyography": "EMG_SIGNAL",
    "tremor": "EMG_SIGNAL",
    "accelerom": "ACCEL_SIGNAL",
    "calibration": "CALIBRATION_PROCEDURE",
    "sop": "CALIBRATION_PROCEDURE",
    "protocol": "CLINICAL_PROTOCOL",
    "trial": "CLINICAL_PROTOCOL",
    "eligib": "CLINICAL_PROTOCOL",
    "gene therapy": "GENE_THERAPY",
    "aav": "GENE_THERAPY",
    "interlock": "SAFETY_INTERLOCK",
    "safety": "SAFETY_INTERLOCK",
    "governance": "GOVERNANCE",
    "confidence": "GOVERNANCE",
    "audit": "GOVERNANCE",
    "adverse": "ADVERSE_EVENT",
    "sae": "ADVERSE_EVENT",
}

# ── Domain classifier ─────────────────────────────────────────────────────────
DOMAIN_MAP = {
    "LFP_SIGNAL": "hmi",
    "EMG_SIGNAL": "hmi",
    "ACCEL_SIGNAL": "hmi",
    "CALIBRATION_PROCEDURE": "biotech",
    "CLINICAL_PROTOCOL": "clinical",
    "GENE_THERAPY": "biotech",
    "SAFETY_INTERLOCK": "hmi",
    "GOVERNANCE": "regulatory",
    "ADVERSE_EVENT": "clinical",
}


def compute_confidence(chunks: list[dict]) -> float:
    """
    Derive a confidence score (0–1) from retrieval similarity scores.
    Higher top-chunk similarity + consistent scores → higher confidence.
    """
    if not chunks:
        return 0.0

    scores = [c["similarity_score"] for c in chunks]
    top_score = scores[0]
    avg_score = sum(scores) / len(scores)

    # Weighted: 70% top score, 30% average
    raw = 0.7 * top_score + 0.3 * avg_score

    # Penalise if top chunk score is weak (retrieval likely off-topic)
    if top_score < 0.3:
        raw *= 0.6

    return round(min(max(raw, 0.0), 1.0), 4)


def classify_signal_type(query: str, answer: str) -> str:
    combined = (query + " " + answer).lower()
    for keyword, signal_type in SIGNAL_TYPE_MAP.items():
        if keyword in combined:
            return signal_type
    return "GENERAL_QUERY"


def classify_domain(signal_type: str) -> str:
    return DOMAIN_MAP.get(signal_type, "biotech")


def detect_flags(query: str, answer: str, confidence: float) -> list[str]:
    flags = []
    combined = (query + " " + answer).lower()

    if confidence >= CONFIDENCE_HIGH:
        pass  # clean
    elif confidence >= CONFIDENCE_MODERATE:
        flags.append("REVIEW_RECOMMENDED")
    elif confidence >= CONFIDENCE_LOW:
        flags.append("HUMAN_REVIEW_REQUIRED")
    else:
        flags.append("NO_ANSWER_LOW_CONFIDENCE")

    for kw in HUMAN_REVIEW_KEYWORDS:
        if kw in combined:
            flags.append("SENSITIVE_TOPIC_DETECTED")
            if "HUMAN_REVIEW_REQUIRED" not in flags:
                flags.append("HUMAN_REVIEW_REQUIRED")
            break

    # Detect if answer admits uncertainty
    uncertainty_phrases = [
        "i could not find", "not in the", "not available", "unclear",
        "i don't know", "i am not sure", "cannot determine",
    ]
    if any(p in answer.lower() for p in uncertainty_phrases):
        flags.append("ANSWER_UNCERTAIN")

    return list(dict.fromkeys(flags))  # deduplicate, preserve order


def requires_human_review(flags: list[str]) -> bool:
    blocking = {"HUMAN_REVIEW_REQUIRED", "NO_ANSWER_LOW_CONFIDENCE", "SENSITIVE_TOPIC_DETECTED"}
    return bool(blocking & set(flags))


def build_governance_output(
    query: str,
    answer: str,
    chunks: list[dict],
    llm_meta: dict,
    retrieval_ms: float,
    llm_ms: float,
) -> dict:
    """
    Wraps the raw LLM answer in a fully governed, schema-compliant output.
    This is the core of what makes the system 'system-grade' vs conversational.
    """
    confidence = compute_confidence(chunks)
    signal_type = classify_signal_type(query, answer)
    domain = classify_domain(signal_type)
    flags = detect_flags(query, answer, confidence)
    review_required = requires_human_review(flags)

    # Suppress answer if confidence too low
    final_answer = answer
    if confidence < CONFIDENCE_LOW:
        final_answer = (
            "Confidence too low to provide a reliable answer. "
            "Please consult the primary source documentation directly."
        )

    threshold_passed = confidence >= CONFIDENCE_LOW

    return {
        # ── Core output ───────────────────────────────────────────────────────
        "query": query,
        "answer": final_answer,
        "confidence": confidence,
        "domain": domain,
        "signal_type": signal_type,
        "system_class": SYSTEM_CLASS,
        "flags": flags,
        "requires_human_review": review_required,
        "threshold_passed": threshold_passed,

        # ── Retrieval transparency ────────────────────────────────────────────
        "retrieved_chunks": chunks,
        "sources": list(dict.fromkeys(c["source"] for c in chunks)),

        # ── Audit trail ───────────────────────────────────────────────────────
        "audit_trail": {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "model": llm_meta.get("model", "unknown"),
            "retrieval_time_ms": retrieval_ms,
            "llm_time_ms": llm_ms,
            "prompt_tokens": llm_meta.get("prompt_tokens", 0),
            "completion_tokens": llm_meta.get("completion_tokens", 0),
            "top_chunk_score": chunks[0]["similarity_score"] if chunks else 0.0,
            "chunks_retrieved": len(chunks),
            "confidence_thresholds": {
                "high": CONFIDENCE_HIGH,
                "moderate": CONFIDENCE_MODERATE,
                "low": CONFIDENCE_LOW,
            },
        },
    }
