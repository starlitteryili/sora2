"""
用户路由
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from ..middlewares.auth import require_auth, security
from ..models.user import UserModel
from ..models.video import VideoModel
from ..models.favorite import FavoriteModel
from ..models.credits import CreditsModel

router = APIRouter(prefix="/api/user", tags=["用户"])


class ChangePasswordRequest(BaseModel):
    """修改密码请求"""
    oldPassword: Optional[str] = None
    newPassword: str = Field(..., min_length=6, max_length=50)


@router.get("/profile")
async def get_profile(user_id: int = Depends(require_auth)):
    """获取用户资料"""
    user = await UserModel.find_by_id(user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": user['id'],
        "email": user.get('email'),
        "phone": user.get('phone'),
        "credits": user.get('credits', 0),
        "created_at": user['created_at']
    }


@router.get("/videos")
async def get_user_videos(
    page: int = 1,
    limit: int = 20,
    user_id: int = Depends(require_auth)
):
    """获取用户视频列表"""
    videos = await VideoModel.find_by_user_id(user_id, page, limit)
    return {"videos": videos}


@router.get("/favorites")
async def get_user_favorites(
    page: int = 1,
    limit: int = 20,
    user_id: int = Depends(require_auth)
):
    """获取用户收藏列表"""
    favorites = await FavoriteModel.find_by_user_id(user_id, page, limit)
    return {"videos": favorites}


@router.get("/credits/balance")
async def get_credits_balance(user_id: int = Depends(require_auth)):
    """获取积分余额"""
    balance = await CreditsModel.get_balance(user_id)
    return {"balance": balance}


@router.get("/credits/transactions")
async def get_credits_transactions(
    page: int = 1,
    limit: int = 20,
    user_id: int = Depends(require_auth)
):
    """获取积分交易记录"""
    transactions = await CreditsModel.get_transactions(user_id, page, limit)
    return {"transactions": transactions}


@router.post("/change-password")
async def change_password(
    request: ChangePasswordRequest,
    user_id: int = Depends(require_auth)
):
    """修改密码"""
    user = await UserModel.find_by_id(user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # 如果用户已设置密码，需要验证旧密码
    if user.get('password_hash'):
        if not request.oldPassword:
            raise HTTPException(status_code=400, detail="Old password is required")
        
        if not UserModel.verify_password(request.oldPassword, user['password_hash']):
            raise HTTPException(status_code=401, detail="Invalid old password")
    
    # 更新密码
    await UserModel.update_password(user_id, request.newPassword)
    
    print(f"🔒 用户 {user_id} 密码已更新")
    
    return {"message": "Password updated successfully"}

