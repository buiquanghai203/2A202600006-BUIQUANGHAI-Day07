import os
from pathlib import Path
from dotenv import load_dotenv

from src.chunking import FixedSizeChunker, SentenceChunker, RecursiveChunker, MarkdownHeaderChunker
import re
from src.models import Document
from src.store import EmbeddingStore
from src.embeddings import LocalEmbedder
from src.agent import KnowledgeBaseAgent
from src.llms import RealLLM

# Bảng tra cứu Metadata thủ công cho các tài liệu Viettel IDC
MANUAL_METADATA = {
    "Viettel Cloud WAF": {
        "product": "Cloud WAF", "category": "web_security", 
        "service_type": "WAF", "provider": "Viettel IDC"
    },
    "Viettel Cloudrity": {
        "product": "Cloudrity", "category": "web_security", 
        "service_type": "Anti-DDoS & WAF", "provider": "Viettel IDC"
    },
    "Viettel Threat Intelligence": {
        "product": "Threat Intelligence", "category": "threat_intelligence", 
        "service_type": "Threat Feed", "provider": "Viettel IDC"
    },
    "Viettel Virtual SOC": {
        "product": "Virtual SOC", "category": "soc_monitoring", 
        "service_type": "Managed SOC", "provider": "Viettel IDC"
    },
    "Viettel CSMP": {
        "product": "CSMP", "category": "consulting", 
        "service_type": "Maturity Program", "provider": "Viettel IDC"
    },
    "Viettel Endpoint Security": {
        "product": "Endpoint Security", "category": "endpoint_protection", 
        "service_type": "EDR/EPP", "provider": "Viettel IDC"
    }
}

def load_data():
    """Nạp tất cả file .md và .txt từ thư mục data/"""
    docs = []
    data_dir = Path("data")
    if not data_dir.exists():
        print("❌ Thư mục 'data/' không tồn tại!")
        return []
        
    for file_path in data_dir.glob("*"):
        if file_path.suffix.lower() in [".md", ".txt"]:
            try:
                content = file_path.read_text(encoding="utf-8")
                # Lấy metadata thủ công nếu có
                doc_id = file_path.stem
                extra_meta = MANUAL_METADATA.get(doc_id, {})
                base_meta = {"source": str(file_path)}
                base_meta.update(extra_meta)
                
                docs.append(Document(id=doc_id, content=content, metadata=base_meta))
            except Exception as e:
                print(f"⚠️ Không thể đọc file {file_path}: {e}")
    return docs

def select_chunker():
    print("\n--- ✂️ CHỌN CHIẾN LƯỢC CHUNKING ---")
    print("1. Fixed Size (Cắt cố định)")
    print("2. Sentence (Theo câu)")
    print("3. Recursive (Đệ quy thông minh)")
    print("4. Markdown Header (Theo đề mục - Custom)")
    
    choice = input("Nhập lựa chọn của bạn (1-4, mặc định 3): ") or "3"
    
    if choice == "1":
        sz = int(input("Nhập chunk_size (mặc định 500): ") or "500")
        ov = int(input("Nhập overlap (mặc định 50): ") or "50")
        return FixedSizeChunker(chunk_size=sz, overlap=ov)
    elif choice == "2":
        sent = int(input("Số câu mỗi chunk (mặc định 3): ") or "3")
        return SentenceChunker(max_sentences_per_chunk=sent)
    elif choice == "4":
        return MarkdownHeaderChunker()
    else:
        sz = int(input("Nhập chunk_size (mặc định 600): ") or "600")
        return RecursiveChunker(chunk_size=sz)

def main():
    # Load cấu hình từ .env
    load_dotenv(override=True)
    
    print("\n" + "="*50)
    print("🚀 KHỞI ĐỘNG LUỒNG 2: REAL RAG (INTERACTIVE MODE)")
    print("="*50)
    
    # 1. Nạp dữ liệu
    docs = load_data()
    if not docs:
        print("❌ Không tìm thấy tài liệu nào trong thư mục data/. Hãy thêm file vào đó rồi chạy lại.")
        return
    print(f"📦 Đã nạp {len(docs)} tài liệu.")

    # 2. Chọn chiến lược Chunking
    chunker = select_chunker()
    
    # 3. Khởi tạo và Lưu trữ
    print("\n⚙️  Đang khởi tạo Vector Store...")
    embedder = LocalEmbedder()
    store = EmbeddingStore(embedding_fn=embedder)
    
    print(f"🧠 Đang xử lý tài liệu sử dụng {chunker.__class__.__name__}...")
    for doc in docs:
        chunks = chunker.chunk(doc.content)
        for i, c in enumerate(chunks):
            metadata = doc.metadata.copy()
            # Nếu là Markdown Chunker, trích xuất heading
            if isinstance(chunker, MarkdownHeaderChunker):
                first_line = c.split("\n")[0]
                header_match = re.match(r"^#{1,6}\s+(.*)$", first_line)
                metadata["heading"] = header_match.group(1) if header_match else "General"
            
            store.add_documents([
                Document(id=f"{doc.id}_chunk_{i}", content=c, metadata=metadata)
            ])
    
    print(f"✅ Đã lưu trữ {store.get_collection_size()} đoạn văn bản vào bộ nhớ.")

    # 4. Agent
    llm = RealLLM()
    agent = KnowledgeBaseAgent(store=store, llm_fn=llm)

    print("\n" + "✨" * 20)
    print("🤖 HỆ THỐNG SẴN SÀNG!")
    print("✨" * 20)

    top_k = 3 # Mặc định
    while True:
        question = input("\n👤 Câu hỏi (hoặc '/topk N', 'thoát'): ")
        
        if not question.strip():
            continue
            
        if question.lower() in ["exit", "quit", "thoát"]:
            print("👋 Tạm biệt!")
            break
            
        if question.startswith("/topk "):
            try:
                top_k = int(question.split(" ")[1])
                print(f"⚙️  Đã đổi Top-K thành {top_k}")
                continue
            except:
                print("❌ Sai cú pháp. Dùng /topk 5")
                continue

        # TRUY XUẤT THÔNG TIN CHI TIẾT (Thinking process)
        print("-" * 30)
        print(f"🔍 Đang tìm kiếm (Top-{top_k})...")
        results = store.search(question, top_k=top_k)
        
        for i, res in enumerate(results, 1):
            score = res.get("score", 0.0)
            src = res["metadata"].get("source", "Unknown")
            heading = res["metadata"].get("heading", "N/A")
            print(f"  [{i}] Score: {score:.4f} | Source: {Path(src).name} | Header: {heading}")
            preview = res["content"][:100].replace("\n", " ")
            print(f"      Preview: {preview}...")
        print("-" * 30)

        # TRẢ LỜI
        print("🧠 AI đang suy nghĩ câu trả lời...")
        answer = agent.answer(question, top_k=top_k)
        print(f"\n🤖 AI TRẢ LỜI:\n{answer}")

if __name__ == "__main__":
    main()
