"""
认证中间件
"""
from fastapi import Request, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from ..utils.jwt import verify_token

security = HTTPBearer(auto_error=False)


async def get_current_user_id(
    credentials: Optional[HTTPAuthorizationCredentials] = None
) -> Optional[int]:
    """
    从Token获取当前用户ID（可选认证）
    
    Args:
        credentials: HTTP认证凭证
        
    Returns:
        用户ID或None
    """
    if not credentials:
        return None
    
    token = credentials.credentials
    user_id = verify_token(token)
    return user_id


async def require_auth(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> int:
    """
    要求认证，返回用户ID
    
    Args:
        credentials: HTTP认证凭证
        
    Returns:
        用户ID
        
    Raises:
        HTTPException: 认证失败时抛出401错误
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供认证凭证"
        )
    
    token = credentials.credentials
    user_id = verify_token(token)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证"
        )
    
    return user_id

