"""
认证路由
"""
from fastapi import APIRouter, HTTPException, Depends
from ..schemas.auth import (
    SendCodeRequest, VerifyCodeRequest, TokenResponse,
    RegisterRequest, PasswordLoginRequest, ChangePasswordRequest
)
from ..models.user import UserModel
from ..services.email_service import email_service
from ..services.verification_code_service import verification_code_service
from ..utils.jwt import generate_token
from ..utils.validators import is_valid_email, is_valid_code
from ..middlewares.auth import require_auth

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/send-code")
async def send_code(request: SendCodeRequest):
    """发送验证码"""
    email = request.email
    
    if not is_valid_email(email):
        raise HTTPException(status_code=400, detail="Invalid email address")
    
    # 生成验证码
    code = verification_code_service.generate_code()
    print(f"📧 验证码: {code} - 邮箱: {email}")
    
    # 保存验证码（Redis或数据库）
    await verification_code_service.save_code(email, code)
    
    # 发送验证码邮件
    try:
        await email_service.send_verification_code(email, code)
        
        return {
            "message": "Verification code sent successfully",
            "code": code  # 测试环境返回验证码
        }
    except Exception as e:
        print(f"❌ 发送邮件失败: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")


@router.post("/verify-code", response_model=TokenResponse)
async def verify_code(request: VerifyCodeRequest):
    """验证码登录/注册"""
    email = request.email
    code = request.code
    
    if not is_valid_email(email):
        raise HTTPException(status_code=400, detail="Invalid email address")
    
    if not is_valid_code(code):
        raise HTTPException(status_code=400, detail="Invalid verification code")
    
    # 验证验证码（Redis或数据库）
    is_valid = await verification_code_service.verify_code(email, code)
    
    if not is_valid:
        raise HTTPException(status_code=400, detail="Invalid or expired verification code")
    
    # 查找或创建用户
    user = await UserModel.find_by_email(email)
    
    if not user:
        user = await UserModel.create(email)
        print(f"👤 新用户注册 - 邮箱: {email}, ID: {user['id']}")
    else:
        print(f"👤 用户登录 - 邮箱: {email}, ID: {user['id']}")
    
    # 生成Token
    token = generate_token(user['id'])
    
    return TokenResponse(
        token=token,
        user={
            "id": user['id'],
            "email": user['email']
        }
    )


@router.post("/register")
async def register(request: RegisterRequest):
    """注册新用户"""
    email = request.email
    password = request.password
    username = request.username
    
    # 检查邮箱是否已注册
    existing_user = await UserModel.find_by_email(email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # 创建用户
    user = await UserModel.create(
        email=email,
        password=password,
        username=username
    )
    
    print(f"👤 新用户注册 - 邮箱: {email}, 用户名: {username}, ID: {user['id']}")
    
    return {
        "message": "Registration successful",
        "user": {
            "id": user['id'],
            "email": user['email'],
            "username": user.get('username')
        }
    }


@router.post("/login", response_model=TokenResponse)
async def password_login(request: PasswordLoginRequest):
    """密码登录"""
    email = request.email
    password = request.password
    
    if not is_valid_email(email):
        raise HTTPException(status_code=400, detail="Invalid email address")
    
    # 查找用户
    user = await UserModel.find_by_email(email)
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # 检查密码
    if not user.get('password_hash'):
        raise HTTPException(
            status_code=400, 
            detail="Password not set. Please use email verification code to login"
        )
    
    if not UserModel.verify_password(password, user['password_hash']):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    print(f"👤 用户密码登录 - 邮箱: {email}, ID: {user['id']}")
    
    # 生成Token
    token = generate_token(user['id'])
    
    return TokenResponse(
        token=token,
        user={
            "id": user['id'],
            "email": user['email'],
            "username": user.get('username')
        }
    )

