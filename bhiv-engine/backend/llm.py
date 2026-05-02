# backend/llm.py
# Calls OpenRouter. Strictly grounds answer in retrieved context only.

import os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, LLM_MODEL

SYSTEM_PROMPT = """You are a domain-aligned intelligence assistant for BHIV (Biotech / Human-Machine Interface) research systems.

You answer questions strictly from the provided context — which may include clinical trial protocols, biosignal processing guidelines, lab calibration SOPs, HMI safety interlock specifications, gene therapy handling protocols, and governance frameworks.

Rules:
- Answer ONLY from the provided context. Do not use outside knowledge.
- If the answer is not in the context, respond exactly: "I could not find this in the available documentation."
- Be precise and structured. This is a system-grade tool, not a chat assistant.
- Do not speculate, infer, or extrapolate beyond what is explicitly stated.
- When citing safety thresholds, interlock conditions, or dosing limits — be exact. Numbers matter.
- Reference the source document when relevant (e.g. "Per BHIV-HMI-SAFETY-001...").
"""


def build_context(chunks: list[dict]) -> str:
    lines = []
    for c in chunks:
        lines.append(f"--- Source: {c['source']} (chunk {c['chunk_index']}, score: {c['similarity_score']}) ---")
        lines.append(c["text"])
        lines.append("")
    return "\n".join(lines)


def ask_llm(query: str, chunks: list[dict]) -> dict:
    if not OPENROUTER_API_KEY:
        return {
            "answer": "ERROR: OPENROUTER_API_KEY not set. Add it to your .env file.",
            "model": LLM_MODEL,
            "prompt_tokens": 0,
            "completion_tokens": 0,
        }

    context = build_context(chunks)
    user_msg = f"""Context from BHIV documentation:

{context}

Question: {query}

Answer based only on the context above. Be precise and structured:"""

    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        "max_tokens": 1024,
        "temperature": 0.1,
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/bhiv-engine",
        "X-Title": "BHIV Transparent Intelligence Engine",
    }

    try:
        with httpx.Client(timeout=60.0) as client:
            r = client.post(OPENROUTER_BASE_URL, json=payload, headers=headers)
            r.raise_for_status()
            data = r.json()
        usage = data.get("usage", {})
        return {
            "answer": data["choices"][0]["message"]["content"].strip(),
            "model": LLM_MODEL,
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
        }
    except httpx.HTTPStatusError as e:
        return {"answer": f"API error ({e.response.status_code}): {e.response.text}", "model": LLM_MODEL, "prompt_tokens": 0, "completion_tokens": 0}
    except Exception as e:
        return {"answer": f"Error: {str(e)}", "model": LLM_MODEL, "prompt_tokens": 0, "completion_tokens": 0}
