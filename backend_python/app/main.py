"""
流光艺境 LumiArt - Python后端主应用
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pathlib import Path
import asyncio
import uvicorn

from .config import get_settings, test_database_connection, close_db_pool
from .config.redis import test_redis_connection, close_redis
from .models.verification_code import VerificationCodeModel
from .routers import (
    auth_router,
    videos_router,
    user_router,
    comments_router,
    upload_router,
    ai_router,
    download_router,
    images_router,
    batch_router,
    templates_router,
    inspiration_router,
    payment_router,
    agent_router
)

settings = get_settings()

# 创建FastAPI应用
app = FastAPI(
    title="流光艺境 LumiArt API",
    description="AI视频生成平台 - Python后端",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ================================
# CORS中间件
# ================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================================
# 全局异常处理
# ================================
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理"""
    print(f"\n╔═══════════════════════════════════════════════════════════╗")
    print(f"║         ⚠️  未处理的异常                                  ║")
    print(f"╚═══════════════════════════════════════════════════════════╝")
    print(f"时间: {__import__('datetime').datetime.now().isoformat()}")
    print(f"路径: {request.url}")
    print(f"错误: {str(exc)}")
    print(f"════════════════════════════════════════════════════════════\n")
    
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)}
    )

# ================================
# 注册路由
# ================================
app.include_router(auth_router)
app.include_router(videos_router)
app.include_router(user_router)
app.include_router(comments_router)
app.include_router(upload_router)
app.include_router(ai_router)
app.include_router(download_router)
app.include_router(images_router)
app.include_router(batch_router)
app.include_router(templates_router)
app.include_router(inspiration_router)
app.include_router(payment_router)
app.include_router(agent_router)

# ================================
# 静态文件服务（由Nginx处理，此处注释）
# ================================
# 生产环境由Nginx直接提供静态文件服务
# 确保上传目录存在
UPLOAD_DIR = Path(settings.UPLOAD_DIR)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# 开发环境可以取消注释
# app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# ================================
# 健康检查
# ================================
@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok"}

# ================================
# 启动和关闭事件
# ================================
@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    print("\n╔═══════════════════════════════════════════════════════════╗")
    print("║         流光艺境 LumiArt - 后端服务                       ║")
    print("╚═══════════════════════════════════════════════════════════╝")
    
    # 测试数据库连接
    db_connected = await test_database_connection()
    
    if not db_connected:
        print("\n⚠️  警告: 数据库连接失败，但服务器仍将启动")
        print("   某些功能可能无法正常工作\n")
    
    # 测试Redis连接
    redis_connected = await test_redis_connection()
    
    if not redis_connected:
        print("\n⚠️  警告: Redis连接失败，将使用数据库存储验证码")
        print("   缓存功能将不可用\n")
    
    print("\n╔═══════════════════════════════════════════════════════════╗")
    print("║ ✅ 服务器已启动                                            ║")
    print("╚═══════════════════════════════════════════════════════════╝")
    print(f"🌐 服务器地址: http://localhost:{settings.PORT}")
    print(f"📊 环境: {settings.NODE_ENV}")
    print(f"🔑 API密钥状态:")
    print(f"   Sora2: {'✅ 已配置' if settings.SORA_API_KEY else '❌ 未配置'}")
    print(f"   书生大模型: {'✅ 已配置' if settings.INTERNLM_API_KEY else '❌ 未配置'}")
    print(f"   ModelScope: {'✅ 已配置' if settings.MODELSCOPE_API_KEY else '❌ 未配置'}")
    print(f"\n📚 API文档: http://localhost:{settings.PORT}/docs")
    print(f"📖 ReDoc文档: http://localhost:{settings.PORT}/redoc")
    print("\n🎯 准备接收请求...\n")
    
    # 启动定时任务：每小时清理过期验证码
    async def clean_expired_codes():
        while True:
            try:
                await asyncio.sleep(3600)  # 1小时
                await VerificationCodeModel.clean_expired()
            except Exception as e:
                print(f"清理验证码失败: {e}")
    
    asyncio.create_task(clean_expired_codes())


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    print("\n\n🛑 正在关闭服务器...")
    await close_db_pool()
    await close_redis()
    print("✅ 服务器已关闭")
    print("👋 再见！\n")


# ================================
# 开发环境启动
# ================================
if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=True,
        log_level="info"
    )

