"""Classify customer persona using rule-based classification."""

import re

from src.utils.config import PERSONAS


def detect_persona(message: str, conversation_history: list[dict] | None = None) -> dict:
    """Detect customer persona from message and optional conversation history using rules."""
    context = ""
    if conversation_history:
        recent = conversation_history[-6:]
        context = " ".join(msg['content'] for msg in recent)
    
    full_text = f"{context} {message}".lower()
    
    expert_keywords = ["api", "authentication", "token", "configuration", "logs", "error code", "debugging"]
    frustrated_keywords = ["frustrated", "angry", "nothing works", "urgent", "still broken", "disappointed"]
    business_keywords = ["business", "revenue", "impact", "operations", "customer", "compliance", "management"]
    
    expert_score = sum(1 for kw in expert_keywords if kw in full_text)
    frustrated_score = sum(1 for kw in frustrated_keywords if kw in full_text)
    business_score = sum(1 for kw in business_keywords if kw in full_text)
    
    if expert_score == 0 and frustrated_score == 0 and business_score == 0:
        return {
            "persona": "Frustrated User",
            "confidence": 0.5,
            "reason": "Default fallback"
        }
        
    scores = {
        "Technical Expert": expert_score,
        "Frustrated User": frustrated_score,
        "Business Executive": business_score
    }
    
    best_persona = max(scores, key=scores.get)
    
    return {
        "persona": best_persona,
        "confidence": 0.95,
        "reason": f"Detected {scores[best_persona]} matching keywords"
    }
