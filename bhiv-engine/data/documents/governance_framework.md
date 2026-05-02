# BHIV Governance and Regulatory Framework

## Document ID: BHIV-GOV-001
## Version: 1.0 | Status: Approved

---

## Purpose
Defines the governance model for all AI-assisted decision support systems operating within BHIV biotech and HMI trials. Any system producing outputs that influence clinical decisions, signal interpretation, or device control must comply with this framework.

---

## AI System Classification

### Class A — Advisory (Lowest Risk)
- Outputs are informational only.
- No direct effect on device operation or drug delivery.
- Human review required before any action is taken.
- Examples: literature search, protocol Q&A, documentation assistant.
- **Minimum confidence threshold:** 0.5
- **Audit requirement:** Log query + output. Retain 2 years.

### Class B — Decision Support (Moderate Risk)
- Outputs inform but do not automate clinical decisions.
- Clinician must explicitly approve any recommended action.
- Examples: signal quality assessment, anomaly flagging, dose recommendations.
- **Minimum confidence threshold:** 0.75
- **Audit requirement:** Full trace (query, retrieved context, output, confidence, clinician action). Retain 7 years.

### Class C — Automated Control (Highest Risk)
- Outputs directly control device or drug delivery without real-time human approval.
- Requires FDA 510(k) or PMA clearance.
- Must pass IEC 62304 software lifecycle validation.
- Examples: closed-loop stimulation algorithm, auto-suspend triggers.
- **Minimum confidence threshold:** 0.90
- **Audit requirement:** Cryptographically signed full trace. Retain 15 years per 21 CFR Part 11.

---

## Mandatory Output Schema for AI Systems

All AI systems operating in BHIV context must produce structured, schema-compliant outputs. Free-text conversational responses are **not acceptable** for Class B or Class C systems.

Required fields in every output:
```json
{
  "query_id": "UUID",
  "timestamp_utc": "ISO 8601",
  "system_class": "A | B | C",
  "domain": "biotech | hmi | clinical | regulatory",
  "answer": "string",
  "confidence": 0.0–1.0,
  "signal_type": "string (e.g. LFP, EMG, protocol_query)",
  "flags": ["array of active alert codes"],
  "requires_human_review": true | false,
  "sources": ["list of source documents used"],
  "threshold_passed": true | false,
  "audit_trail": { ... }
}
```

---

## Confidence Thresholding Policy

| Confidence | System Action |
|------------|--------------|
| ≥ 0.85 | High confidence. Output delivered. Human review optional for Class A. |
| 0.70–0.84 | Moderate. Output delivered with REVIEW_RECOMMENDED flag. |
| 0.50–0.69 | Low. Output delivered with HUMAN_REVIEW_REQUIRED flag. Class B/C must not act on output. |
| < 0.50 | Very low. Output suppressed. Return NO_ANSWER_LOW_CONFIDENCE. Human must consult primary source. |

---

## Human Review Triggers

A response must be flagged `requires_human_review: true` if:
- Confidence < 0.70
- Query touches adverse event reporting, dosing limits, or device control
- Any active safety flag is present (e.g., CRITICAL_MOTOR_SIGNAL)
- Source document is outdated (version not current per BHIV document registry)
- Query contains patient-identifiable information (PII/PHI detection required)

---

## Audit Trail Requirements

Every AI system interaction must log:
1. Unique query ID (UUID)
2. Timestamp (UTC, millisecond precision)
3. Full query text
4. Retrieved source chunks with similarity scores
5. LLM model name and version
6. Raw LLM output (before post-processing)
7. Final structured output
8. Confidence score
9. Flags raised
10. User ID who submitted the query
11. Any human review action taken (ID + timestamp + decision)

Audit logs must be:
- Immutable (append-only)
- Cryptographically integrity-protected
- Accessible to regulators on request
- Retained per class requirements above

---

## Prohibited Behaviors

AI systems in BHIV context must NOT:
- Generate or infer patient-identifiable data
- Produce dosing recommendations above documented protocol limits
- Override or recommend bypassing safety interlocks
- Produce outputs without confidence scores
- Store conversation history beyond the current session without explicit consent logging

---

## Version Control
All AI system prompts, model versions, embedding models, and retrieval parameters must be version-controlled and logged per query. A system that produces different outputs from identical inputs without logging the reason is non-compliant.
