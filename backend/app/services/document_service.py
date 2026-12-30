from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.document import Document
from app.schemas.document import DocumentItemResponse, UserMode
from app.services.ai_interface import (
    delete_document_vectors,
    ingest_document,
    make_owner_key,
)

# Basic magic-byte checks for uploaded formats (defense in depth alongside extension validation).
EXPECTED_MIME_TYPES: dict[str, set[str]] = {
    ".pdf": {"application/pdf", "application/octet-stream"},
    ".docx": {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/octet-stream",
        "application/zip",
    },
    ".txt": {"text/plain", "application/octet-stream"},
}


def to_document_response(doc: Document) -> DocumentItemResponse:
    return DocumentItemResponse(
        id=doc.id,
        name=doc.original_filename,
        sizeBytes=doc.size_bytes,
        fileType=doc.file_type,
        mode=doc.mode,  # type: ignore[arg-type]
        uploadedAt=doc.uploaded_at,
        pageCount=doc.page_count,
        status=doc.status,  # type: ignore[arg-type]
        summary=doc.summary,
        authors=doc.authors,
        year=doc.year,
        venue=doc.venue,
        methodology=doc.methodology,
        findings=doc.findings,
        limitations=doc.limitations,
    )


def _validate_content_signature(ext: str, content: bytes) -> None:
    if ext == ".pdf" and not content.startswith(b"%PDF"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file does not appear to be a valid PDF document.",
        )
    if ext == ".docx" and not content.startswith(b"PK"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file does not appear to be a valid DOCX document.",
        )
    if ext == ".txt":
        try:
            content.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="TXT files must be valid UTF-8 text.",
            ) from exc


async def save_uploaded_document(
    db: Session,
    *,
    file: UploadFile,
    mode: UserMode,
    researcher_id: str | None,
    guest_session_id: str | None,
) -> DocumentItemResponse:
    settings = get_settings()
    raw_name = Path(file.filename or "").name.strip()
    if not raw_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must include a filename.",
        )

    ext = Path(raw_name).suffix.lower()
    if ext not in settings.allowed_extensions_set:
        allowed = ", ".join(sorted(settings.allowed_extensions_set))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext or 'unknown'}'. Allowed: {allowed}.",
        )

    content_type = (file.content_type or "application/octet-stream").lower()
    if ext in EXPECTED_MIME_TYPES and content_type not in EXPECTED_MIME_TYPES[ext]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unexpected MIME type '{content_type}' for {ext} file.",
        )

    data = await file.read()
    if len(data) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )

    _validate_content_signature(ext, data)

    doc_id = f"doc-{uuid4().hex[:12]}"
    stored_filename = f"{doc_id}{ext}"
    target_path = settings.upload_path / stored_filename
    target_path.write_bytes(data)

    doc = Document(
        id=doc_id,
        owner_researcher_id=researcher_id,
        guest_session_id=guest_session_id,
        mode=mode,
        original_filename=raw_name,
        stored_filename=stored_filename,
        storage_path=str(target_path),
        mime_type=content_type,
        file_type=ext.lstrip(".").upper(),
        size_bytes=len(data),
        page_count=0,
        status="processing",  # AI parsing & indexing handled by Member 3 in Phase 3
        summary=None,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    # Trigger text extraction, chunking, embedding, and metadata extraction (Phase 3).
    owner_key = make_owner_key(
        mode=mode,
        researcher_id=researcher_id,
        guest_session_id=guest_session_id,
    )
    ingest_document(db, doc, owner_key=owner_key)

    return to_document_response(doc)


def list_documents_for_owner(
    db: Session,
    *,
    mode: UserMode,
    researcher_id: str | None,
    guest_session_id: str | None,
) -> list[DocumentItemResponse]:
    stmt = select(Document).where(Document.mode == mode)
    if mode == "researcher":
        stmt = stmt.where(Document.owner_researcher_id == researcher_id)
    else:
        stmt = stmt.where(Document.guest_session_id == guest_session_id)

    stmt = stmt.order_by(Document.uploaded_at.desc())
    docs = db.scalars(stmt).all()
    return [to_document_response(doc) for doc in docs]


def delete_document_for_owner(
    db: Session,
    *,
    document_id: str,
    researcher_id: str | None,
    guest_session_id: str | None,
) -> Document:
    doc = db.get(Document, document_id)
    if doc is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    if doc.mode == "researcher":
        if not researcher_id or doc.owner_researcher_id != researcher_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to delete this document.",
            )
    else:
        if not guest_session_id or doc.guest_session_id != guest_session_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to delete this document.",
            )

    file_path = Path(doc.storage_path)
    if file_path.exists():
        file_path.unlink(missing_ok=True)

    delete_document_vectors(doc.id)
    db.delete(doc)
    db.commit()
    return doc
