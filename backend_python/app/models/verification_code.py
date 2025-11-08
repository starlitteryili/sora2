"""
验证码模型
"""
from datetime import datetime, timedelta
from typing import Optional
from ..config.database import get_db_pool


class VerificationCodeModel:
    """验证码数据模型"""
    
    @staticmethod
    async def create(email: str, code: str, phone: Optional[str] = None) -> None:
        """创建验证码"""
        expires_at = datetime.utcnow() + timedelta(minutes=5)
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO verification_codes (email, phone, code, expires_at)
                VALUES ($1, $2, $3, $4)
                """,
                email, phone, code, expires_at
            )
    
    @staticmethod
    async def verify(email: str, code: str) -> bool:
        """验证验证码"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT * FROM verification_codes
                WHERE email = $1 AND code = $2 AND expires_at > $3
                ORDER BY created_at DESC
                LIMIT 1
                """,
                email, code, datetime.utcnow()
            )
            
            if row:
                # 删除已使用的验证码
                await conn.execute(
                    "DELETE FROM verification_codes WHERE id = $1",
                    row['id']
                )
                return True
            
            return False
    
    @staticmethod
    async def clean_expired() -> None:
        """清理过期验证码"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM verification_codes WHERE expires_at < $1",
                datetime.utcnow()
            )

