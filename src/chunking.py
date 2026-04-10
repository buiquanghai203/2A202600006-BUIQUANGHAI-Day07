from __future__ import annotations

import math
import re


class FixedSizeChunker:
    """
    Split text into fixed-size chunks with optional overlap.

    Rules:
        - Each chunk is at most chunk_size characters long.
        - Consecutive chunks share overlap characters.
        - The last chunk contains whatever remains.
        - If text is shorter than chunk_size, return [text].
    """

    def __init__(self, chunk_size: int = 500, overlap: int = 50) -> None:
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk(self, text: str) -> list[str]:
        if not text:
            return []
        if len(text) <= self.chunk_size:
            return [text]

        step = self.chunk_size - self.overlap
        chunks: list[str] = []
        for start in range(0, len(text), step):
            chunk = text[start : start + self.chunk_size]
            chunks.append(chunk)
            if start + self.chunk_size >= len(text):
                break
        return chunks


class SentenceChunker:
    """
    Split text into chunks of at most max_sentences_per_chunk sentences.

    Sentence detection: split on ". ", "! ", "? " or ".\n".
    Strip extra whitespace from each chunk.
    """

    def __init__(self, max_sentences_per_chunk: int = 3) -> None:
        self.max_sentences_per_chunk = max(1, max_sentences_per_chunk)

    def chunk(self, text: str) -> list[str]:
        if not text.strip():
            return []
            
        # Split into sentences using lookbehind to keep the punctuation
        # Rules: split on ". ", "! ", "? " or ".\n"
        sentences = re.split(r'(?<=[.!?])\s+', text.strip())
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return []
            
        chunks = []
        for i in range(0, len(sentences), self.max_sentences_per_chunk):
            chunk_group = sentences[i : i + self.max_sentences_per_chunk]
            chunks.append(" ".join(chunk_group))
            
        return chunks


class RecursiveChunker:
    """
    Recursively split text using separators in priority order.

    Default separator priority:
        ["\n\n", "\n", ". ", " ", ""]
    """

    DEFAULT_SEPARATORS = ["\n\n", "\n", ". ", " ", ""]

    def __init__(self, separators: list[str] | None = None, chunk_size: int = 500) -> None:
        self.separators = self.DEFAULT_SEPARATORS if separators is None else list(separators)
        self.chunk_size = chunk_size

    def chunk(self, text: str) -> list[str]:
        if not text:
            return []
        return self._split(text, self.separators)

    def _split(self, current_text: str, remaining_separators: list[str]) -> list[str]:
        # Base case: text is small enough
        if len(current_text) <= self.chunk_size:
            return [current_text]
            
        # Base case: no more separators to try
        if not remaining_separators:
            return [current_text[i : i + self.chunk_size] for i in range(0, len(current_text), self.chunk_size)]

        # Get the first separator and list the rest
        separator = remaining_separators[0]
        next_separators = remaining_separators[1:]

        # Split current text by separator
        if separator == "":
            # Split by character
            splits = list(current_text)
        else:
            splits = current_text.split(separator)
            
        final_chunks = []
        current_chunk_parts = []
        current_length = 0
        
        for part in splits:
            # If a single part is larger than chunk_size, recursively split it using next separators
            if len(part) > self.chunk_size:
                # If we have collected something in current_chunk_parts, push it first
                if current_chunk_parts:
                    final_chunks.append(separator.join(current_chunk_parts))
                    current_chunk_parts = []
                    current_length = 0
                
                # Recursively split the oversized part
                final_chunks.extend(self._split(part, next_separators))
            else:
                # Try to combine parts
                # Note: separator length matters if it's not the first part
                sep_len = len(separator) if current_chunk_parts else 0
                
                if current_length + sep_len + len(part) <= self.chunk_size:
                    current_chunk_parts.append(part)
                    current_length += sep_len + len(part)
                else:
                    # Current chunk is full, push it
                    if current_chunk_parts:
                        final_chunks.append(separator.join(current_chunk_parts))
                    
                    # Start a new chunk with current part
                    current_chunk_parts = [part]
                    current_length = len(part)
        
        # Add the last one if anything remains
        if current_chunk_parts:
            final_chunks.append(separator.join(current_chunk_parts))
            
        return final_chunks


class MarkdownHeaderChunker:
    """
    Split text based on Markdown headers (# H1, ## H2, etc.).
    Keeps everything under a header together as one chunk.
    """

    def chunk(self, text: str) -> list[str]:
        if not text:
            return []
            
        lines = text.split("\n")
        chunks = []
        current_chunk = []
        
        for line in lines:
            # Check if line starts with a header
            if re.match(r"^#{1,6}\s", line):
                if current_chunk:
                    chunks.append("\n".join(current_chunk).strip())
                current_chunk = [line]
            else:
                current_chunk.append(line)
        
        # Add the last chunk
        if current_chunk:
            chunks.append("\n".join(current_chunk).strip())
            
        return [c for c in chunks if c]


def _dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def compute_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """
    Compute cosine similarity between two vectors.

    cosine_similarity = dot(a, b) / (||a|| * ||b||)

    Returns 0.0 if either vector has zero magnitude.
    """
    if not vec_a or not vec_b:
        return 0.0
        
    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = sum(a * a for a in vec_a) ** 0.5
    norm_b = sum(b * b for b in vec_b) ** 0.5
    
    if norm_a == 0 or norm_b == 0:
        return 0.0
        
    return dot_product / (norm_a * norm_b)


class ChunkingStrategyComparator:
    """Run all built-in chunking strategies and compare their results."""

    def compare(self, text: str, chunk_size: int = 200) -> dict:
        strategies = {
            'fixed_size': FixedSizeChunker(chunk_size=chunk_size, overlap=20),
            'by_sentences': SentenceChunker(max_sentences_per_chunk=3),
            'recursive': RecursiveChunker(chunk_size=chunk_size),
            'markdown_headers': MarkdownHeaderChunker()
        }
        
        results = {}
        for name, chunker in strategies.items():
            chunks = chunker.chunk(text)
            count = len(chunks)
            avg_len = sum(len(c) for c in chunks) / count if count > 0 else 0
            
            results[name] = {
                'count': count,
                'avg_length': avg_len,
                'chunks': chunks
            }
        return results
