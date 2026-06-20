# Persona-Adaptive Customer Support Agent

An intelligent customer support system that adapts responses based on detected user personas, retrieves answers from a knowledge base using RAG, and escalates to human agents when needed.

## Project Overview

This agent classifies incoming customer messages into one of three personas — **Technical Expert**, **Frustrated User**, or **Business Executive** — and generates tailored responses grounded in a support knowledge base. When the system cannot confidently answer or detects sensitive topics, it escalates to a human agent with a structured handoff summary.

## Architecture Diagram

```mermaid
flowchart TD
    A[User Query] --> B[Persona Detection]
    B --> C[Document Retrieval - FAISS]
    C --> D[Adaptive Response Generation]
    D --> E{Escalation Check}
    E -->|No| F[Display Response]
    E -->|Yes| G[Generate Handoff Summary]
    G --> H[Human Agent Handoff]

    subgraph RAG Pipeline
        I[PDF/TXT Docs] --> J[Loader]
        J --> K[Chunker]
        K --> L[Embeddings]
        L --> M[FAISS Index]
        M --> C
    end
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| UI | Streamlit |
| LLM | Google Gemini (langchain-google-genai) |
| Embeddings | Sentence Transformers (`all-MiniLM-L6-v2`) |
| Vector Store | FAISS |
| Document Processing | LangChain, PyPDF |
| Config | python-dotenv |

## Persona Detection Strategy

Persona classification uses Gemini with a zero-shot prompt that analyzes the customer's message (and conversation history) to assign one of three categories:

- **Technical Expert** — Asks detailed technical questions, references error codes, APIs, or configurations.
- **Frustrated User** — Expresses frustration, uses emotional language, or reports repeated failures.
- **Business Executive** — Focuses on business impact, timelines, and operational concerns.

The detected persona drives the response generation prompt template.

## RAG Pipeline Design

1. **Loader** — Reads PDF and TXT files from `docs/`, attaching `source` and `page` metadata.
2. **Chunker** — Splits documents with `RecursiveCharacterTextSplitter` (chunk_size=1000, overlap=200).
3. **Embeddings** — Encodes chunks using `all-MiniLM-L6-v2` via HuggingFace embeddings.
4. **FAISS Index** — Stores vectors in `data/faiss_index/` for fast similarity search.
5. **Retriever** — Returns top-3 chunks with similarity scores on each query.

## Escalation Logic

The system escalates to a human agent when any rule triggers:

| Rule | Condition |
|------|-----------|
| 1 | No documents retrieved |
| 2 | Max similarity score below 0.6 |
| 3 | Query contains sensitive keywords (billing, payment dispute, legal, compliance, account suspension) |
| 4 | User dissatisfaction keywords (still not working, nothing works, not solved) |
| 5 | Model responds with insufficient information from KB |

On escalation, a JSON handoff summary is generated with persona, issue, conversation history, documents used, attempted steps, and recommended next action.

## Setup Instructions

### 1. Clone and navigate

```bash
cd persona-support-agent
```

### 2. Create virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
# venv\Scripts\activate    # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Generate knowledge base documents

```bash
python scripts/generate_docs.py
```

### 5. Configure environment

Edit `.env` and set your Google API key:

```env
GOOGLE_API_KEY=your_actual_api_key
GEMINI_MODEL=gemini-2.0-flash
```

### 6. Run the application

```bash
streamlit run app.py
```

The FAISS index is built automatically on first launch and cached in `data/faiss_index/`.

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GOOGLE_API_KEY` | Google AI Studio API key for Gemini | Yes |
| `GEMINI_MODEL` | Gemini model name (default: `gemini-2.0-flash`) | No |

## Example Queries

| Query | Expected Behavior |
|-------|-------------------|
| "Can you explain the API authentication failure and provide error details?" | Technical Expert persona, detailed technical response |
| "I've tried everything and nothing works." | Frustrated User persona, empathetic response + escalation |
| "How does this issue impact operations and when will it be resolved?" | Business Executive persona, concise business-focused response |
| "I was charged twice for my subscription." | Escalation due to billing keyword |
| "How do I migrate data from Oracle to SAP?" | Escalation due to low retrieval confidence |

## Project Structure

```text
persona-support-agent/
├── app.py                  # Streamlit UI
├── requirements.txt
├── .env
├── README.md
├── docs/                   # Support knowledge base (10 PDFs)
├── data/faiss_index/       # Persisted vector index
├── scripts/
│   └── generate_docs.py    # PDF document generator
└── src/
    ├── persona/detector.py
    ├── rag/loader.py, chunker.py, embeddings.py, retriever.py
    ├── response/generator.py
    ├── escalation/escalation.py
    ├── handoff/summary.py
    └── utils/config.py
```

## Known Limitations

- Persona detection depends on Gemini API availability and may misclassify ambiguous messages.
- Embedding model runs locally; first index build may take 1–2 minutes.
- Similarity scores are approximated from FAISS L2 distance and may need tuning for your corpus.
- The knowledge base covers a fictional "Example Platform" — not connected to live systems.
- Conversation memory is session-scoped (Streamlit session state) and resets on page refresh.
- Handoff summary JSON parsing may fall back to defaults if Gemini returns malformed JSON.

## License

MIT — for educational and assignment purposes.
