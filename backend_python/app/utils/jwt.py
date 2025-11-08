"""
JWT工具函数
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from ..config.settings import get_settings

settings = get_settings()


def generate_token(user_id: int) -> str:
    """
    生成JWT Token
    
    Args:
        user_id: 用户ID
        
    Returns:
        JWT Token字符串
    """
    # 计算过期时间
    expires_delta = timedelta(days=7)  # 默认7天
    expire = datetime.utcnow() + expires_delta
    
    # 创建payload
    payload = {
        "user_id": user_id,
        "exp": expire,
        "iat": datetime.utcnow()
    }
    
    # 生成token
    token = jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return token


def verify_token(token: str) -> Optional[int]:
    """
    验证JWT Token并返回用户ID
    
    Args:
        token: JWT Token字符串
        
    Returns:
        用户ID，如果验证失败返回None
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM]
        )
        user_id: int = payload.get("user_id")
        return user_id
    except JWTError:
        return None

