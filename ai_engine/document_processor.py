from pathlib import Path

from ai_engine.chunker import chunk_segments
from ai_engine.models import ProcessedDocument
from ai_engine.text_extractor import extract_text_segments


def process_document(
    file_path: str | Path,
    *,
    document_id: str,
    filename: str,
    owner_key: str,
    mode: str,
    chunk_size: int = 900,
    chunk_overlap: int = 150,
) -> ProcessedDocument:
    """Run text extraction, cleaning, and overlapping chunking for one uploaded document."""
    segments, page_count = extract_text_segments(
        file_path,
        document_id=document_id,
        filename=filename,
    )
    chunks = chunk_segments(
        segments,
        owner_key=owner_key,
        mode=mode,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    total_chars = sum(len(seg.text) for seg in segments)
    return ProcessedDocument(
        document_id=document_id,
        filename=filename,
        page_count=page_count,
        total_chars=total_chars,
        segments=segments,
        chunks=chunks,
    )
