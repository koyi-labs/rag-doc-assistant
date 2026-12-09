"""TF-IDF index over document chunks."""
import re

from sklearn.feature_extraction.text import (
    ENGLISH_STOP_WORDS, TfidfVectorizer)
from sklearn.metrics.pairwise import cosine_similarity

from .chunking import Chunk


_NO_STEM = {"this", "that", "does", "has", "was", "his", "its", "yes",
            "thus", "plus", "less", "across", "unless", "series",
            "hundred", "billing", "setting", "opening", "during"}


def _norm_token(token):
    if token in _NO_STEM:
        return token
    if len(token) > 4 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 5 and token.endswith("ing"):
        stem = token[:-3]
        if len(stem) >= 2 and stem[-1] == stem[-2] \
                and stem[-1] not in "aeiou":
            stem = stem[:-1]
        return stem
    if len(token) > 5 and token.endswith("ed"):
        return token[:-2]
    if (len(token) > 3 and token.endswith("s")
            and not token.endswith("ss")):
        return token[:-1]
    return token


def _stem_tokens(text):
    return [_norm_token(t) for t in re.findall(r"[a-z0-9]+", text.lower())]


def _norm_terms(text):
    return {_norm_token(t) for t in re.findall(r"[a-z0-9]+", text.lower())}


STEMMED_STOP_WORDS = sorted(_norm_token(w) for w in ENGLISH_STOP_WORDS)


class TfidfIndex:
    """TF-IDF index over document chunks with cosine-similarity search."""

    def __init__(self, chunks):
        self.chunks = list(chunks)
        self.sources = [chunk.source for chunk in self.chunks]
        self.texts = [chunk.text for chunk in self.chunks]
        self.vectorizer = TfidfVectorizer(
            stop_words=STEMMED_STOP_WORDS, tokenizer=_stem_tokens,
            token_pattern=None)
        self.matrix = self.vectorizer.fit_transform(self.texts)
        self.idf = dict(zip(self.vectorizer.get_feature_names_out(),
                            self.vectorizer.idf_))
        self.vocabulary = set(self.idf)
        self.doc_terms = {}
        for chunk in self.chunks:
            self.doc_terms.setdefault(chunk.source, set()).update(
                _norm_terms(chunk.text))

    def search(self, query, top_k=3):
        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.matrix)[0]
        ranked = sorted(range(len(scores)), key=lambda i: scores[i],
                        reverse=True)
        return [(self.chunks[i], float(scores[i]))
                for i in ranked[:top_k] if scores[i] > 0]


def build_index(data_dir, chunk_words=60):
    """Load documents, chunk them, and build the index."""
    from .chunking import chunk_text
    from .ingest import load_documents

    chunks = []
    for source, text in load_documents(data_dir):
        chunks.extend(chunk_text(source, text, size=chunk_words))
    if not chunks:
        from .ingest import DocumentLoadError
        raise DocumentLoadError(
            f"Documents in {data_dir} produced no chunks. Check that "
            "the files contain real text.")
    try:
        return TfidfIndex(chunks)
    except ValueError as exc:
        if "empty vocabulary" not in str(exc):
            raise
        from .ingest import DocumentLoadError
        raise DocumentLoadError(
            f"Documents in {data_dir} contain no searchable terms. "
            "Check that the files contain real text.") from exc
