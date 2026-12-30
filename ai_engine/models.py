from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class ExtractedSegment:
    """Single text segment extracted from a document with preserved provenance."""

    document_id: str
    filename: str
    text: str
    page_number: int | None = None
    section: str | None = None


@dataclass
class DocumentChunk:
    """Chunked text unit ready for embedding and metadata-filtered retrieval."""

    chunk_id: str
    document_id: str
    filename: str
    owner_key: str
    mode: str
    text: str
    chunk_index: int
    page_number: int | None = None
    section: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DocumentChunk":
        return cls(
            chunk_id=str(data["chunk_id"]),
            document_id=str(data["document_id"]),
            filename=str(data["filename"]),
            owner_key=str(data["owner_key"]),
            mode=str(data["mode"]),
            text=str(data["text"]),
            chunk_index=int(data["chunk_index"]),
            page_number=data.get("page_number"),
            section=data.get("section"),
            metadata=dict(data.get("metadata") or {}),
        )

    def format_citation(self) -> str:
        if self.page_number is not None:
            return f"{self.filename} (p.{self.page_number})"
        if self.section:
            return f"{self.filename} ({self.section})"
        return self.filename


@dataclass
class RetrievedChunk:
    """Chunk returned by semantic retrieval / reranking with relevance scores."""

    chunk: DocumentChunk
    score: float
    rerank_score: float | None = None

    @property
    def effective_score(self) -> float:
        return self.rerank_score if self.rerank_score is not None else self.score


@dataclass
class ProcessedDocument:
    """Output of the document processing pipeline (extract → clean → chunk)."""

    document_id: str
    filename: str
    page_count: int
    total_chars: int
    segments: list[ExtractedSegment]
    chunks: list[DocumentChunk]
