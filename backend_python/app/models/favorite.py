"""
收藏模型
"""
from typing import List
from ..config.database import get_db_pool


class FavoriteModel:
    """收藏数据模型"""
    
    @staticmethod
    async def toggle(user_id: int, video_id: int) -> bool:
        """切换收藏状态，返回是否收藏"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            # 检查是否已收藏
            row = await conn.fetchrow(
                "SELECT id FROM favorites WHERE user_id = $1 AND video_id = $2",
                user_id, video_id
            )
            
            if row:
                # 取消收藏
                await conn.execute(
                    "DELETE FROM favorites WHERE user_id = $1 AND video_id = $2",
                    user_id, video_id
                )
                return False
            else:
                # 添加收藏
                await conn.execute(
                    """
                    INSERT INTO favorites (user_id, video_id)
                    VALUES ($1, $2)
                    ON CONFLICT (user_id, video_id) DO NOTHING
                    """,
                    user_id, video_id
                )
                return True
    
    @staticmethod
    async def is_favorited_by_user(user_id: int, video_id: int) -> bool:
        """检查用户是否已收藏"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT id FROM favorites WHERE user_id = $1 AND video_id = $2",
                user_id, video_id
            )
            return row is not None
    
    @staticmethod
    async def find_by_user_id(user_id: int, page: int = 1, limit: int = 20) -> List[dict]:
        """获取用户收藏的视频列表"""
        offset = (page - 1) * limit
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT v.*, u.phone, u.email
                FROM favorites f
                INNER JOIN videos v ON f.video_id = v.id
                LEFT JOIN users u ON v.user_id = u.id
                WHERE f.user_id = $1
                ORDER BY f.created_at DESC
                LIMIT $2 OFFSET $3
                """,
                user_id, limit, offset
            )
            return [dict(row) for row in rows]

