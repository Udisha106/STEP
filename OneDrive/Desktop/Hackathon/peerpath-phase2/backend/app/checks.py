"""Automatic checks on what the AI returns."""
import re

from . import config
from .book import clean


def load_terms():
    lines = config.TERMS_FILE.read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip()]


def missing_terms(english, translated, terms):
    """Terms used in the English answer that are not unchanged in the translation."""
    return [
        t for t in terms
        if re.search(rf"\b{re.escape(t)}\b", english, re.IGNORECASE) and t.lower() not in translated.lower()
    ]


def real_lines(quoted, passages):
    """Keep only quotes that really appear in the textbook passages."""
    found = []
    for line in quoted:
        line = clean(line)
        if len(line) > 15 and any(line in text for _, text in passages):
            found.append(line)
    return found
