"""Persona-Adaptive Customer Support Agent - Streamlit UI."""

import json
import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.escalation.escalation import check_escalation
from src.handoff.summary import generate_handoff_summary
from src.persona.detector import detect_persona
from src.rag.chunker import chunk_documents
from src.rag.embeddings import create_index, load_index, save_index
from src.rag.loader import load_documents
from src.rag.retriever import retrieve
from src.response.generator import generate_response
from src.utils.config import DOCS_DIR, FAISS_INDEX_DIR, GOOGLE_API_KEY


def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "vector_store" not in st.session_state:
        st.session_state.vector_store = None


@st.cache_resource(show_spinner="Building knowledge base index...")
def build_or_load_index():
    if (FAISS_INDEX_DIR / "index.faiss").exists():
        return load_index()

    documents = load_documents(DOCS_DIR)
    if not documents:
        return None

    chunks = chunk_documents(documents)
    vector_store = create_index(chunks)
    save_index(vector_store)
    return vector_store


def render_chat_history():
    for msg in st.session_state.messages:
        role = msg["role"]
        with st.chat_message(role):
            st.markdown(msg["content"])


def process_query(query: str, vector_store):
    history = st.session_state.messages.copy()

    with st.spinner("Detecting persona..."):
        persona_result = detect_persona(query, history)
    persona = persona_result["persona"]

    with st.spinner("Retrieving relevant documents..."):
        retrieved = retrieve(vector_store, query)

    with st.spinner("Generating response..."):
        response = generate_response(query, persona, retrieved, history)

    escalation = check_escalation(query, retrieved, response, history)

    handoff_summary = None
    if escalation["escalate"]:
        with st.spinner("Generating handoff summary..."):
            updated_history = history + [
                {"role": "user", "content": query},
                {"role": "assistant", "content": response},
            ]
            handoff_summary = generate_handoff_summary(
                persona=persona,
                query=query,
                response=response,
                conversation_history=updated_history,
                retrieved_chunks=retrieved,
                escalation_reason=escalation["reason"],
            )

    return {
        "persona": persona,
        "retrieved": retrieved,
        "response": response,
        "escalation": escalation,
        "handoff_summary": handoff_summary,
    }


def main():
    st.set_page_config(
        page_title="Persona-Adaptive Support Agent",
        page_icon="🎧",
        layout="wide",
    )

    init_session_state()

    st.title("Persona-Adaptive Customer Support Agent")
    st.caption("Powered by RAG, Gemini, and intelligent escalation")

    from src.utils.config import GEMINI_MODEL
    if GEMINI_MODEL == "fallback":
        st.warning("Running in Local Fallback Mode (Gemini Unavailable)", icon="⚠️")

    if not GOOGLE_API_KEY:
        st.error(
            "GOOGLE_API_KEY is not set. Add it to your `.env` file and restart the app."
        )
        st.stop()

    with st.sidebar:
        st.header("Knowledge Base")
        if st.button("Rebuild Index", use_container_width=True):
            import shutil

            if FAISS_INDEX_DIR.exists():
                shutil.rmtree(FAISS_INDEX_DIR)
            st.cache_resource.clear()
            st.rerun()

        doc_count = len(list(DOCS_DIR.glob("*"))) if DOCS_DIR.exists() else 0
        st.metric("Documents", doc_count)
        index_exists = (FAISS_INDEX_DIR / "index.faiss").exists()
        st.metric("Index Status", "Ready" if index_exists else "Not Built")

        st.divider()
        st.header("Example Queries")
        examples = [
            "Can you explain the API authentication failure and provide error details?",
            "I've tried everything and nothing works.",
            "How does this issue impact operations and when will it be resolved?",
            "I was charged twice for my subscription.",
            "How do I migrate data from Oracle to SAP?",
        ]
        for ex in examples:
            if st.button(ex[:50] + "...", key=ex, use_container_width=True):
                st.session_state.pending_query = ex

    vector_store = build_or_load_index()
    if vector_store is None:
        st.warning("No documents found in docs/. Run scripts/generate_docs.py first.")
        st.stop()

    st.session_state.vector_store = vector_store

    render_chat_history()

    pending = st.session_state.pop("pending_query", None)
    query = pending or st.chat_input("Describe your support issue...")

    if query:
        st.session_state.messages.append({"role": "user", "content": query})

        with st.chat_message("user"):
            st.markdown(query)

        result = process_query(query, vector_store)

        st.session_state.messages.append(
            {"role": "assistant", "content": result["response"]}
        )

        with st.chat_message("assistant"):
            st.markdown(result["response"])

        st.divider()
        st.subheader("Analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Detected Persona:**")
            st.info(result["persona"])

            st.markdown("**Escalation Status:**")
            if result["escalation"]["escalate"]:
                st.error(f"Escalated: Yes — {result['escalation']['reason']}")
            else:
                st.success("Escalated: No")

        with col2:
            st.markdown("**Retrieved Sources:**")
            if result["retrieved"]:
                sources = {
                    item["metadata"].get("source", "unknown")
                    for item in result["retrieved"]
                }
                for src in sources:
                    st.text(f"• {src}")

                with st.expander("Retrieval Details"):
                    for i, item in enumerate(result["retrieved"], 1):
                        st.markdown(
                            f"**Chunk {i}** — "
                            f"`{item['metadata'].get('source', 'unknown')}` "
                            f"(score: {item['score']:.3f})"
                        )
                        st.text(item["chunk"][:300] + "...")
            else:
                st.text("No documents retrieved")

        if result["handoff_summary"]:
            st.subheader("Handoff Summary")
            st.json(result["handoff_summary"])


if __name__ == "__main__":
    main()
