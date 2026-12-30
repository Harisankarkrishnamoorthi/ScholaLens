"""
Text extraction for PDF, DOCX, and TXT files.

NOTE: Text-only extraction. Does NOT perform OCR, image understanding,
chart parsing, or multimodal analysis in this version.
"""
from pathlib import Path

from ai_engine.models import ExtractedSegment
from ai_engine.text_cleaner import clean_text, detect_section_heading


def extract_text_segments(
    file_path: str | Path,
    *,
    document_id: str,
    filename: str,
) -> tuple[list[ExtractedSegment], int]:
    """Extract ordered text segments preserving filename, page number, and section."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Document file not found: {path}")

    ext = path.suffix.lower()
    if ext == ".pdf":
        return _extract_pdf(path, document_id=document_id, filename=filename)
    if ext == ".docx":
        return _extract_docx(path, document_id=document_id, filename=filename)
    if ext == ".txt":
        return _extract_txt(path, document_id=document_id, filename=filename)
    raise ValueError(f"Unsupported file extension for text extraction: '{ext}'")


def _extract_pdf(
    path: Path,
    *,
    document_id: str,
    filename: str,
) -> tuple[list[ExtractedSegment], int]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    segments: list[ExtractedSegment] = []
    current_section: str | None = None

    for index, page in enumerate(reader.pages, start=1):
        raw = page.extract_text() or ""
        cleaned = clean_text(raw)
        if not cleaned:
            continue
        detected = detect_section_heading(cleaned)
        if detected:
            current_section = detected
        segments.append(
            ExtractedSegment(
                document_id=document_id,
                filename=filename,
                text=cleaned,
                page_number=index,
                section=current_section,
            )
        )
    return segments, len(reader.pages)


def _extract_docx(
    path: Path,
    *,
    document_id: str,
    filename: str,
) -> tuple[list[ExtractedSegment], int]:
    from docx import Document as DocxDocument

    doc = DocxDocument(str(path))
    segments: list[ExtractedSegment] = []
    current_section: str | None = None
    buffer: list[str] = []

    for para in doc.paragraphs:
        text = clean_text(para.text)
        if not text:
            continue
        style_name = (para.style.name or "").lower() if para.style else ""
        if "heading" in style_name:
            if buffer:
                segments.append(
                    ExtractedSegment(
                        document_id=document_id,
                        filename=filename,
                        text="\n".join(buffer),
                        page_number=None,  # DOCX has no fixed page numbers without layout rendering
                        section=current_section,
                    )
                )
                buffer = []
            current_section = text[:80]
            continue
        buffer.append(text)

    if buffer:
        segments.append(
            ExtractedSegment(
                document_id=document_id,
                filename=filename,
                text="\n".join(buffer),
                page_number=None,
                section=current_section,
            )
        )

    # Also capture text from DOCX tables so structured study notes aren't lost.
    table_lines: list[str] = []
    for table in doc.tables:
        for row in table.rows:
            cells = [clean_text(cell.text) for cell in row.cells if clean_text(cell.text)]
            if cells:
                table_lines.append(" | ".join(cells))
    if table_lines:
        segments.append(
            ExtractedSegment(
                document_id=document_id,
                filename=filename,
                text="\n".join(table_lines),
                page_number=None,
                section="Tables",
            )
        )

    # Approximate page count is 0 when exact pagination is unavailable.
    return segments, 0


def _extract_txt(
    path: Path,
    *,
    document_id: str,
    filename: str,
) -> tuple[list[ExtractedSegment], int]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    cleaned = clean_text(raw)
    if not cleaned:
        return [], 0

    section = detect_section_heading(cleaned)
    return (
        [
            ExtractedSegment(
                document_id=document_id,
                filename=filename,
                text=cleaned,
                page_number=None,
                section=section,
            )
        ],
        0,
    )
