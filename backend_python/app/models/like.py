"""
点赞模型
"""
from ..config.database import get_db_pool


class LikeModel:
    """点赞数据模型"""
    
    @staticmethod
    async def toggle(user_id: int, video_id: int) -> bool:
        """切换点赞状态，返回是否点赞"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            # 检查是否已点赞
            row = await conn.fetchrow(
                "SELECT id FROM likes WHERE user_id = $1 AND video_id = $2",
                user_id, video_id
            )
            
            if row:
                # 取消点赞
                await conn.execute(
                    "DELETE FROM likes WHERE user_id = $1 AND video_id = $2",
                    user_id, video_id
                )
                return False
            else:
                # 添加点赞
                await conn.execute(
                    """
                    INSERT INTO likes (user_id, video_id)
                    VALUES ($1, $2)
                    ON CONFLICT (user_id, video_id) DO NOTHING
                    """,
                    user_id, video_id
                )
                return True
    
    @staticmethod
    async def is_liked_by_user(user_id: int, video_id: int) -> bool:
        """检查用户是否已点赞"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT id FROM likes WHERE user_id = $1 AND video_id = $2",
                user_id, video_id
            )
            return row is not None

