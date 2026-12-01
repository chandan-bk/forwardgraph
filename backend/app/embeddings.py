"""SentenceTransformer embedding loader and cosine similarity utilities."""

from __future__ import annotations

import logging
from functools import lru_cache
from typing import Iterable

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from .config import settings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=2)
def _load_model(model_name: str):
    from sentence_transformers import SentenceTransformer

    logger.info("Loading embedding model: %s", model_name)
    try:
        return SentenceTransformer(model_name, local_files_only=True)
    except Exception:
        return SentenceTransformer(model_name)


def get_model():
    """Return the cached SentenceTransformer model instance."""
    return _load_model(settings.embedding_model_name)


def encode_text(text: str) -> list[float]:
    """Encode a single string into a normalized embedding vector."""
    model = get_model()
    vec = model.encode(text, normalize_embeddings=True)
    return [float(x) for x in np.asarray(vec, dtype=np.float32).tolist()]


def encode_texts(texts: Iterable[str]) -> list[list[float]]:
    """Batch-encode strings into normalized embedding vectors."""
    items = list(texts)
    if not items:
        return []
    model = get_model()
    vecs = model.encode(items, normalize_embeddings=True)
    return [
        [float(x) for x in row]
        for row in np.asarray(vecs, dtype=np.float32).tolist()
    ]


def compute_cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """Compute cosine similarity between two embedding vectors using scikit-learn."""
    a = np.asarray(vec_a, dtype=np.float32).reshape(1, -1)
    b = np.asarray(vec_b, dtype=np.float32).reshape(1, -1)
    score = float(cosine_similarity(a, b)[0][0])
    return max(-1.0, min(1.0, score))
