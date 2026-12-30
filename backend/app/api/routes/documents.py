from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_optional_researcher, get_student_guest_session_id
from app.db.session import get_db
from app.models.researcher import Researcher
from app.schemas.document import DocumentDeleteResponse, DocumentItemResponse, UserMode
from app.services.document_service import (
    delete_document_for_owner,
    list_documents_for_owner,
    save_uploaded_document,
)

router = APIRouter(prefix="/api/documents", tags=["Documents"])


@router.post(
    "/upload",
    response_model=DocumentItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a PDF, DOCX, or TXT document",
)
async def upload_document(
    file: Annotated[UploadFile, File(...)],
    mode: Annotated[UserMode, Form(...)],
    db: Annotated[Session, Depends(get_db)],
    researcher: Annotated[Researcher | None, Depends(get_optional_researcher)],
    guest_session_id: Annotated[str, Depends(get_student_guest_session_id)],
) -> DocumentItemResponse:
    if mode == "researcher" and researcher is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Researcher authentication is required to upload research papers.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return await save_uploaded_document(
        db,
        file=file,
        mode=mode,
        researcher_id=researcher.id if mode == "researcher" and researcher else None,
        guest_session_id=guest_session_id if mode == "student" else None,
    )


@router.get(
    "",
    response_model=list[DocumentItemResponse],
    summary="List uploaded documents for the current student session or researcher",
)
def list_documents(
    mode: Annotated[UserMode, Query(...)],
    db: Annotated[Session, Depends(get_db)],
    researcher: Annotated[Researcher | None, Depends(get_optional_researcher)],
    guest_session_id: Annotated[str, Depends(get_student_guest_session_id)],
) -> list[DocumentItemResponse]:
    if mode == "researcher" and researcher is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Researcher authentication is required to list research papers.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return list_documents_for_owner(
        db,
        mode=mode,
        researcher_id=researcher.id if mode == "researcher" and researcher else None,
        guest_session_id=guest_session_id if mode == "student" else None,
    )


@router.delete(
    "/{document_id}",
    response_model=DocumentDeleteResponse,
    summary="Delete an uploaded document owned by the caller",
)
def delete_document(
    document_id: str,
    db: Annotated[Session, Depends(get_db)],
    researcher: Annotated[Researcher | None, Depends(get_optional_researcher)],
    guest_session_id: Annotated[str, Depends(get_student_guest_session_id)],
) -> DocumentDeleteResponse:
    deleted = delete_document_for_owner(
        db,
        document_id=document_id,
        researcher_id=researcher.id if researcher else None,
        guest_session_id=guest_session_id,
    )
    return DocumentDeleteResponse(
        id=deleted.id,
        deleted=True,
        message=f"Document '{deleted.original_filename}' deleted.",
    )
