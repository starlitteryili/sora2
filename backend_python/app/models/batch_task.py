"""
批量任务模型
"""
from typing import Optional, List, Dict
from datetime import datetime, timedelta
from ..config.database import get_db_pool


class BatchTaskModel:
    """批量任务数据模型"""
    
    @staticmethod
    async def create(
        user_id: int,
        task_name: str,
        mode: str,
        total_count: int,
        credits_consumed: int,
        aspect_ratio: str = "9:16",
        duration: int = 15
    ) -> dict:
        """创建批量任务"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO batch_tasks (user_id, task_name, mode, total_count, credits_consumed, aspect_ratio, duration)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
                RETURNING *
                """,
                user_id, task_name, mode, total_count, credits_consumed, aspect_ratio, duration
            )
            return dict(row)
    
    @staticmethod
    async def find_by_id(task_id: int) -> Optional[dict]:
        """根据ID查找批量任务"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM batch_tasks WHERE id = $1",
                task_id
            )
            return dict(row) if row else None
    
    @staticmethod
    async def find_by_user_id(user_id: int, page: int = 1, limit: int = 20) -> List[dict]:
        """获取用户的批量任务列表"""
        offset = (page - 1) * limit
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM batch_tasks
                WHERE user_id = $1
                ORDER BY created_at DESC
                LIMIT $2 OFFSET $3
                """,
                user_id, limit, offset
            )
            return [dict(row) for row in rows]
    
    @staticmethod
    async def update_status(
        task_id: int,
        status: str,
        progress: int = None,
        completed_count: int = None,
        failed_count: int = None
    ) -> None:
        """更新批量任务状态"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            query = "UPDATE batch_tasks SET status = $1"
            params = [status]
            param_count = 1
            
            if progress is not None:
                param_count += 1
                query += f", progress = ${param_count}"
                params.append(progress)
            
            if completed_count is not None:
                param_count += 1
                query += f", completed_count = ${param_count}"
                params.append(completed_count)
            
            if failed_count is not None:
                param_count += 1
                query += f", failed_count = ${param_count}"
                params.append(failed_count)
            
            if status == 'completed':
                param_count += 1
                query += f", completed_at = ${param_count}"
                params.append(datetime.utcnow())
                
                # 设置1小时后过期
                param_count += 1
                query += f", expires_at = ${param_count}"
                params.append(datetime.utcnow() + timedelta(hours=1))
            
            param_count += 1
            query += f" WHERE id = ${param_count}"
            params.append(task_id)
            
            await conn.execute(query, *params)
    
    @staticmethod
    async def increment_completed(task_id: int) -> None:
        """增加完成数"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE batch_tasks
                SET completed_count = completed_count + 1,
                    progress = LEAST(100, (completed_count + 1) * 100 / total_count)
                WHERE id = $1
                """,
                task_id
            )
    
    @staticmethod
    async def increment_failed(task_id: int) -> None:
        """增加失败数"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                "UPDATE batch_tasks SET failed_count = failed_count + 1 WHERE id = $1",
                task_id
            )
    
    @staticmethod
    async def find_expired() -> List[dict]:
        """查找已过期的任务"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM batch_tasks
                WHERE expires_at IS NOT NULL
                  AND expires_at < $1
                  AND status != 'expired'
                """,
                datetime.utcnow()
            )
            return [dict(row) for row in rows]
    
    @staticmethod
    async def mark_as_expired(task_id: int) -> None:
        """标记任务为已过期"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                "UPDATE batch_tasks SET status = 'expired' WHERE id = $1",
                task_id
            )
    
    @staticmethod
    async def get_videos_by_task_id(task_id: int) -> List[dict]:
        """获取批量任务的所有视频"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM videos
                WHERE batch_task_id = $1
                ORDER BY batch_index
                """,
                task_id
            )
            return [dict(row) for row in rows]


class BatchTaskItemModel:
    """批量任务项数据模型"""
    
    @staticmethod
    async def create_batch(items: List[Dict]) -> List[dict]:
        """批量创建任务项"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = []
            for item in items:
                row = await conn.fetchrow(
                    """
                    INSERT INTO batch_task_items (batch_task_id, item_index, prompt, image_url, marketing_angle)
                    VALUES ($1, $2, $3, $4, $5)
                    RETURNING *
                    """,
                    item['batch_task_id'],
                    item['item_index'],
                    item.get('prompt'),
                    item.get('image_url'),
                    item.get('marketing_angle')
                )
                rows.append(dict(row))
            return rows
    
    @staticmethod
    async def find_by_batch_task_id(batch_task_id: int) -> List[dict]:
        """获取批量任务的所有项"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM batch_task_items
                WHERE batch_task_id = $1
                ORDER BY item_index
                """,
                batch_task_id
            )
            return [dict(row) for row in rows]
    
    @staticmethod
    async def update_status(
        item_id: int,
        status: str,
        video_id: int = None,
        error_message: str = None
    ) -> None:
        """更新任务项状态"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            query = "UPDATE batch_task_items SET status = $1"
            params = [status]
            param_count = 1
            
            if video_id is not None:
                param_count += 1
                query += f", video_id = ${param_count}"
                params.append(video_id)
            
            if error_message is not None:
                param_count += 1
                query += f", error_message = ${param_count}"
                params.append(error_message)
            
            param_count += 1
            query += f" WHERE id = ${param_count}"
            params.append(item_id)
            
            await conn.execute(query, *params)

