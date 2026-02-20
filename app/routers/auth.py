
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from app.schemas.auth import Token, UserCreate

from app.core.security import get_current_user, require_admin
from app.db.session import get_session
from app.models.user import UserLogin, User
from app.schemas.user import UserRead
from app.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(
    user_data: UserCreate,
    session: Session = Depends(get_session),
    is_admin: bool = Depends(require_admin),
    current_user: User = Depends(get_current_user)
):
    
    if not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    service = UserService(session)
    return service.create_user(user_data, current_user)


@router.post("/login", response_model=Token)
def login(
    credentials: UserLogin,
    session: Session = Depends(get_session)
):
    service = UserService(session)
    return service.authenticate(credentials)


@router.post("/login", response_model=Token)
def login(
    credentials: UserLogin,
    session: Session = Depends(get_session)
):
    service = UserService(session)
    return service.authenticate(credentials)

@router.get("/me", response_model=UserRead)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

