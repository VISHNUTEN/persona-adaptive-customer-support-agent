"""Generate human handoff summary for escalated conversations."""

import json

from langchain_google_genai import ChatGoogleGenerativeAI

from src.utils.config import GEMINI_MODEL, GOOGLE_API_KEY


SUMMARY_PROMPT = """Generate a structured handoff summary for a human support agent.

Return ONLY valid JSON with these fields:
- persona: detected customer persona
- issue: brief issue summary
- conversation_history: array of {{"role": "user|assistant", "content": "..."}}
- documents_used: array of document source filenames referenced
- attempted_steps: array of troubleshooting steps already suggested
- recommendation: recommended next step for the human agent

Persona: {persona}
Escalation Reason: {reason}
Documents Used: {documents}
Conversation:
{conversation}

Latest User Query: {query}
Latest Agent Response: {response}

Return JSON only:"""


def generate_handoff_summary(
    persona: str,
    query: str,
    response: str,
    conversation_history: list[dict],
    retrieved_chunks: list[dict],
    escalation_reason: str,
) -> dict:
    """Generate structured handoff summary for human agents."""
    documents_used = list(
        {item["metadata"].get("source", "unknown") for item in retrieved_chunks}
    )

    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=GOOGLE_API_KEY,
        temperature=0,
    )

    conversation_text = "\n".join(
        f"{msg['role'].capitalize()}: {msg['content']}"
        for msg in conversation_history
    )

    prompt = SUMMARY_PROMPT.format(
        persona=persona,
        reason=escalation_reason,
        documents=", ".join(documents_used) if documents_used else "None",
        conversation=conversation_text or "No prior conversation",
        query=query,
        response=response,
    )

    try:
        result = llm.invoke(prompt)
        content = result.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        summary = json.loads(content.strip())
    except Exception as e:
        # Fallback if Gemini is unavailable
        summary = {
            "persona": persona,
            "issue": query,
            "conversation_history": conversation_history,
            "documents_used": documents_used,
            "attempted_steps": ["Local fallback - no steps generated"],
            "recommendation": "Review case and contact customer directly (Local Fallback Mode)"
        }

    return {
        "persona": summary.get("persona", persona),
        "issue": summary.get("issue", query),
        "conversation_history": summary.get(
            "conversation_history", conversation_history
        ),
        "documents_used": summary.get("documents_used", documents_used),
        "attempted_steps": summary.get("attempted_steps", []),
        "recommendation": summary.get(
            "recommendation", "Review case and contact customer directly"
        ),
    }
