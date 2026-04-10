from src.chunking import ChunkingStrategyComparator
from pathlib import Path

comparator = ChunkingStrategyComparator()
# Using two representative files
files = ['data/Viettel Cloud WAF.md', 'data/rag_system_design.md']

print("| Document | Strategy | Chunk Count | Avg Length | Preserves Context? |")
print("|-----------|----------|-------------|------------|-------------------|")

for f_path in files:
    path = Path(f_path)
    if not path.exists():
        continue
    text = path.read_text(encoding='utf-8')
    res = comparator.compare(text, chunk_size=300)
    
    # Mapping for display names
    display_names = {
        'fixed_size': 'FixedSizeChunker',
        'by_sentences': 'SentenceChunker',
        'recursive': 'RecursiveChunker'
    }
    
    # Preserves context context notes
    preservation = {
        'fixed_size': 'Low',
        'by_sentences': 'Medium',
        'recursive': 'High'
    }
    
    for s in ['fixed_size', 'by_sentences', 'recursive']:
        print(f"| {path.name} | {display_names[s]} | {res[s]['count']} | {res[s]['avg_length']:.2f} | {preservation[s]} |")
    print("| | | | | |") # Spacer
