"""Escalation rules for human handoff."""

from src.utils.config import (
    DISSATISFACTION_KEYWORDS,
    ESCALATION_KEYWORDS,
    SIMILARITY_THRESHOLD,
)


def check_escalation(
    query: str,
    retrieved_chunks: list[dict],
    response: str,
    conversation_history: list[dict] | None = None,
) -> dict:
    """
    Evaluate escalation rules and return escalation decision with reason.
    """
    query_lower = query.lower()
    response_lower = response.lower()

    # Rule 3: Sensitive keywords (check first for billing/legal issues)
    for keyword in ESCALATION_KEYWORDS:
        if keyword in query_lower:
            return {
                "escalate": True,
                "reason": f"Sensitive topic detected: '{keyword}'",
            }

    # Rule 1: No documents retrieved
    if not retrieved_chunks:
        return {
            "escalate": True,
            "reason": "No relevant documents retrieved",
        }

    # Rule 2: Low similarity scores
    max_score = max(item["score"] for item in retrieved_chunks)
    if max_score < SIMILARITY_THRESHOLD:
        return {
            "escalate": True,
            "reason": "Low retrieval confidence",
        }

    # Rule 5: Issue cannot be answered from KB
    insufficient_phrases = [
        "couldn't find sufficient information",
        "could not find sufficient information",
        "no information available",
        "not enough information",
    ]
    if any(phrase in response_lower for phrase in insufficient_phrases):
        return {
            "escalate": True,
            "reason": "Issue cannot be answered from knowledge base",
        }

    # Rule 4: User remains dissatisfied
    for keyword in DISSATISFACTION_KEYWORDS:
        if keyword in query_lower:
            return {
                "escalate": True,
                "reason": f"User dissatisfaction detected: '{keyword}'",
            }

    if conversation_history:
        user_messages = [
            msg["content"].lower()
            for msg in conversation_history
            if msg.get("role") == "user"
        ]
        for msg in user_messages:
            for keyword in DISSATISFACTION_KEYWORDS:
                if keyword in msg:
                    return {
                        "escalate": True,
                        "reason": f"User dissatisfaction in conversation: '{keyword}'",
                    }

    return {"escalate": False, "reason": ""}
