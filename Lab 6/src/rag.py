"""Simple RAG: split documents into chunks and retrieve the best matches
using TF-IDF-like scoring (pure Python, no extra dependencies)."""
import math
import re
from collections import Counter
from pathlib import Path

STOP = set("a an the of to in is are for and or on at be by with what when how do does can i my you your it this that from as".split())


def stem(word: str) -> str:
    """Very light plural stemming: 'transcripts' -> 'transcript'."""
    return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word


def tokenize(text: str) -> list[str]:
    return [stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def load_chunks(docs_dir: Path) -> list[dict]:
    """Each '## section' of each .md/.txt file becomes one chunk."""
    chunks = []
    for path in sorted(Path(docs_dir).glob("*")):
        if path.suffix not in {".md", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        title = path.stem.replace("_", " ").title()
        for part in re.split(r"\n(?=## )", text):
            part = part.strip()
            if len(part) > 20:
                chunks.append({"source": path.name, "text": f"[{title}] {part}"})
    return chunks


class Retriever:
    def __init__(self, docs_dir: Path):
        self.chunks = load_chunks(docs_dir)
        self.tokens = [Counter(tokenize(c["text"])) for c in self.chunks]
        n = len(self.chunks)
        df = Counter(t for toks in self.tokens for t in toks)
        self.idf = {t: math.log((n + 1) / (c + 0.5)) + 1 for t, c in df.items()}

    def search(self, question: str, k: int = 3) -> list[dict]:
        q = tokenize(question)
        scored = []
        for chunk, toks in zip(self.chunks, self.tokens):
            score = sum(self.idf.get(t, 0) * (1 + math.log(toks[t])) for t in q if t in toks)
            if score > 0:
                scored.append((score, chunk))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [dict(c, score=round(s, 2)) for s, c in scored[:k]]
