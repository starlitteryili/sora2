"""
上传路由
"""
import os
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from ..middlewares.auth import require_auth
from ..config.settings import get_settings

router = APIRouter(prefix="/api/upload", tags=["上传"])
settings = get_settings()

# 确保上传目录存在
UPLOAD_DIR = Path(settings.UPLOAD_DIR)
IMAGES_DIR = UPLOAD_DIR / "images"
VIDEOS_DIR = UPLOAD_DIR / "videos"

IMAGES_DIR.mkdir(parents=True, exist_ok=True)
VIDEOS_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/image")
async def upload_image(
    file: UploadFile = File(...),
    user_id: int = Depends(require_auth)
):
    """上传图片"""
    # 验证文件类型
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="只支持图片文件")
    
    # 生成唯一文件名
    ext = Path(file.filename).suffix
    filename = f"{uuid.uuid4().hex}{ext}"
    file_path = IMAGES_DIR / filename
    
    # 保存文件
    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        
        file_size_mb = len(content) / (1024 * 1024)
        
        print(f"✅ 图片上传成功:")
        print(f"  - 文件名: {filename}")
        print(f"  - 大小: {file_size_mb:.2f} MB")
        print(f"  - 路径: {file_path}")
        
        # 返回本地文件绝对路径（用于本地开发）
        # 格式: file://D:/setup/sora2/backend_python/uploads/images/xxx.jpg
        local_path = str(file_path.absolute()).replace('\\', '/')
        file_url = f"file://{local_path}"
        
        print(f"  - 返回URL: {file_url}")
        
        return {
            "url": file_url,
            "quality": None  # 可以添加图片质量检测
        }
    except Exception as e:
        print(f"❌ 图片上传失败: {e}")
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


@router.post("/video")
async def upload_video(
    file: UploadFile = File(...),
    user_id: int = Depends(require_auth)
):
    """上传视频"""
    # 验证文件类型
    if not file.content_type or not file.content_type.startswith("video/"):
        raise HTTPException(status_code=400, detail="只支持视频文件")
    
    # 生成唯一文件名
    ext = Path(file.filename).suffix
    filename = f"{uuid.uuid4().hex}{ext}"
    file_path = VIDEOS_DIR / filename
    
    # 保存文件
    try:
        content = await file.read()
        
        # 检查文件大小
        if len(content) > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="文件太大")
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        file_size_mb = len(content) / (1024 * 1024)
        
        print(f"✅ 视频上传成功:")
        print(f"  - 文件名: {filename}")
        print(f"  - 大小: {file_size_mb:.2f} MB")
        print(f"  - 路径: {file_path}")
        
        # 返回本地文件绝对路径（用于本地开发）
        # 格式: file://D:/setup/sora2/backend_python/uploads/videos/xxx.mp4
        local_path = str(file_path.absolute()).replace('\\', '/')
        file_url = f"file://{local_path}"
        
        print(f"  - 返回URL: {file_url}")
        
        return {"url": file_url}
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ 视频上传失败: {e}")
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")

