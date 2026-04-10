from typing import Callable

from .store import EmbeddingStore


class KnowledgeBaseAgent:
    """
    An agent that answers questions using a vector knowledge base.

    Retrieval-augmented generation (RAG) pattern:
        1. Retrieve top-k relevant chunks from the store.
        2. Build a prompt with the chunks as context.
        3. Call the LLM to generate an answer.
    """

    def __init__(self, store: EmbeddingStore, llm_fn: Callable[[str], str]) -> None:
        self.store = store
        self.llm_fn = llm_fn

    def answer(self, question: str, top_k: int = 3) -> str:
        """
        Retrieves relevant context from the store and uses the LLM to provide an answer.
        """
        # 1. Retrieve top-k relevant chunks
        results = self.store.search(question, top_k=top_k)
        
        # 2. Build context string from results
        context_parts = [r["content"] for r in results]
        context = "\n---\n".join(context_parts)
        
        # 3. Build a simple prompt
        prompt = f"Answer the following question based ONLY on the provided context.\n\nContext:\n{context}\n\nQuestion: {question}\n\nAnswer:"
        
        # 4. Call LLM
        return self.llm_fn(prompt)
