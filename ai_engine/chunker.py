from uuid import uuid4

from ai_engine.models import DocumentChunk, ExtractedSegment


def chunk_segments(
    segments: list[ExtractedSegment],
    *,
    owner_key: str,
    mode: str,
    chunk_size: int = 900,
    chunk_overlap: int = 150,
) -> list[DocumentChunk]:
    """Split extracted segments into overlapping character chunks with preserved provenance."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be >= 0 and < chunk_size")

    chunks: list[DocumentChunk] = []
    chunk_index = 0
    step = chunk_size - chunk_overlap

    for seg in segments:
        text = seg.text.strip()
        if not text:
            continue

        start = 0
        length = len(text)
        while start < length:
            end = min(start + chunk_size, length)
            if end < length:
                # Prefer breaking at a sentence or word boundary inside the last 180 chars.
                boundary = max(
                    text.rfind(". ", start + int(chunk_size * 0.6), end),
                    text.rfind("\n", start + int(chunk_size * 0.6), end),
                    text.rfind(" ", start + int(chunk_size * 0.6), end),
                )
                if boundary > start:
                    end = boundary + 1

            piece = text[start:end].strip()
            if piece:
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"chk-{uuid4().hex[:12]}",
                        document_id=seg.document_id,
                        filename=seg.filename,
                        owner_key=owner_key,
                        mode=mode,
                        text=piece,
                        chunk_index=chunk_index,
                        page_number=seg.page_number,
                        section=seg.section,
                        metadata={
                            "char_length": len(piece),
                            "has_page_number": seg.page_number is not None,
                        },
                    )
                )
                chunk_index += 1

            if end >= length:
                break
            start = max(start + step, end - chunk_overlap)

    return chunks
