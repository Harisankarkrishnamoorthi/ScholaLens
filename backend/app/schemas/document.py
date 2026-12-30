from datetime import datetime
from typing import Literal

from pydantic import BaseModel

UserMode = Literal["student", "researcher"]


class DocumentItemResponse(BaseModel):
    id: str
    name: str
    sizeBytes: int
    fileType: str
    mode: UserMode
    uploadedAt: datetime
    pageCount: int
    status: Literal["indexed", "processing", "failed"]
    summary: str | None = None
    authors: str | None = None
    year: int | None = None
    venue: str | None = None
    methodology: str | None = None
    findings: str | None = None
    limitations: str | None = None


class DocumentDeleteResponse(BaseModel):
    id: str
    deleted: bool
    message: str
