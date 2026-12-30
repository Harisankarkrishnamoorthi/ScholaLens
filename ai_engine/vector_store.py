"""
Metadata-aware persistent vector store.

Uses FAISS (`IndexFlatIP`) automatically if `faiss-cpu` is installed, and falls
back transparently to a normalized NumPy cosine-similarity store persisted to
disk alongside JSON chunk metadata. Every query strictly enforces `owner_key`
and optional `document_ids` filtering.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

from ai_engine.models import DocumentChunk, RetrievedChunk


class LocalVectorStore:
    def __init__(self, store_dir: str | Path | None = None) -> None:
        raw_dir = store_dir or os.getenv("VECTOR_STORE_DIR", "vector_store")
        self.store_dir = Path(raw_dir)
        self.store_dir.mkdir(parents=True, exist_ok=True)
        self.meta_path = self.store_dir / "chunks.json"
        self.vectors_path = self.store_dir / "vectors.npy"
        self.chunks: list[DocumentChunk] = []
        self.vectors: np.ndarray = np.zeros((0, 0), dtype=np.float32)
        self.backend = self._detect_backend()
        self._load()

    @staticmethod
    def _detect_backend() -> str:
        try:
            import faiss  # noqa: F401

            return "faiss"
        except ImportError:
            return "numpy"

    def _load(self) -> None:
        if self.meta_path.exists() and self.vectors_path.exists():
            raw_chunks = json.loads(self.meta_path.read_text(encoding="utf-8"))
            self.chunks = [DocumentChunk.from_dict(item) for item in raw_chunks]
            self.vectors = np.load(self.vectors_path).astype(np.float32)
            if len(self.chunks) != self.vectors.shape[0]:
                # Keep store consistent if partially written.
                self.chunks = []
                self.vectors = np.zeros((0, 0), dtype=np.float32)
        else:
            self.chunks = []
            self.vectors = np.zeros((0, 0), dtype=np.float32)

    def _persist(self) -> None:
        self.store_dir.mkdir(parents=True, exist_ok=True)
        self.meta_path.write_text(
            json.dumps([c.to_dict() for c in self.chunks], ensure_ascii=False),
            encoding="utf-8",
        )
        np.save(self.vectors_path, self.vectors.astype(np.float32))

    def add_chunks(self, chunks: list[DocumentChunk], embeddings: np.ndarray) -> None:
        if not chunks:
            return
        if len(chunks) != embeddings.shape[0]:
            raise ValueError("Number of chunks must match number of embeddings.")

        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        normalized = (embeddings / norms).astype(np.float32)

        if self.vectors.size == 0 or self.vectors.shape[1] != normalized.shape[1]:
            self.chunks = list(chunks)
            self.vectors = normalized
        else:
            self.chunks.extend(chunks)
            self.vectors = np.vstack([self.vectors, normalized])
        self._persist()

    def delete_document(self, document_id: str) -> int:
        if not self.chunks:
            return 0
        keep_indices = [
            idx for idx, chunk in enumerate(self.chunks) if chunk.document_id != document_id
        ]
        removed = len(self.chunks) - len(keep_indices)
        if removed == 0:
            return 0
        self.chunks = [self.chunks[idx] for idx in keep_indices]
        if keep_indices:
            self.vectors = self.vectors[keep_indices]
        else:
            self.vectors = np.zeros((0, 0), dtype=np.float32)
        self._persist()
        return removed

    def get_chunks_for_owner(
        self,
        *,
        owner_key: str,
        document_ids: list[str] | None = None,
    ) -> list[DocumentChunk]:
        allowed_ids = set(document_ids) if document_ids else None
        return [
            chunk
            for chunk in self.chunks
            if chunk.owner_key == owner_key
            and (allowed_ids is None or chunk.document_id in allowed_ids)
        ]

    def search(
        self,
        query_vector: np.ndarray,
        *,
        owner_key: str,
        document_ids: list[str] | None = None,
        top_k: int = 5,
    ) -> list[RetrievedChunk]:
        if not self.chunks or self.vectors.size == 0:
            return []

        if query_vector.shape[0] != self.vectors.shape[1]:
            return []

        allowed_ids = set(document_ids) if document_ids else None
        candidate_indices = [
            idx
            for idx, chunk in enumerate(self.chunks)
            if chunk.owner_key == owner_key
            and (allowed_ids is None or chunk.document_id in allowed_ids)
        ]
        if not candidate_indices:
            return []

        q = query_vector.astype(np.float32).reshape(1, -1)
        q_norm = np.linalg.norm(q)
        if q_norm > 0:
            q = q / q_norm

        subset = self.vectors[candidate_indices]

        if self.backend == "faiss":
            import faiss

            index = faiss.IndexFlatIP(subset.shape[1])
            index.add(subset)
            k = min(top_k, len(candidate_indices))
            scores, positions = index.search(q, k)
            results: list[RetrievedChunk] = []
            for score, pos in zip(scores[0], positions[0]):
                if pos < 0:
                    continue
                results.append(
                    RetrievedChunk(
                        chunk=self.chunks[candidate_indices[int(pos)]],
                        score=float(score),
                    )
                )
            return results

        scores = (subset @ q.T).ravel()
        top_positions = np.argsort(scores)[::-1][: min(top_k, len(candidate_indices))]
        return [
            RetrievedChunk(
                chunk=self.chunks[candidate_indices[int(pos)]],
                score=float(scores[int(pos)]),
            )
            for pos in top_positions
        ]
