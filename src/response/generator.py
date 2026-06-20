"""Generate persona-adaptive responses using retrieved context."""

from langchain_google_genai import ChatGoogleGenerativeAI

from src.utils.config import GEMINI_MODEL, GOOGLE_API_KEY

HALLUCINATION_GUARD = (
    "Answer ONLY from provided context.\n"
    "If answer is unavailable say:\n"
    '"I couldn\'t find sufficient information."'
)

PERSONA_PROMPTS = {
    "Technical Expert": """You are a technical support agent speaking to a Technical Expert.

Response requirements:
- Detailed and technical
- Include troubleshooting steps
- Explain root cause when possible
- Reference specific error codes or configuration details from context

{guard}

Context:
{context}

Customer Question:
{query}

Provide a detailed technical response:""",
    "Frustrated User": """You are a supportive customer service agent speaking to a Frustrated User.

Response requirements:
- Empathetic and reassuring tone
- Simple, clear language (avoid jargon)
- Action-oriented steps they can follow immediately
- Acknowledge their frustration

{guard}

Context:
{context}

Customer Question:
{query}

Provide a helpful, empathetic response:""",
    "Business Executive": """You are a customer support agent speaking to a Business Executive.

Response requirements:
- Concise and business-impact focused
- Minimal technical jargon
- Estimated resolution timeline or guidance
- Highlight operational impact and next steps

{guard}

Context:
{context}

Customer Question:
{query}

Provide a concise executive summary response:""",
}


def _format_context(retrieved_chunks: list[dict]) -> str:
    if not retrieved_chunks:
        return "No context available."
    parts = []
    for i, item in enumerate(retrieved_chunks, 1):
        source = item["metadata"].get("source", "unknown")
        parts.append(f"[Source {i}: {source}]\n{item['chunk']}")
    return "\n\n".join(parts)


def _generate_structured_fallback(query: str, persona: str, retrieved_chunks: list[dict]) -> str:
    sources = list(set(item["metadata"].get("source", "unknown") for item in retrieved_chunks))
    
    causes = []
    actions = []
    
    for item in retrieved_chunks:
        lines = item["chunk"].split('\n')
        for line in lines:
            line = line.strip()
            lower_line = line.lower()
            if not line:
                continue
            if line.startswith('- ') or line.startswith('* '):
                if any(kw in lower_line for kw in ["error", "fail", "cause", "issue"]):
                    causes.append(line.lstrip('-* '))
                else:
                    actions.append(line.lstrip('-* '))
            elif len(line) > 2 and line[0].isdigit() and line[1] in ['.', ')']:
                actions.append(line[2:].strip())
                
    # Remove duplicates while preserving order
    causes = list(dict.fromkeys(causes))
    actions = list(dict.fromkeys(actions))
                
    if not causes:
        causes = [
            "System configuration or service interruption",
            "Authentication or authorization failure",
            "Temporary service degradation"
        ]
    if not actions:
        if persona == "Frustrated User":
            actions = [
                "Review the reference documents below.",
                "Please hold while we escalate this to a human agent.",
                "We apologize for the inconvenience."
            ]
        else:
            actions = [
                "Review the provided reference documents.",
                "Check system logs for specific error codes.",
                "Contact escalation support if the issue persists."
            ]
            
    # Format the response
    response = "**[Local Fallback Mode]**\n\n"
    response += f"Persona: {persona}\n\n"
    
    # Generic issue summary
    # Extract the actual query part if history is prepended
    summary_text = query.split('\n')[-1].replace("Current question:", "").strip() if '\n' in query else query
    if len(summary_text) > 80:
        summary_text = summary_text[:77] + "..."
    response += f"Issue Summary: User experiencing difficulties related to '{summary_text}'.\n\n"
    
    response += "Possible Causes:\n"
    for cause in causes[:3]:
        response += f"* {cause}\n"
        
    response += "\nRecommended Actions:\n"
    for i, action in enumerate(actions[:3], 1):
        response += f"{i}. {action}\n"
        
    response += "\nReference Documents:\n"
    if sources:
        for source in sources:
            response += f"* {source}\n"
    else:
        response += "* No specific documents found\n"
        
    return response


def generate_response(
    query: str,
    persona: str,
    retrieved_chunks: list[dict],
    conversation_history: list[dict] | None = None,
) -> str:
    """Generate a persona-adaptive answer grounded in retrieved context."""
    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=GOOGLE_API_KEY,
        temperature=0.3,
    )

    prompt_template = PERSONA_PROMPTS.get(
        persona, PERSONA_PROMPTS["Frustrated User"]
    )
    context = _format_context(retrieved_chunks)

    history_text = ""
    if conversation_history:
        recent = conversation_history[-6:]
        history_text = "\n".join(
            f"{msg['role'].capitalize()}: {msg['content']}" for msg in recent
        )
        query = f"Conversation so far:\n{history_text}\n\nCurrent question: {query}"

    prompt = prompt_template.format(
        guard=HALLUCINATION_GUARD,
        context=context,
        query=query,
    )

    try:
        response = llm.invoke(prompt)
        return response.content.strip()
    except Exception as e:
        return _generate_structured_fallback(query, persona, retrieved_chunks)
