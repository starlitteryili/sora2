"""
本地存储服务
"""
import os
import httpx
import aiofiles
from pathlib import Path
from typing import Optional
from ..config.settings import get_settings

settings = get_settings()


class StorageService:
    """本地存储服务"""
    
    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.images_dir = self.upload_dir / "images"
        self.videos_dir = self.upload_dir / "videos"
        
        # 确保目录存在
        self.images_dir.mkdir(parents=True, exist_ok=True)
        self.videos_dir.mkdir(parents=True, exist_ok=True)
    
    async def download_video(self, url: str, filename: str) -> str:
        """
        从URL下载视频到本地
        
        Args:
            url: 视频URL
            filename: 保存的文件名
            
        Returns:
            本地文件路径
        """
        file_path = self.videos_dir / filename
        
        print(f"📥 开始下载视频: {url}")
        
        async with httpx.AsyncClient(timeout=300.0) as client:
            async with client.stream("GET", url) as response:
                response.raise_for_status()
                
                async with aiofiles.open(file_path, "wb") as f:
                    async for chunk in response.aiter_bytes(chunk_size=8192):
                        await f.write(chunk)
        
        print(f"✅ 视频下载完成: {file_path}")
        return str(file_path)
    
    def get_public_url(self, file_path: str) -> str:
        """
        获取文件的公网访问URL
        
        Args:
            file_path: 本地文件路径
            
        Returns:
            公网访问URL
        """
        # 提取相对路径
        rel_path = Path(file_path).relative_to(Path.cwd())
        return f"{settings.SERVER_PUBLIC_URL}/{rel_path.as_posix()}"
    
    async def delete_video(self, file_path: str) -> bool:
        """
        删除视频文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否删除成功
        """
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()
                print(f"🗑️ 已删除文件: {file_path}")
                return True
            return False
        except Exception as e:
            print(f"❌ 删除文件失败: {e}")
            return False


# 创建全局实例
storage_service = StorageService()

