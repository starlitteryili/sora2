"""
视频模板模型
"""
from typing import Optional, List
from ..config.database import get_db_pool


class TemplateModel:
    """视频模板数据模型"""
    
    @staticmethod
    async def find_all(category: str = None, page: int = 1, limit: int = 20) -> List[dict]:
        """获取模板列表"""
        offset = (page - 1) * limit
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            if category:
                rows = await conn.fetch(
                    """
                    SELECT * FROM video_templates
                    WHERE category = $1
                    ORDER BY is_featured DESC, usage_count DESC, created_at DESC
                    LIMIT $2 OFFSET $3
                    """,
                    category, limit, offset
                )
            else:
                rows = await conn.fetch(
                    """
                    SELECT * FROM video_templates
                    ORDER BY is_featured DESC, usage_count DESC, created_at DESC
                    LIMIT $1 OFFSET $2
                    """,
                    limit, offset
                )
            return [dict(row) for row in rows]
    
    @staticmethod
    async def find_by_id(template_id: int) -> Optional[dict]:
        """根据ID查找模板"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM video_templates WHERE id = $1",
                template_id
            )
            return dict(row) if row else None
    
    @staticmethod
    async def get_variables(template_id: int) -> List[dict]:
        """获取模板的变量配置"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM template_variables
                WHERE template_id = $1
                ORDER BY display_order
                """,
                template_id
            )
            return [dict(row) for row in rows]
    
    @staticmethod
    async def increment_usage(template_id: int) -> None:
        """增加模板使用次数"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                "UPDATE video_templates SET usage_count = usage_count + 1 WHERE id = $1",
                template_id
            )
    
    @staticmethod
    async def get_featured_templates(limit: int = 10) -> List[dict]:
        """获取推荐模板"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM video_templates
                WHERE is_featured = TRUE
                ORDER BY usage_count DESC
                LIMIT $1
                """,
                limit
            )
            return [dict(row) for row in rows]
    
    @staticmethod
    async def search_templates(keyword: str, limit: int = 20) -> List[dict]:
        """搜索模板"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM video_templates
                WHERE name ILIKE $1 OR description ILIKE $1 OR $2 = ANY(tags)
                ORDER BY is_featured DESC, usage_count DESC
                LIMIT $3
                """,
                f"%{keyword}%", keyword, limit
            )
            return [dict(row) for row in rows]


class InspirationPostModel:
    """灵感广场作品模型"""
    
    @staticmethod
    async def create(
        video_id: int,
        title: str,
        description: str,
        final_prompt: str,
        prompt_analysis: str = None
    ) -> dict:
        """创建灵感广场作品"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO inspiration_posts (video_id, title, description, final_prompt, prompt_analysis)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING *
                """,
                video_id, title, description, final_prompt, prompt_analysis
            )
            return dict(row)
    
    @staticmethod
    async def find_all(page: int = 1, limit: int = 20, approved_only: bool = True) -> List[dict]:
        """获取灵感广场作品列表"""
        offset = (page - 1) * limit
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            if approved_only:
                rows = await conn.fetch(
                    """
                    SELECT ip.*, v.*
                    FROM inspiration_posts ip
                    INNER JOIN videos v ON ip.video_id = v.id
                    WHERE ip.is_approved = TRUE
                    ORDER BY ip.featured_order DESC, ip.view_count DESC, ip.created_at DESC
                    LIMIT $1 OFFSET $2
                    """,
                    limit, offset
                )
            else:
                rows = await conn.fetch(
                    """
                    SELECT ip.*, v.*
                    FROM inspiration_posts ip
                    INNER JOIN videos v ON ip.video_id = v.id
                    ORDER BY ip.created_at DESC
                    LIMIT $1 OFFSET $2
                    """,
                    limit, offset
                )
            return [dict(row) for row in rows]
    
    @staticmethod
    async def find_by_id(post_id: int) -> Optional[dict]:
        """根据ID查找灵感广场作品"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT ip.*, v.*
                FROM inspiration_posts ip
                INNER JOIN videos v ON ip.video_id = v.id
                WHERE ip.id = $1
                """,
                post_id
            )
            return dict(row) if row else None
    
    @staticmethod
    async def increment_view(post_id: int) -> None:
        """增加浏览量"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                "UPDATE inspiration_posts SET view_count = view_count + 1 WHERE id = $1",
                post_id
            )
    
    @staticmethod
    async def increment_share(post_id: int) -> None:
        """增加分享量"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                "UPDATE inspiration_posts SET share_count = share_count + 1 WHERE id = $1",
                post_id
            )


class MarketingAngleModel:
    """营销角度模型"""
    
    @staticmethod
    async def find_by_category(category: str, limit: int = 5) -> List[dict]:
        """根据类别获取营销角度"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM marketing_angles
                WHERE category = $1
                ORDER BY id
                LIMIT $2
                """,
                category, limit
            )
            return [dict(row) for row in rows]
    
    @staticmethod
    async def get_all_categories() -> List[str]:
        """获取所有类别"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT DISTINCT category FROM marketing_angles ORDER BY category"
            )
            return [row['category'] for row in rows]

