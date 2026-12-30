from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_researcher
from app.db.session import get_db
from app.models.document import Document
from app.models.researcher import Researcher
from app.schemas.research import (
    ResearchCompareRequest,
    ResearchCompareResponse,
    ResearchGapsRequest,
    ResearchGapsResponse,
)
from app.services import ai_interface

router = APIRouter(prefix="/api/research", tags=["Research Analysis"])


def _verify_researcher_documents(
    db: Session,
    researcher: Researcher,
    document_ids: list[str],
) -> None:
    for doc_id in document_ids:
        doc = db.get(Document, doc_id)
        if doc is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document '{doc_id}' not found.",
            )
        if doc.owner_researcher_id != researcher.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"You do not have access to document '{doc_id}'.",
            )


@router.post(
    "/compare",
    response_model=ResearchCompareResponse,
    summary="Compare methodologies, findings, and limitations across uploaded papers",
)
def compare_papers(
    payload: ResearchCompareRequest,
    researcher: Annotated[Researcher, Depends(get_current_researcher)],
    db: Annotated[Session, Depends(get_db)],
) -> ResearchCompareResponse:
    _verify_researcher_documents(db, researcher, payload.documentIds)
    return ai_interface.compare_research_papers(
        db=db,
        researcher_id=researcher.id,
        document_ids=payload.documentIds,
    )


@router.post(
    "/gaps",
    response_model=ResearchGapsResponse,
    summary="Suggest potential research gaps supported by uploaded paper limitations",
)
def research_gaps(
    payload: ResearchGapsRequest,
    researcher: Annotated[Researcher, Depends(get_current_researcher)],
    db: Annotated[Session, Depends(get_db)],
) -> ResearchGapsResponse:
    _verify_researcher_documents(db, researcher, payload.documentIds)
    return ai_interface.analyze_research_gaps(
        db=db,
        researcher_id=researcher.id,
        document_ids=payload.documentIds,
    )
