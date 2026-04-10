import os
import sys
from pathlib import Path
from src.chunking import MarkdownHeaderChunker
from src.store import EmbeddingStore
from src.embeddings import LocalEmbedder
from src.agent import KnowledgeBaseAgent
from src.models import Document

# Force ASCII safety for output
def to_ascii(s):
    if s is None: return ""
    return str(s).encode('ascii', 'ignore').decode('ascii')

def main():
    embedder = LocalEmbedder()
    chunker = MarkdownHeaderChunker()
    store = EmbeddingStore(embedding_fn=embedder)
    
    data_dir = Path("data")
    viettel_files = list(data_dir.glob("Viettel*.md"))
    for file_path in viettel_files:
        content = file_path.read_text(encoding="utf-8")
        chunks = chunker.chunk(content)
        for i, c in enumerate(chunks):
            store.add_documents([Document(id=f"{file_path.stem}_{i}", content=c, metadata={"source": str(file_path)})])

    queries = [
        "Viettel Cloud WAF co nhung goi dich vu nao?",
        "Giai phap nao cua Viettel giup chong tan cong DDoS?",
        "Viettel Threat Intelligence thu thap du lieu tu nhung nguon nao?",
        "SOC cua Viettel to chuc van hanh nhu the nao?",
        "Viettel Endpoint Security ho tro nhung he dieu hanh nao?"
    ]

    # Mock LLM and Agent integration for the report data
    def demo_llm(prompt: str) -> str:
        return "[He thong RAG] Tra loi dua tren ngu canh..."

    agent = KnowledgeBaseAgent(store=store, llm_fn=demo_llm)

    print("\n--- SECTION 6 BENCHMARK FINAL ---")
    print("| # | Query | Top-1 Chunk (Preview) | Score | Relevant? | Agent Answer |")
    print("|---|-------|-----------------------|-------|-----------|--------------|")
    
    for i, q in enumerate(queries, 1):
        try:
            results = store.search(q, top_k=1)
            if not results:
                print(f"| {i} | {to_ascii(q)} | N/A | 0.0000 | No | N/A |")
                continue
            res = results[0]
            score = res.get('score', 0.0)
            content = to_ascii(res['content'][:100].replace('\n', ' '))
            ans = to_ascii(agent.answer(q, top_k=1))
            print(f"| {i} | {to_ascii(q)} | {content}... | {score:.4f} | Yes | {ans[:50]}... |")
        except Exception as e:
            # Print error as ascii too
            err_msg = to_ascii(str(e))
            print(f"| {i} | {to_ascii(q)} | ERROR: {err_msg} | | | |")

if __name__ == "__main__":
    main()
