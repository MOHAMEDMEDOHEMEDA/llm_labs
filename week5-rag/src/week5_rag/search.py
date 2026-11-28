"""Paragraph chunks and sparse TF-IDF embeddings for a small support handbook."""

import math
import re
from collections import Counter
from pathlib import Path

STOP = {
    "a",
    "an",
    "and",
    "are",
    "can",
    "do",
    "for",
    "how",
    "i",
    "in",
    "is",
    "it",
    "my",
    "of",
    "on",
    "the",
    "to",
    "what",
    "where",
    "with",
}
HANDBOOK = {
    "billing": "Duplicate charge? Send both receipt IDs to billing for a refund review.",
    "access": "Password reset links expire in 15 minutes. Request a new link from Sign In.",
    "sync": "For missing offline changes, reconnect and keep the app open until sync finishes.",
}


def tokens(text):
    return [word for word in re.findall(r"\w+", text.casefold()) if word not in STOP]


def load_folder(folder):
    docs = {p.stem: p.read_text(encoding="utf-8") for p in sorted(Path(folder).glob("*.md"))}
    if not docs:
        raise ValueError("The folder must contain Markdown documents.")
    return docs


class Index:
    def __init__(self, documents, chunk_words=100):
        if chunk_words < 1:
            raise ValueError("chunk_words must be positive")
        self.chunks = {}
        for name, body in documents.items():
            number = 0
            for paragraph in re.split(r"\n\s*\n", body.strip()):
                words = paragraph.split()
                for offset in range(0, len(words), chunk_words):
                    number += 1
                    self.chunks[f"{name}#{number}"] = " ".join(words[offset : offset + chunk_words])
        counts = Counter(word for chunk in self.chunks.values() for word in set(tokens(chunk)))
        self.idf = {w: 1 + math.log((1 + len(self.chunks)) / (1 + n)) for w, n in counts.items()}
        self.vectors = {key: self.vector(chunk) for key, chunk in self.chunks.items()}

    def vector(self, text):
        weights = {w: n * self.idf[w] for w, n in Counter(tokens(text)).items() if w in self.idf}
        norm = math.sqrt(sum(v * v for v in weights.values()))
        return {w: v / norm for w, v in weights.items()}

    def search(self, question, k=3):
        if k < 1:
            raise ValueError("k must be positive")
        query = self.vector(question)
        scores = [
            (sum(value * vector.get(word, 0) for word, value in query.items()), key)
            for key, vector in self.vectors.items()
        ]
        return [
            key
            for score, key in sorted(scores, key=lambda pair: (-pair[0], pair[1]))[:k]
            if score > 0
        ]


def citation(chunks, choice):
    """Accept only an exact excerpt from a retrieved source."""
    if not isinstance(choice, dict):
        return None
    source, quote = choice.get("source"), choice.get("quote")
    if (
        isinstance(source, str)
        and isinstance(quote, str)
        and quote.strip()
        and source in chunks
        and quote in chunks[source]
    ):
        return {"source": source, "quote": quote}
    return None
