from typing import Literal

from pydantic import BaseModel, Field


class ResearchCompareRequest(BaseModel):
    documentIds: list[str] = Field(default_factory=list)


class PaperComparisonRowSchema(BaseModel):
    documentId: str
    title: str
    authors: str
    year: int | None = None
    methodology: str
    datasetOrSample: str
    keyFindings: str
    limitations: str


class ResearchCompareResponse(BaseModel):
    methodologyComparison: str
    findingsComparison: str
    limitationsAnalysis: str
    literatureSurvey: list[PaperComparisonRowSchema]
    isMock: bool = False


class ResearchGapsRequest(BaseModel):
    documentIds: list[str] = Field(default_factory=list)


class ResearchGapItemSchema(BaseModel):
    id: str
    title: str
    category: Literal["Methodological", "Dataset", "Evaluation", "Domain"]
    evidence: str
    opportunity: str
    severity: Literal["high", "medium", "low"]


class ResearchGapsResponse(BaseModel):
    summary: str
    gaps: list[ResearchGapItemSchema]
    isMock: bool = False
