"""
认证相关Schema
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class SendCodeRequest(BaseModel):
    """发送验证码请求"""
    email: EmailStr


class VerifyCodeRequest(BaseModel):
    """验证码登录请求"""
    email: EmailStr
    code: str


class RegisterRequest(BaseModel):
    """注册请求"""
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=50)
    username: str = Field(..., min_length=2, max_length=50)


class PasswordLoginRequest(BaseModel):
    """密码登录请求"""
    email: EmailStr
    password: str


class ChangePasswordRequest(BaseModel):
    """修改密码请求"""
    oldPassword: Optional[str] = None
    newPassword: str = Field(..., min_length=6, max_length=50)


class TokenResponse(BaseModel):
    """Token响应"""
    token: str
    user: dict

