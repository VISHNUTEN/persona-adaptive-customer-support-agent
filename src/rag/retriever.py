"""Retrieve relevant document chunks for a query."""

from langchain_community.vectorstores import FAISS

from src.utils.config import TOP_K


def retrieve(vector_store: FAISS, query: str, top_k: int = TOP_K) -> list[dict]:
    """
    Retrieve top-k chunks with metadata and similarity scores.

    Returns list of dicts with keys: chunk, metadata, score.
    """
    try:
        results = vector_store.similarity_search_with_score(query, k=top_k)
    except Exception as e:
        # Local fallback if Gemini embeddings are unavailable
        results = []
        query_words = set(query.lower().split())
        
        # Access raw documents from FAISS docstore
        doc_scores = []
        for doc_id, doc in vector_store.docstore._dict.items():
            doc_words = set(doc.page_content.lower().split())
            overlap = len(query_words.intersection(doc_words))
            # Basic keyword score
            score = overlap / len(query_words) if query_words else 0
            doc_scores.append((doc, 1.0 - score)) # lower distance is better
            
        # Sort by best match
        doc_scores.sort(key=lambda x: x[1])
        results = doc_scores[:top_k]

    retrieved = []
    for doc, distance in results:
        # L2 distance on normalized embeddings -> cosine similarity
        similarity = max(0.0, 1.0 - (float(distance) ** 2) / 2.0)
        # If fallback was used, the distance is already adjusted, so we can just use a synthetic similarity
        if distance <= 1.0 and isinstance(distance, float):
             # Just map it to a reasonable similarity range for the fallback
             similarity = 1.0 - distance
        
        retrieved.append(
            {
                "chunk": doc.page_content,
                "metadata": doc.metadata,
                "score": similarity,
            }
        )
    return retrieved
