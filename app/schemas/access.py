from pydantic import BaseModel
from typing import Optional

class AccessGrant(BaseModel):
    user_id: int
    permission: str  

class AccessRead(BaseModel):
    id: int
    project_id: int
    user_id: int
    permission: str
    granted_by: Optional[int]