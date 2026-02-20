from datetime import datetime
from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship


class Project(SQLModel, table=True):
    __tablename__ = " projects"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=120, min_length=3)
    description: Optional[str] = Field(default=None)
    owner_id: int = Field(foreign_key="users.id" )
    # created_at: datetime = Field(default_factory=datetime.utcnow)

    owner: "User" = Relationship( back_populates="owned_projects")
    
    document: list["ProjectAccess"] = Relationship(back_populates="project")
    document: list["Document"]


    
    if "TYPE CHECKING":
         from app.models.user import User
         from app.models.project_access import ProjectAccess
         from app.models.document import Document