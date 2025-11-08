"""
Redis缓存服务
"""
import json
from typing import Optional, Any
from ..config.redis import get_redis
from ..config.settings import get_settings

settings = get_settings()


class CacheService:
    """缓存服务类"""
    
    @staticmethod
    async def get(key: str) -> Optional[Any]:
        """获取缓存"""
        if not settings.CACHE_ENABLED:
            return None
        
        try:
            redis = await get_redis()
            value = await redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            print(f"⚠️ 缓存读取失败: {e}")
            return None
    
    @staticmethod
    async def set(key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """设置缓存"""
        if not settings.CACHE_ENABLED:
            return False
        
        try:
            redis = await get_redis()
            ttl = ttl or settings.CACHE_TTL
            await redis.setex(key, ttl, json.dumps(value))
            return True
        except Exception as e:
            print(f"⚠️ 缓存写入失败: {e}")
            return False
    
    @staticmethod
    async def delete(key: str) -> bool:
        """删除缓存"""
        try:
            redis = await get_redis()
            await redis.delete(key)
            return True
        except Exception as e:
            print(f"⚠️ 缓存删除失败: {e}")
            return False
    
    @staticmethod
    async def clear_pattern(pattern: str) -> int:
        """清除匹配模式的所有缓存"""
        try:
            redis = await get_redis()
            keys = await redis.keys(pattern)
            if keys:
                return await redis.delete(*keys)
            return 0
        except Exception as e:
            print(f"⚠️ 批量删除缓存失败: {e}")
            return 0


# 创建全局实例
cache_service = CacheService()

