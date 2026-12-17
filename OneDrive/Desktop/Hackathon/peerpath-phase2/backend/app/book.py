"""Reads the chapter PDFs and finds the passages that match a question (works offline, no cost)."""
import math
import re
import unicodedata
from collections import Counter
from functools import lru_cache

from pypdf import PdfReader

from . import config

STOPWORDS = set("a an and are as at be by can do does for from how in is it of on or that the their them "
                "they this to was what when where which why with you your explain tell about".split())


def clean(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)  # join words split across lines
    return re.sub(r"\s+", " ", text).strip()


def words(text):
    found = re.findall(r"[a-z]+", text.lower())
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in found if w not in STOPWORDS]


def split_passages(text, size=5):
    """Group sentences into short overlapping passages."""
    sentences = [s for s in re.split(r"(?<=[.?!])\s+", text) if s]
    return [" ".join(sentences[i:i + size]) for i in range(0, len(sentences), size - 1)]


@lru_cache(maxsize=1)
def load_passages():
    passages = []
    for path in sorted(config.CHAPTER_DIR.glob("*.pdf")):
        text = clean("\n".join(page.extract_text() or "" for page in PdfReader(path).pages))
        passages += [(path.name, p) for p in split_passages(text)]
    return passages


def search(query, passages, top=6):
    """BM25 ranking: rare words that appear often in a passage count most."""
    docs = [Counter(words(text)) for _, text in passages]
    if not docs:
        return []
    average = sum(sum(d.values()) for d in docs) / len(docs) or 1
    spread = Counter(w for d in docs for w in d)
    scores = []
    for index, doc in enumerate(docs):
        length = sum(doc.values())
        score = sum(
            math.log(1 + (len(docs) - spread[w] + 0.5) / (spread[w] + 0.5))
            * doc[w] * 2.5 / (doc[w] + 1.5 * (0.25 + 0.75 * length / average))
            for w in set(words(query)) if w in doc
        )
        if score > 0:
            scores.append((score, index))
    return [passages[i] for _, i in sorted(scores, reverse=True)[:top]]
