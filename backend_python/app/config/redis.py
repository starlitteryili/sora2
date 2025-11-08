"""
Redis配置和连接管理
"""
import redis.asyncio as aioredis
from typing import Optional
from .settings import get_settings

settings = get_settings()

# 全局Redis连接
_redis_client: Optional[aioredis.Redis] = None


async def get_redis() -> aioredis.Redis:
    """获取Redis连接"""
    global _redis_client
    if _redis_client is None:
        _redis_client = await aioredis.from_url(
            f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}",
            password=settings.REDIS_PASSWORD if settings.REDIS_PASSWORD else None,
            encoding="utf-8",
            decode_responses=True
        )
        print("✅ Redis连接成功")
    return _redis_client


async def close_redis():
    """关闭Redis连接"""
    global _redis_client
    if _redis_client is not None:
        await _redis_client.close()
        _redis_client = None
        print("✅ Redis连接已关闭")


async def test_redis_connection() -> bool:
    """测试Redis连接"""
    try:
        redis = await get_redis()
        await redis.ping()
        print("✅ Redis连接测试成功")
        return True
    except Exception as e:
        print(f"❌ Redis连接失败: {e}")
        return False

