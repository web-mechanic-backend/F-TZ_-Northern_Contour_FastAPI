import os
import sys

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.session import create_db_and_tables
from app.routers import users


@asynccontextmanager
async def lifespan(app: FastAPI):
    result = create_db_and_tables()
    if hasattr(result, "_await_"):
        await result
    yield

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
       ## Документ-центр API для ИП «Северный Контур

       Внутренний веб-API сервис для управления документами по проектам.

       ## Возможности:
• Аутентификация — JWT токены, bcrypt хэширование паролей
• Роли — admin, manager, worker, viewer
• Проекты — создание, редактирование, управление доступом
• Документы — создание, редактирование, публикация, архивирование
• Версионирование — автоматическое сохранение версий документов
• Аудит — журнал всех действий пользователей

       ## Роли:
• admin — полный доступ ко всем проектам и пользователям
• manager — редактирует проекты, даёт доступ участникам своих проектов
• worker — читает и редактирует документы в рамках доступа "editor"
• viewer — только чтение в рамках выданного доступа
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

def set_up_cors_middleware(app: FastAPI):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


set_up_cors_middleware(app)
app.include_router(users.router)

@app.get("/", tags=["Root"])
def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

def main() -> None:
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)



if __name__ == "_main_":
    main()
    

