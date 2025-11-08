"""
视频模型
"""
from typing import Optional, List
from ..config.database import get_db_pool


class VideoModel:
    """视频数据模型"""
    
    @staticmethod
    async def create(
        user_id: int,
        prompt: str,
        reference_image_url: Optional[str] = None,
        aspect_ratio: str = "9:16",
        duration: int = 10,
        size: str = "small"
    ) -> dict:
        """创建视频记录"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO videos (user_id, prompt, reference_image_url, aspect_ratio, duration, size)
                VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING *
                """,
                user_id, prompt, reference_image_url, aspect_ratio, duration, size
            )
            return dict(row)
    
    @staticmethod
    async def find_by_id(video_id: int) -> Optional[dict]:
        """根据ID查找视频"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM videos WHERE id = $1",
                video_id
            )
            return dict(row) if row else None
    
    @staticmethod
    async def update_status(
        video_id: int,
        status: str,
        progress: int,
        video_url: Optional[str] = None,
        oss_url: Optional[str] = None,
        task_id: Optional[str] = None,
        failure_reason: Optional[str] = None,
        error_message: Optional[str] = None
    ) -> None:
        """更新视频状态"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            query = "UPDATE videos SET status = $1, progress = $2"
            params = [status, progress]
            param_count = 2
            
            if video_url is not None:
                param_count += 1
                query += f", video_url = ${param_count}"
                params.append(video_url)
            
            if oss_url is not None:
                param_count += 1
                query += f", oss_url = ${param_count}"
                params.append(oss_url)
            
            if task_id is not None:
                param_count += 1
                query += f", task_id = ${param_count}"
                params.append(task_id)
            
            if failure_reason is not None:
                param_count += 1
                query += f", failure_reason = ${param_count}"
                params.append(failure_reason)
            
            if error_message is not None:
                param_count += 1
                query += f", error_message = ${param_count}"
                params.append(error_message)
            
            param_count += 1
            query += f" WHERE id = ${param_count}"
            params.append(video_id)
            
            await conn.execute(query, *params)
    
    @staticmethod
    async def find_all(page: int = 1, limit: int = 20) -> List[dict]:
        """获取所有公开视频"""
        offset = (page - 1) * limit
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT v.*, u.phone, u.email
                FROM videos v
                LEFT JOIN users u ON v.user_id = u.id
                WHERE v.status = 'succeeded' AND v.is_public = true
                ORDER BY v.created_at DESC
                LIMIT $1 OFFSET $2
                """,
                limit, offset
            )
            return [dict(row) for row in rows]
    
    @staticmethod
    async def find_by_user_id(user_id: int, page: int = 1, limit: int = 20) -> List[dict]:
        """获取用户的视频列表"""
        offset = (page - 1) * limit
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT v1.*
                FROM videos v1
                INNER JOIN (
                    SELECT prompt, MAX(id) as max_id
                    FROM videos
                    WHERE user_id = $1 AND status = 'succeeded'
                    GROUP BY prompt
                ) v2 ON v1.id = v2.max_id
                ORDER BY v1.created_at DESC
                LIMIT $2 OFFSET $3
                """,
                user_id, limit, offset
            )
            return [dict(row) for row in rows]
    
    @staticmethod
    async def delete(video_id: int, user_id: int) -> bool:
        """删除视频"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM videos WHERE id = $1 AND user_id = $2",
                video_id, user_id
            )
            return result.split()[-1] == "1"
    
    @staticmethod
    async def increment_count(video_id: int, field: str, increment: int = 1) -> None:
        """增加或减少计数字段"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            query = f"UPDATE videos SET {field} = {field} + $1 WHERE id = $2"
            await conn.execute(query, increment, video_id)
    
    @staticmethod
    async def publish_to_community(video_ids: List[int], user_id: int) -> int:
        """发布视频到社区"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            result = await conn.execute(
                """
                UPDATE videos
                SET is_public = true
                WHERE id = ANY($1::bigint[]) AND user_id = $2 AND status = 'succeeded'
                """,
                video_ids, user_id
            )
            return int(result.split()[-1])
    
    @staticmethod
    async def unpublish_from_community(video_ids: List[int], user_id: int) -> int:
        """从社区取消发布"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            result = await conn.execute(
                """
                UPDATE videos
                SET is_public = false
                WHERE id = ANY($1::bigint[]) AND user_id = $2
                """,
                video_ids, user_id
            )
            return int(result.split()[-1])

