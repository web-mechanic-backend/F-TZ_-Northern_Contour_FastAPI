from fastapi import Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List

from app.db.session import get_session
from app.core.security import get_current_user
from app.models.user import User, GlobalRole
from app.models.project import Project
from app.models.project_access import ProjectAccess, ProjectPermission

def require_roles(*roles: List[str]):
    def dep(current_user: User = Depends(get_current_user)):
        if roles and current_user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Operation requires specific role")
        return current_user
    return dep

def is_project_owner_or_admin(project_id: int, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if current_user.role == GlobalRole.admin or project.owner_id == current_user.id:
        return True
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not owner or admin")

def has_project_access_or_owner(project_id: int, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if current_user.role == GlobalRole.admin or project.owner_id == current_user.id:
        return True
    stmt = select(ProjectAccess).where(ProjectAccess.project_id == project_id, ProjectAccess.user_id == current_user.id)
    pa = session.exec(stmt).first()
    if not pa:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No access")
    return True

def require_project_editor(project_id: int, session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if current_user.role == GlobalRole.admin or project.owner_id == current_user.id:
        return True
    stmt = select(ProjectAccess).where(ProjectAccess.project_id == project_id, ProjectAccess.user_id == current_user.id)
    pa = session.exec(stmt).first()
    if not pa or pa.permission != ProjectPermission.editor:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Editor permission required")
    return True