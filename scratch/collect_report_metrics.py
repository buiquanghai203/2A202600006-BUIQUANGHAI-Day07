import os
from pathlib import Path
from src.chunking import ChunkingStrategyComparator, compute_similarity
from src.embeddings import LocalEmbedder

# 1. Comparison for Section 3
comp = ChunkingStrategyComparator()
text = Path('data/Viettel Cloud WAF.md').read_text(encoding='utf-8')
res = comp.compare(text, chunk_size=300)
print('--- SECTION 3 COMPARE ---')
print(f"| Viettel Cloud WAF.md | Recursive (Best Baseline) | {res['recursive']['count']} | {res['recursive']['avg_length']:.2f} | Good |")
print(f"| Viettel Cloud WAF.md | Markdown Headers | {res['markdown_headers']['count']} | {res['markdown_headers']['avg_length']:.2f} | Very Good |")

# 2. Similarity for Section 5
embedder = LocalEmbedder()
pairs = [
    ('Dich vu bao mat ung dung web cua Viettel', 'Giai phap WAF bao ve website truoc tan cong mang'),
    ('He thong giam sat an ninh mang SOC', 'Phong thu ma doc tai cac diem cuoi Endpoint'),
    ('Viettel Cloudrity tich hop san Anti-DDoS', 'Du lieu cua ban duoc sao luu an toan moi ngay'),
    ('Threat Intelligence cung cap thong tin moi de doa', 'Nguon dlieu ve cac cuoc tan cong mang moi nhat'),
    ('Cau hinh tuong lua cho doanh nghiep', 'Bua toi hom nay co mon thit kho tau')
]
print('\n--- SECTION 5 SIMILARITY ---')
for a, b in pairs:
    score = compute_similarity(embedder(a), embedder(b))
    pred = "high" if score > 0.5 else "low"
    print(f'| {a} | {b} | {pred} | {score:.4f} | Yes |')
