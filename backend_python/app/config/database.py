"""
数据库配置
"""
import asyncpg
from typing import Optional
from .settings import get_settings

settings = get_settings()

# 数据库Schema
DB_SCHEMA = "lumiart"

# 全局数据库连接池
_pool: Optional[asyncpg.Pool] = None


async def get_db_pool() -> asyncpg.Pool:
    """获取数据库连接池"""
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            database=settings.DB_NAME,
            min_size=5,
            max_size=20,
            command_timeout=60,
            # 设置默认schema
            server_settings={'search_path': f'{DB_SCHEMA}, public'}
        )
    return _pool


async def close_db_pool():
    """关闭数据库连接池"""
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


async def test_database_connection() -> bool:
    """测试数据库连接"""
    try:
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.fetchval("SELECT 1")
        print("✅ 数据库连接成功")
        return True
    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        return False

