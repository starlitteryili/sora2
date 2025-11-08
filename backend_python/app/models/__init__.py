"""
数据模型模块
"""
from .user import UserModel
from .video import VideoModel
from .credits import CreditsModel
from .verification_code import VerificationCodeModel
from .like import LikeModel
from .favorite import FavoriteModel
from .comment import CommentModel

__all__ = [
    "UserModel",
    "VideoModel",
    "CreditsModel",
    "VerificationCodeModel",
    "LikeModel",
    "FavoriteModel",
    "CommentModel"
]

