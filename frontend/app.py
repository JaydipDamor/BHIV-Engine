# frontend/app.py
# BHIV Transparent Intelligence Engine — Streamlit UI
# Shows: answer, confidence, domain, flags, human review status, retrieved chunks, audit trail.

import streamlit as st
import requests
import sys, os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import BACKEND_URL

st.set_page_config(
    page_title="BHIV Intelligence Engine",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
  .block-container { max-width: 1200px; padding-top: 1.5rem; }

.answer-box {
  background: #f9fafb;
  color: #111827;
  border: 1px solid #d1d5db;
  border-left: 4px solid #2563eb;
  border-radius: 4px;
  padding: 16px 20px;
  font-size: 0.94rem;
  line-height: 1.7;
  white-space: pre-wrap;
}
  .answer-box.review-required {
    border-left-color: #dc2626;
    background: #fff5f5;
  }

  .flag-badge {
    display: inline-block;
    font-size: 0.72rem;
    font-family: monospace;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 3px;
    margin-right: 5px;
    margin-bottom: 4px;
  }
  .flag-ok        { background:#d1fae5; color:#065f46; }
  .flag-warn      { background:#fef3c7; color:#92400e; }
  .flag-error     { background:#fee2e2; color:#991b1b; }
  .flag-info      { background:#dbeafe; color:#1e40af; }

  .chunk-box {
    background: #f8f9fa;
    border-left: 3px solid #9ca3af;
    padding: 10px 14px;
    margin-bottom: 10px;
    font-size: 0.82rem;
    font-family: monospace;
    white-space: pre-wrap;
    color: #374151;
  }
  .chunk-high { border-left-color: #059669; }
  .chunk-mid  { border-left-color: #d97706; }
  .chunk-low  { border-left-color: #dc2626; }

  .meta-tag {
    display: inline-block;
    background: #e5e7eb;
    border-radius: 3px;
    padding: 1px 7px;
    font-size: 0.72rem;
    font-family: monospace;
    margin-right: 4px;
    color: #374151;
  }
  .audit-row {
    font-size: 0.76rem;
    font-family: monospace;
    color: #6b7280;
    line-height: 1.9;
  }
  .section-label {
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #6b7280;
    margin-bottom: 6px;
  }
</style>
""", unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### BHIV Intelligence Engine")
    st.caption("Transparent RAG over Biotech / HMI documentation.")
    st.divider()

    top_k = st.slider("Chunks to retrieve (top-k)", 1, 8, 4)

    st.divider()
    st.markdown("**System status**")
    try:
        r = requests.get(f"{BACKEND_URL}/", timeout=5)
        d = r.json()
        st.success("API: running")
        st.caption(f"Model: `{d.get('model')}`")
        st.caption(f"Class: `{d.get('system_class')}` (Advisory)")
        st.caption(f"Embeddings: `{d.get('embedding_model')}`")
        if not d.get("retriever_ready"):
            st.error("Run `python backend/ingest.py` first.")
    except Exception:
        st.error("API unreachable")
        st.caption(f"`{BACKEND_URL}`")

    try:
        r2 = requests.get(f"{BACKEND_URL}/stats", timeout=5)
        s = r2.json()
        st.divider()
        st.markdown("**Vector store**")
        st.caption(f"Chunks indexed: `{s['total_chunks']}`")
        st.caption(f"Collection: `{s['collection']}`")
    except Exception:
        pass

    st.divider()
    st.markdown("**Confidence thresholds**")
    st.caption("≥ 0.85 → High (no flag)")
    st.caption("0.70–0.84 → REVIEW_RECOMMENDED")
    st.caption("0.50–0.69 → HUMAN_REVIEW_REQUIRED")
    st.caption("< 0.50 → Answer suppressed")

    st.divider()
    st.markdown("**Sample questions**")
    samples = [
        "What are the LFP thresholds for auto-suspend?",
        "How do I calibrate the BioAcq-9000?",
        "What is the escalation process for a Grade 4 adverse event?",
        "What are the eligibility criteria for the Parkinson's trial?",
        "What happens when IL-1.1 interlock fires?",
        "How should AAV9-GBA be stored and handled?",
        "What is the maximum daily apomorphine dose?",
        "When is human review required by the governance framework?",
    ]
    for q in samples:
        if st.button(q, key=q, use_container_width=True):
            st.session_state["prefill"] = q


# ── Main ──────────────────────────────────────────────────────────────────────
st.markdown("## BHIV Transparent Intelligence Engine")
st.caption("Domain-aligned knowledge retrieval for Biotech / Human-Machine Interface systems.")
st.divider()

prefill = st.session_state.pop("prefill", "")
question = st.text_input(
    "Question",
    value=prefill,
    placeholder="e.g. What are the LFP thresholds for triggering auto-suspend?",
    label_visibility="collapsed",
)
ask_btn = st.button("Query", type="primary")


def flag_html(flag: str) -> str:
    cls = "flag-ok"
    if "CRITICAL" in flag or "SUSPEND" in flag or "NO_ANSWER" in flag:
        cls = "flag-error"
    elif "REVIEW" in flag or "SENSITIVE" in flag or "UNCERTAIN" in flag:
        cls = "flag-warn"
    elif "RECOMMENDED" in flag:
        cls = "flag-warn"
    return f'<span class="flag-badge {cls}">{flag}</span>'


if ask_btn and question.strip():
    with st.spinner("Retrieving · Governing · Generating..."):
        try:
            resp = requests.post(
                f"{BACKEND_URL}/query",
                json={"question": question, "top_k": top_k},
                timeout=60,
            )
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.ConnectionError:
            st.error("Cannot reach backend. Is the API server running?")
            st.stop()
        except Exception as e:
            st.error(f"Error: {e}")
            st.stop()

    # ── Governance Panel ──────────────────────────────────────────────────────
    st.markdown("### Governance Status")

    gcol1, gcol2, gcol3, gcol4 = st.columns(4)

    conf = data["confidence"]
    if conf >= 0.85:
        conf_color = "normal"
        conf_label = "High"
    elif conf >= 0.70:
        conf_color = "normal"
        conf_label = "Moderate"
    elif conf >= 0.50:
        conf_color = "off"
        conf_label = "Low"
    else:
        conf_color = "inverse"
        conf_label = "Very Low"

    gcol1.metric("Confidence", f"{conf:.2f}", conf_label)
    gcol2.metric("Domain", data["domain"].upper())
    gcol3.metric("Signal Type", data["signal_type"].replace("_", " "))
    gcol4.metric(
        "Human Review",
        "REQUIRED" if data["requires_human_review"] else "Not required",
        delta=None,
    )

    # Flags
    flags = data.get("flags", [])
    if flags:
        st.markdown(
            "**Flags:** " + "".join(flag_html(f) for f in flags),
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<span class="flag-badge flag-ok">CLEAN — NO FLAGS</span>',
            unsafe_allow_html=True,
        )

    st.divider()

    # ── Answer ────────────────────────────────────────────────────────────────
    st.markdown("### Answer")
    if data["requires_human_review"]:
        st.warning("⚠ Human review required before acting on this answer.")

    with st.container(border=True):
        st.markdown(data["answer"])
    # st.markdown(f'<div class="{box_class}">{data["answer"]}</div>', unsafe_allow_html=True)

    st.divider()

    # ── Retrieved Chunks ──────────────────────────────────────────────────────
    st.markdown(f"### Retrieved Chunks ({len(data['retrieved_chunks'])})")
    st.caption("Exact document sections used to generate the answer above.")

    for chunk in data["retrieved_chunks"]:
        score = chunk["similarity_score"]
        cls = "chunk-high" if score >= 0.6 else ("chunk-mid" if score >= 0.4 else "chunk-low")
        c1, c2 = st.columns([7, 1])
        with c1:
            st.markdown(
                f'<span class="meta-tag">#{chunk["rank"]}</span>'
                f'<span class="meta-tag">{chunk["source"]}</span>'
                f'<span class="meta-tag">chunk {chunk["chunk_index"]}</span>',
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f'<span class="meta-tag">score: {score}</span>',
                unsafe_allow_html=True,
            )

        with st.container(border=True):
            st.markdown(chunk["text"])
       # st.markdown(f'<div class="chunk-box {cls}">{chunk["text"]}</div>', unsafe_allow_html=True)

    st.divider()

    # ── Audit Trail ───────────────────────────────────────────────────────────
    with st.expander("Audit Trail", expanded=False):
        at = data["audit_trail"]
        st.markdown(f"""<div class="audit-row">
timestamp_utc      : {at['timestamp_utc']}<br>
model              : {at['model']}<br>
retrieval_time_ms  : {at['retrieval_time_ms']}<br>
llm_time_ms        : {at['llm_time_ms']}<br>
prompt_tokens      : {at['prompt_tokens']}<br>
completion_tokens  : {at['completion_tokens']}<br>
top_chunk_score    : {at['top_chunk_score']}<br>
chunks_retrieved   : {at['chunks_retrieved']}<br>
threshold_passed   : {data['threshold_passed']}<br>
system_class       : {data['system_class']}<br>
sources            : {', '.join(data['sources'])}
</div>""", unsafe_allow_html=True)

elif ask_btn:
    st.warning("Please enter a question.")
