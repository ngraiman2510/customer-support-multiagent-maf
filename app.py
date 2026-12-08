from __future__ import annotations

import asyncio
import logging
import os
import re
import uuid
from pathlib import Path

import streamlit as st
from customer_chat_agent import DEPARTMENTS, SupportService, SupportStore
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)
st.set_page_config(page_title="Customer Support Desk", page_icon="💬", layout="wide")

styles_path = Path(__file__).parent / "style" / "styles.css"
st.markdown(
    f"<style>{styles_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True
)


@st.cache_resource
def get_store() -> SupportStore:
    return SupportStore()


async def handle_support_request(message: str):
    """Create and dispose the async client on the same event loop as its request."""
    service = SupportService()
    try:
        return await service.handle(message)
    finally:
        await service.close()


def safe_error_details(error: Exception) -> tuple[str, str]:
    """Return log-safe error details without API keys or common customer identifiers."""
    summary = str(error)
    api_key = os.getenv("OPENAI_API_KEY", "")
    if api_key:
        summary = summary.replace(api_key, "[API key redacted]")
    summary = re.sub(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", "[email redacted]", summary)
    summary = re.sub(r"\b\d{3}-\d{2}-\d{4}\b", "[government ID redacted]", summary)
    summary = re.sub(
        r"(?<!\w)(?:\+?\d[\d .()\-]{7,}\d)(?!\w)", "[number redacted]", summary
    )
    return type(error).__name__, summary[:600]


def new_conversation() -> None:
    st.session_state.conversation_id = str(uuid.uuid4())
    st.session_state.messages = []


if "conversation_id" not in st.session_state:
    new_conversation()

suggested_prompt = st.session_state.pop("suggested_prompt", None)
store = get_store()
with st.sidebar:
    st.markdown(
        '<div style="display:flex;align-items:center;gap:11px;margin:4px 0 18px"><div class="brand-mark">✳</div><div><div style="font-weight:800;color:#172b4d;font-size:1rem">Support Desk</div><div style="font-size:.75rem;color:#7b899d">Customer care</div></div></div>',
        unsafe_allow_html=True,
    )
    if st.button("New conversation", use_container_width=True):
        new_conversation()
        st.rerun()
    st.divider()
    st.markdown(
        "<div class='section-label'>YOUR SUPPORT TEAMS</div>", unsafe_allow_html=True
    )
    icons = {
        "IT": "⌘",
        "Human Resources": "♧",
        "Finance & Billing": "＄",
        "Operations": "↗",
        "General Support": "✳",
    }
    for title in DEPARTMENTS.values():
        st.markdown(
            f"<div style='display:flex;gap:10px;align-items:center;padding:9px 3px;color:#43536b'><span style='width:27px;height:27px;border-radius:9px;background:#f0f4fb;display:grid;place-items:center;color:#4265b5'>{icons[title]}</span><span style='font-size:.88rem'>{title}</span></div>",
            unsafe_allow_html=True,
        )
    st.markdown(
        "<div class='sidebar-note' style='margin-top:18px'>🔒 &nbsp;Sensitive contact details are filtered before your message reaches the assistant.</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div style='margin-top:18px;color:#9aa6b6;font-size:.72rem'>SUPPORT DESK · ALWAYS HERE TO HELP</div>",
        unsafe_allow_html=True,
    )

welcome_placeholder = st.empty()
show_welcome = not st.session_state.messages and not suggested_prompt
if show_welcome:
    with welcome_placeholder.container():
        st.markdown(
            """
        <div class="hero">
          <div class="eyebrow">CUSTOMER CARE · ONLINE</div>
          <h1 class="hero-title">How can we help<br>you today?</h1>
          <p class="hero-copy">Get thoughtful support from the right team. Tell us what’s going on, and we’ll take it from there.</p>
          <div class="trust-row"><span class="trust-pill">✦ &nbsp;The right expert, every time</span><span class="trust-pill">◷ &nbsp;Here whenever you need us</span><span class="trust-pill">♧ &nbsp;Your privacy matters</span></div>
        </div>
        """,
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="section-label">A few things we can help with</div>',
            unsafe_allow_html=True,
        )
        suggestions = [
            ("⌘", "I need help with my account", "I need help accessing my account."),
            (
                "＄",
                "I have a billing question",
                "I have a question about a charge on my account.",
            ),
            (
                "↗",
                "I need help with an order",
                "I need help with an order or delivery.",
            ),
            ("♧", "I have an HR question", "I have a question for Human Resources."),
        ]
        suggestion_cols = st.columns(2)
        for index, (icon, label, message) in enumerate(suggestions):
            if suggestion_cols[index % 2].button(
                f"{icon}   {label}",
                key=f"suggestion_{index}",
                use_container_width=True,
            ):
                st.session_state.suggested_prompt = message
                st.rerun()
else:
    # Explicitly remove the prior welcome elements before running a slow agent call.
    welcome_placeholder.empty()
if not os.getenv("OPENAI_API_KEY"):
    st.info(
        "Add `OPENAI_API_KEY` to `.env` to enable agent responses. Copy `.env.example` to get started."
    )

for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
        if item.get("department"):
            st.caption(
                f"Routed to {item['department']} · {item.get('status', 'completed')}"
            )

chat_prompt = st.chat_input("Write a message…")
prompt = suggested_prompt or chat_prompt
if prompt:
    clean_input = SupportService.sanitize_input(prompt)
    st.session_state.messages.append({"role": "user", "content": clean_input})
    store.save_message(st.session_state.conversation_id, "user", clean_input)
    st.session_state.pending_prompt = clean_input
    st.rerun()

pending_prompt = st.session_state.pop("pending_prompt", None)
if pending_prompt:
    with st.chat_message("assistant"):
        if not os.getenv("OPENAI_API_KEY"):
            answer = "The support assistant is not configured yet. Add an OpenAI API key, then try again."
            metadata = {
                "department": "Unassigned",
                "status": "configuration required",
                "escalated": True,
            }
        elif SupportService.is_unsafe_input(pending_prompt):
            answer = "I can’t help with that request. I can connect you with a human support representative instead."
            metadata = {
                "department": "Human support",
                "status": "escalated by safety check",
                "escalated": True,
            }
        else:
            try:
                with st.spinner("Finding the right team…"):
                    result = asyncio.run(handle_support_request(pending_prompt))
                answer = result.answer
                metadata = {
                    "department": DEPARTMENTS[result.department],
                    "status": "needs human review" if result.escalated else "completed",
                    "escalated": result.escalated,
                    "evaluation": result.evaluation,
                }
            except Exception as exc:
                request_id = uuid.uuid4().hex[:10]
                error_type, error_summary = safe_error_details(exc)
                safe_exception = RuntimeError(error_summary)
                logger.error(
                    "Support request %s failed (%s): %s",
                    request_id,
                    error_type,
                    error_summary,
                    exc_info=(type(exc), safe_exception, exc.__traceback__),
                )
                answer = "I couldn’t complete that request right now. Your message is saved in this local conversation; please try again or contact your support team directly."
                metadata = {
                    "department": "Human support",
                    "status": f"service error · reference {request_id}",
                    "escalated": True,
                }
        st.markdown(answer)
        st.caption(f"Routed to {metadata['department']} · {metadata['status']}")
        if metadata.get("escalated"):
            st.warning(
                "A human representative should review this request before acting."
            )
    st.session_state.messages.append(
        {"role": "assistant", "content": answer, **metadata}
    )
    store.save_message(
        st.session_state.conversation_id,
        "assistant",
        answer,
        department=metadata["department"],
        status=metadata["status"],
        evaluation=metadata.get("evaluation"),
    )
    st.rerun()
