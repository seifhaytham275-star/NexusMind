from pathlib import Path
import math
import re
from collections import Counter
from app.config import get_settings

TOKEN_RE = re.compile(r"[\\w-]{2,}", re.UNICODE)

def _chunks(text: str, source: str, size: int = 1800, overlap: int = 180) -> list[dict[str, str]]:
    """Split source documents into bounded, citation-preserving chunks."""
    headings = []
    current_heading = "Document"
    lines = text.splitlines()
    buffer: list[str] = []
    for line in lines:
        if line.lstrip().startswith("#"):
            if buffer:
                headings.append((current_heading, "\\n".join(buffer).strip()))
                buffer = []
            current_heading = line.lstrip("# ").strip() or "Document"
        buffer.append(line)
    if buffer:
        headings.append((current_heading, "\\n".join(buffer).strip()))
    result = []
    for heading, section in headings:
        if not section:
            continue
        start = 0
        while start < len(section):
            piece = section[start:start + size].strip()
            if piece:
                result.append({"source": source, "heading": heading, "content": piece})
            if start + size >= len(section):
                break
            start += size - overlap
    return result

def retrieve(query: str, limit: int = 6) -> list[dict[str, str]]:
    """BM25-inspired lexical retrieval over approved Markdown source documents."""
    root: Path = get_settings().knowledge_dir
    if not root.exists():
        return []
    query_terms = TOKEN_RE.findall(query.lower())
    if not query_terms:
        return []
    query_counts = Counter(query_terms)
    docs: list[dict[str, str]] = []
    for path in root.rglob("*.md"):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        relative = str(path.relative_to(root)).replace("\\\\", "/")
        if relative.lower() == "readme.md":
            continue
        docs.extend(_chunks(text, relative))
    if not docs:
        return []
    tokenized = [TOKEN_RE.findall((d["heading"] + " " + d["content"]).lower()) for d in docs]
    doc_freq: Counter[str] = Counter()
    for terms in tokenized:
        doc_freq.update(set(terms))
    avg_len = sum(map(len, tokenized)) / max(len(tokenized), 1)
    total_docs = len(tokenized)
    scored = []
    for doc, terms in zip(docs, tokenized):
        counts = Counter(terms)
        length = len(terms) or 1
        score = 0.0
        for term, q_count in query_counts.items():
            frequency = counts.get(term, 0)
            if not frequency:
                continue
            idf = math.log(1 + (total_docs - doc_freq[term] + 0.5) / (doc_freq[term] + 0.5))
            denominator = frequency + 1.2 * (0.25 + 0.75 * length / max(avg_len, 1))
            score += idf * frequency * 2.2 / denominator * min(q_count, 2)
        if score > 0:
            scored.append((score, doc))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [
        {**doc, "score": f"{score:.4f}"}
        for score, doc in scored[:limit]
    ]
