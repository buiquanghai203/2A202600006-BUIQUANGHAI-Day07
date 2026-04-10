import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load valid environment vars
load_dotenv()

from src.chunking import MarkdownHeaderChunker
from src.store import EmbeddingStore
from src.embeddings import LocalEmbedder
from src.agent import KnowledgeBaseAgent
from src.models import Document
from src.llms import RealLLM

def to_ascii(s):
    if s is None: return ""
    return str(s).encode('ascii', 'ignore').decode('ascii')
    
# Or safely print utf-8
def write_utf8(text):
    print(text.encode("utf-8").decode("utf-8"), flush=True)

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
        "Viettel Cloud WAF có những gói dịch vụ nào?",
        "Giải pháp nào của Viettel giúp chống tấn công DDoS?",
        "Viettel Threat Intelligence thu thập dữ liệu từ những nguồn nào?",
        "SOC của Viettel tổ chức vận hành như thế nào?",
        "Viettel Endpoint Security hỗ trợ những hệ điều hành nào?"
    ]

    try:
        real_llm = RealLLM()
        agent = KnowledgeBaseAgent(store=store, llm_fn=real_llm)
    except Exception as e:
        print(f"Cannot initialize RealLLM: {e}")
        return

    print("\n--- SECTION 6 BENCHMARK REAL ---")
    
    for i, q in enumerate(queries, 1):
        try:
            results = store.search(q, top_k=1)
            if not results:
                continue
            res = results[0]
            score = res.get('score', 0.0)
            
            # Using prompt to force brief answer
            prompt = f"Trl ngắn gọn: {q}"
            ans = agent.answer(prompt, top_k=1)
            
            chunk_summary = res['content'][:50].replace('\n', ' ')
            ans_summary = ans.replace('\n', ' ')
            
            print(f"Query {i}: {ans_summary}")
            
        except Exception as e:
            print(f"Error {i}: {e}")

if __name__ == "__main__":
    main()
