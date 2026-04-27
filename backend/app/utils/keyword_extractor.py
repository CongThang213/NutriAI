"""
Simple keyword extraction utility for Vietnamese/English nutrition chats.
"""

import re
from collections import Counter
from typing import Iterable, List

_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in",
    "is", "it", "of", "on", "or", "that", "the", "this", "to", "with",
    "ban", "banh", "bao", "bi", "bo", "cai", "can", "cho", "co", "cua", "da",
    "day", "de", "den", "duoc", "gi", "gom", "hay", "khong", "la", "lam",
    "mot", "neu", "nhieu", "nhung", "nua", "roi", "sau", "se", "tai", "the",
    "thi", "toi", "trong", "va", "vay", "ve", "voi", "vua",
}


def extract_keywords(*texts: str, max_keywords: int = 8) -> List[str]:
    """Extract lightweight keywords from one or more text inputs."""
    tokens: list[str] = []

    for text in texts:
        if not text:
            continue
        normalized = text.lower()
        normalized = re.sub(r"[^a-z0-9A-Z\u00C0-\u024F\u1E00-\u1EFF\s]", " ", normalized)
        for token in normalized.split():
            if len(token) < 3:
                continue
            if token in _STOPWORDS:
                continue
            if token.isdigit():
                continue
            tokens.append(token)

    counts = Counter(tokens)
    return [word for word, _ in counts.most_common(max_keywords)]


def summarize_keywords(keyword_lists: Iterable[list[str]], limit: int = 20) -> list[dict[str, int | str]]:
    """Aggregate keyword frequencies for reporting endpoints."""
    counter: Counter[str] = Counter()
    for items in keyword_lists:
        for keyword in items or []:
            if keyword:
                counter[str(keyword)] += 1

    return [
        {"keyword": keyword, "count": count}
        for keyword, count in counter.most_common(limit)
    ]
