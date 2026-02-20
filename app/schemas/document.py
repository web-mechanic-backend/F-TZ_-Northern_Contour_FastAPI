
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

from app.models.document import DocumentStatus

class DocumentBase(BaseModel):
    title: str = Field(..., minlength=3, maxlength=120, description="Document title (3-120 chars)")
    content: Optional[str] = Field(default="")

class DocumentCreate(DocumentBase):
    pass

class DocumentUpdate(BaseModel):
    title: Optional[str] = Field(None, minlength=3, maxlength=120)
    content: Optional[str] = None


class DocumentRead(DocumentBase):
    id: int
    project_id: int
    status: DocumentStatus
    created_by: int
    updated_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class DocumentReadWithDetails(DocumentRead):
    creator_email: Optional[str] = None
    updater_email: Optional[str] = None
    version_count: int = 0

    