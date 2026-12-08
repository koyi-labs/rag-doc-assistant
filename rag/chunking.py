"""Split documents into paragraph-aware, sentence-safe chunks."""
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    source: str
    text: str
    para: int


_ABBREVIATIONS = {"dr", "mr", "mrs", "ms", "prof", "sr", "jr",
                  "e.g", "i.e", "u.s", "u.k"}


def split_sentences(text):
    parts = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    sentences = []
    for part in parts:
        if sentences:
            prev_word = sentences[-1].rsplit(" ", 1)[-1].rstrip(".").lower()
            if prev_word in _ABBREVIATIONS or re.search(
                    r"(?:^|\s)[A-Z]\.$", sentences[-1]):
                sentences[-1] = f"{sentences[-1]} {part}"
                continue
        sentences.append(part)
    return sentences


def _merge_short_paragraphs(paragraphs):
    merged, pending = [], None
    for paragraph in paragraphs:
        if len(paragraph.split()) < 5:
            pending = f"{pending} {paragraph}" if pending else paragraph
            continue
        if pending:
            paragraph = f"{pending} {paragraph}"
            pending = None
        merged.append(paragraph)
    if pending:
        if merged:
            merged[-1] = f"{merged[-1]} {pending}"
        else:
            merged.append(pending)
    return merged


def chunk_text(source, text, size=60):
    chunks = []
    paragraphs = [p for p in
                  (" ".join(p.split()) for p in re.split(r"\n\s*\n", text))
                  if p]
    for para_no, paragraph in enumerate(
            _merge_short_paragraphs(paragraphs), start=1):
        words = paragraph.split()
        if len(words) <= size:
            chunks.append(Chunk(source, paragraph, para_no))
            continue
        current = []
        for sentence in split_sentences(paragraph):
            sentence_words = sentence.split()
            if len(current) + len(sentence_words) > size and current:
                chunks.append(Chunk(source, " ".join(current), para_no))
                current = []
            current.extend(sentence_words)
        if current:
            chunks.append(Chunk(source, " ".join(current), para_no))
    return chunks
