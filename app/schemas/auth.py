from datetime import datetime
from pydantic import BaseModel
from typing import Optional

class AuditRead(BaseModel):
    id: int
    user_id: Optional[int]
    action: str
    entity_type: Optional[str]
    entity_id: Optional[int]
    meta: Optional[str]
    created_at: datetime