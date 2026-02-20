from typing import Optional, List
from sqlmodel import Session, select
from fastapi import HTTPException, status

from app.models.project import ProjectCreate, Project, ProjectAccess, ProjectUpdate
from app.models.user import User, UserRole
from app.logging import log_action
from app.enums import EntityType
from app.core.permissions import can_manage_project

class ProjectService:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, project_id: int) -> Optional[Project]:
        return self.session.get(Project, project_id)

    def create_project(self, project_data: ProjectCreate, owner: User) -> Project:
        project = Project(
            title=project_data.title,
            description=project_data.description,
            owner_id=owner.id
        )

        self.session.add(project)
        self.session.commit()
        self.session.refresh(project)

        log_action(
            session=self.session,
            user_id=owner.id,
            action="create_project",
            entity_type=EntityType.project,
            entity_id=project.id,
            meta={"title": project.title}
        )
        return project

    def list_projects(self, user: User, skip: int = 0, limit: int = 200) -> List[Project]:
       
        if user.role == UserRole.admin:
            statement = select(Project).offset(skip).limit(limit)
            return list(self.session.exec(statement).all())

        
        owned_projects = self.session.exec(
            select(Project).where(Project.owner_id == user.id)
        ).all()
        owned_ids = {p.id for p in owned_projects}

        
        accesses = self.session.exec(
            select(ProjectAccess).where(ProjectAccess.user_id == user.id)
        ).all()
        access_project_ids = {a.project_id for a in accesses}

        all_project_ids = owned_ids | access_project_ids

        if not all_project_ids:
            return []

        statement = select(Project).where(Project.id.in_(all_project_ids)).offset(skip).limit(limit)
        return list(self.session.exec(statement).all())

    def get_project(self, project_id: int, user: User) -> Project:
        project = self.get_by_id(project_id)

        if project is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        
        if user.role == UserRole.admin or project.owner_id == user.id:
            return project

        access = self.session.exec(
            select(ProjectAccess).where(
                ProjectAccess.project_id == project_id,
                ProjectAccess.user_id == user.id
            )
        ).first()

        if not access:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )

        return project
    
    def update_project(self, project_id: int, project_data: ProjectUpdate, user: User) -> Project:
        project = self.get_by_id(project_id)
        if not project:
         raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

        if not can_manage_project(self.session, user, project_id):
         raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin or project owner can update"
        )
        

        update_data = project_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(project, key, value)

        self.session.add(project)
        self.session.commit()
        self.session.refresh(project)

        log_action(
            session=self.session,
            user_id=user.id,
            action="update project",
            entity_type=EntityType.project,
            entity_id=project.id,
            meta={"updated_fields": list(update_data.keys())}
)

        return project
    

    def list_documents(self, project_id: int, user: User, skip: int = 0, limit: int = 20) -> list[Document]:
        self._check_project_exists(project_id)
        self._check_view_permission(user, project_id)

        statement = select(Document).where(
            Document.project_id == project_id
        ).offset(skip).limit(limit)
        return list(self.session.exec(statement).all())

    def get_document(self, doc_id: int, user: User) -> Document:
        document = self._check_document_exists(doc_id)
        self._check_view_permission(user, document.project_id)
        return document

    def update_document(self, doc_id: int, doc_data: DocumentUpdate, user: User) -> Document:
        document = self._check_document_exists(doc_id)
        self._check_edit_permission(user, document.project_id)

        update_data = doc_data.model_dump(exclude_unset=True)
        content_changed = False

        if "content" in update_data and update_data["content"] != document.content:
            content_changed = True


    