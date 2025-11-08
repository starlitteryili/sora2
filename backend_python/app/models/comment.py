"""
评论模型
"""
from typing import Optional, List
from ..config.database import get_db_pool


class CommentModel:
    """评论数据模型"""
    
    @staticmethod
    async def create(user_id: int, video_id: int, content: str) -> dict:
        """创建评论"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO comments (user_id, video_id, content)
                VALUES ($1, $2, $3)
                RETURNING *
                """,
                user_id, video_id, content
            )
            return dict(row)
    
    @staticmethod
    async def find_by_id(comment_id: int) -> Optional[dict]:
        """根据ID查找评论"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM comments WHERE id = $1",
                comment_id
            )
            return dict(row) if row else None
    
    @staticmethod
    async def find_by_video_id(video_id: int, page: int = 1, limit: int = 20) -> List[dict]:
        """获取视频的评论列表"""
        offset = (page - 1) * limit
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT c.*, u.email, u.phone
                FROM comments c
                LEFT JOIN users u ON c.user_id = u.id
                WHERE c.video_id = $1
                ORDER BY c.created_at DESC
                LIMIT $2 OFFSET $3
                """,
                video_id, limit, offset
            )
            return [dict(row) for row in rows]
    
    @staticmethod
    async def delete(comment_id: int, user_id: int) -> bool:
        """删除评论"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM comments WHERE id = $1 AND user_id = $2",
                comment_id, user_id
            )
            return result.split()[-1] == "1"

