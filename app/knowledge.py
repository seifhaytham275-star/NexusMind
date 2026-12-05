from pathlib import Path
import re
from app.config import get_settings


def retrieve(query: str, limit: int = 5) -> list[dict[str, str]]:
    """Small transparent lexical retriever. Only files added by the operator are treated as policy."""
    root: Path = get_settings().knowledge_dir
    if not root.exists():
        return []
    terms = {t for t in re.findall(r"[\w-]{3,}", query.lower())}
    if not terms:
        return []
    hits: list[dict[str, str]] = []
    for path in root.rglob("*.md"):
        if path.name.lower() == "readme.md":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        tokens = set(re.findall(r"[\w-]{3,}", text.lower()))
        score = len(terms & tokens)
        if score:
            hits.append({"source": path.name, "content": text[:9000], "score": str(score)})
    return sorted(hits, key=lambda item: int(item["score"]), reverse=True)[:limit]
