"""
Modular embedding service.

Primary backend: Sentence Transformers (when `sentence-transformers` is installed
and EMBEDDING_PROVIDER=sentence_transformers).
Fallback backend: Deterministic scikit-learn / hashing bag-of-words vectors
so the entire RAG pipeline remains runnable even on Python versions without
PyTorch/FAISS prebuilt wheels (e.g., Python 3.14 on Windows).
"""
from __future__ import annotations

import logging
import os

import numpy as np

logger = logging.getLogger(__name__)

_SENTENCE_MODEL_CACHE: dict[str, object] = {}


class EmbeddingService:
    def __init__(
        self,
        provider: str | None = None,
        model_name: str | None = None,
        dimension: int = 384,
    ) -> None:
        self.requested_provider = (provider or os.getenv("EMBEDDING_PROVIDER", "auto")).lower()
        self.model_name = model_name or os.getenv(
            "EMBEDDING_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2",
        )
        self.dimension = dimension
        self.active_provider = self._resolve_provider()
        self._hash_vectorizer = None

    def _resolve_provider(self) -> str:
        if self.requested_provider == "hashing":
            return "hashing"
        if self.requested_provider in ("sentence_transformers", "auto"):
            try:
                import sentence_transformers  # noqa: F401

                return "sentence_transformers"
            except ImportError:
                if self.requested_provider == "sentence_transformers":
                    logger.warning(
                        "sentence-transformers is not installed; falling back to hashing vectorizer."
                    )
                return "hashing"
        return "hashing"

    def _get_st_model(self):
        if self.model_name not in _SENTENCE_MODEL_CACHE:
            from sentence_transformers import SentenceTransformer

            _SENTENCE_MODEL_CACHE[self.model_name] = SentenceTransformer(self.model_name)
        return _SENTENCE_MODEL_CACHE[self.model_name]

    def _get_hash_vectorizer(self):
        if self._hash_vectorizer is None:
            from sklearn.feature_extraction.text import HashingVectorizer

            self._hash_vectorizer = HashingVectorizer(
                n_features=self.dimension,
                alternate_sign=False,
                norm="l2",
                ngram_range=(1, 2),
                stop_words="english",
            )
        return self._hash_vectorizer

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.dimension), dtype=np.float32)

        if self.active_provider == "sentence_transformers":
            model = self._get_st_model()
            vectors = model.encode(texts, normalize_embeddings=True)  # type: ignore[attr-defined]
            arr = np.asarray(vectors, dtype=np.float32)
            self.dimension = arr.shape[1]
            return arr

        vectorizer = self._get_hash_vectorizer()
        sparse = vectorizer.transform(texts)
        return np.asarray(sparse.toarray(), dtype=np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        return self.embed_texts([query])[0]
