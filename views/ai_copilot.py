"""
views/ai_copilot.py
AI Business Analyst chat interface.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd

from utils.bi_engine import build_full_context
from utils.ai_copilot import (
    build_ai_context,
    ask_ai,
    generate_executive_summary,
)
from config.settings import OPENROUTER_API_KEY


QUICK_QUESTIONS = [
    "What is the total revenue and how does it compare to previous periods?",
    "Which region performs best and why?",
    "Which category contributes the most revenue?",
    "Who are the top customers by revenue?",
    "Which product drives the most sales?",
    "What are the main business risks based on this data?",
    "Generate an executive summary of overall performance.",
    "What revenue opportunities should we prioritise?",
    "What trends are visible in the monthly revenue data?",
    "Give me 5 strategic recommendations to grow revenue.",
]


def render_ai_copilot(df: pd.DataFrame, col_map: dict):
    """Render the AI Copilot chat page."""
    if df is None or df.empty:
        st.warning("⚠️ Please upload a dataset first.")
        return

    st.markdown(
        "<h2 style='color:#E2E8F0;margin-bottom:0.25rem;'>🤖 AI Business Analyst</h2>"
        "<p style='color:#6B7280;margin-top:0;font-size:0.85rem;'>"
        "Ask any business question — the AI answers only from your uploaded data</p>",
        unsafe_allow_html=True,
    )

    if not OPENROUTER_API_KEY:
        st.error(
            "⚠️ **OpenRouter API key not configured.**\n\n"
            "Add your key to `.env` as `OPENROUTER_API_KEY=sk-...` or to Streamlit Cloud secrets.\n\n"
            "Get a free key at [openrouter.ai](https://openrouter.ai)."
        )
        st.markdown("---")
        st.info(
            "You can still explore the Dashboard and Forecast pages "
            "without an API key. The AI Copilot requires a key to generate responses."
        )
        return

    # Build context once per dataset version
    ctx_key = "ai_context"
    if ctx_key not in st.session_state or st.session_state.get("_last_df_hash") != hash(str(df.shape)):
        with st.spinner("Building analytics context…"):
            ctx = build_full_context(df, col_map)
            forecast_metrics = st.session_state.get("forecast_metrics")
            ai_context = build_ai_context(ctx, forecast_metrics)
            st.session_state[ctx_key] = ai_context
            st.session_state["_last_df_hash"] = hash(str(df.shape))

    ai_context: str = st.session_state[ctx_key]

    # ── Executive Summary shortcut ────────────────────────────────────────────
    st.markdown("### 📋 Executive Summary")
    if st.button("✨ Generate Executive Summary", type="secondary"):
        with st.spinner("Generating executive summary…"):
            summary, err = generate_executive_summary(ai_context)
        if err:
            st.error(f"⚠️ {err}")
        else:
            st.session_state["exec_summary"] = summary
            st.session_state.setdefault("chat_history", [])
            st.session_state["chat_history"].append({
                "role": "assistant",
                "content": summary,
                "label": "Executive Summary",
            })

    if "exec_summary" in st.session_state:
        st.markdown(
            f"""
            <div style="
                background:#111827;border:1px solid #1F2937;
                border-left:3px solid #00D4FF;
                border-radius:8px;padding:1.2rem;margin-top:0.5rem;
                white-space:pre-wrap;font-size:0.88rem;color:#E2E8F0;
            ">{st.session_state['exec_summary']}</div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ── Quick questions ───────────────────────────────────────────────────────
    st.markdown("### ⚡ Quick Questions")
    cols = st.columns(2)
    for i, q in enumerate(QUICK_QUESTIONS):
        if cols[i % 2].button(q[:65] + ("…" if len(q) > 65 else ""), key=f"qq_{i}", use_container_width=True):
            _handle_question(q, ai_context)

    st.markdown("---")

    # ── Chat input ────────────────────────────────────────────────────────────
    st.markdown("### 💬 Ask a Question")
    with st.form("chat_form", clear_on_submit=True):
        user_q = st.text_area(
            "Your question",
            placeholder="e.g. Which customer segment should we focus on to maximise profit?",
            height=90,
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("Send →", type="primary")

    if submitted and user_q.strip():
        _handle_question(user_q.strip(), ai_context)

    # ── Chat history ──────────────────────────────────────────────────────────
    history = st.session_state.get("chat_history", [])
    if history:
        st.markdown("---")
        st.markdown("### 📝 Chat History")
        for msg in reversed(history):
            if msg["role"] == "user":
                st.markdown(
                    f"""<div style="
                        background:#1E293B;border-radius:8px;padding:0.8rem 1rem;
                        margin-bottom:0.5rem;border-left:3px solid #7C3AED;
                    "><strong style='color:#A78BFA;'>You:</strong><br/>
                    <span style='color:#E2E8F0;'>{msg['content']}</span></div>""",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f"""<div style="
                        background:#111827;border-radius:8px;padding:0.8rem 1rem;
                        margin-bottom:1rem;border-left:3px solid #00D4FF;
                    "><strong style='color:#00D4FF;'>AI Analyst:</strong><br/>
                    <span style='color:#E2E8F0;white-space:pre-wrap;'>{msg['content']}</span></div>""",
                    unsafe_allow_html=True,
                )

        if st.button("🗑️ Clear History"):
            st.session_state["chat_history"] = []
            st.session_state.pop("exec_summary", None)
            st.rerun()


def _handle_question(question: str, ai_context: str):
    """Send question to AI and store in chat history."""
    st.session_state.setdefault("chat_history", [])

    # Add user message
    st.session_state["chat_history"].append({
        "role": "user",
        "content": question,
    })

    # Build simple message history for multi-turn (roles only, no context repeat)
    msg_history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state["chat_history"][:-1]
        if m["role"] in ("user", "assistant")
    ]

    with st.spinner("Thinking…"):
        answer, error = ask_ai(question, ai_context, msg_history)

    if error:
        st.error(f"⚠️ {error}")
        st.session_state["chat_history"].pop()
        return

    st.session_state["chat_history"].append({
        "role": "assistant",
        "content": answer,
    })
    st.rerun()
