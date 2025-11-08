"""
路由模块
"""
from .auth import router as auth_router
from .videos import router as videos_router
from .user import router as user_router
from .comments import router as comments_router
from .upload import router as upload_router
from .ai import router as ai_router
from .download import router as download_router
from .images import router as images_router
from .batch import router as batch_router
from .templates import router as templates_router
from .inspiration import router as inspiration_router
from .payment import router as payment_router
from .agent import router as agent_router

__all__ = [
    "auth_router",
    "videos_router",
    "user_router",
    "comments_router",
    "upload_router",
    "ai_router",
    "download_router",
    "images_router",
    "batch_router",
    "templates_router",
    "inspiration_router",
    "payment_router",
    "agent_router"
]

