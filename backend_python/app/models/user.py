"""
用户模型
"""
from typing import Optional
from datetime import datetime
from ..config.database import get_db_pool
import bcrypt


class UserModel:
    """用户数据模型"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """加密密码"""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """验证密码"""
        try:
            return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
        except:
            return False
    
    @staticmethod
    async def find_by_email(email: str) -> Optional[dict]:
        """根据邮箱查找用户"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM users WHERE email = $1",
                email
            )
            return dict(row) if row else None
    
    @staticmethod
    async def find_by_phone(phone: str) -> Optional[dict]:
        """根据手机号查找用户"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM users WHERE phone = $1",
                phone
            )
            return dict(row) if row else None
    
    @staticmethod
    async def create(
        email: str, 
        phone: Optional[str] = None, 
        password: Optional[str] = None,
        username: Optional[str] = None
    ) -> dict:
        """创建新用户"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            # 如果提供了密码，则加密
            hashed_password = UserModel.hash_password(password) if password else None
            
            row = await conn.fetchrow(
                """
                INSERT INTO users (email, phone, password_hash, username, credits)
                VALUES ($1, $2, $3, $4, 100)
                RETURNING *
                """,
                email, phone, hashed_password, username or email.split('@')[0]
            )
            return dict(row)
    
    @staticmethod
    async def find_by_id(user_id: int) -> Optional[dict]:
        """根据ID查找用户"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM users WHERE id = $1",
                user_id
            )
            return dict(row) if row else None
    
    @staticmethod
    async def update_credits(user_id: int, credits: int) -> None:
        """更新用户积分"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                "UPDATE users SET credits = $1 WHERE id = $2",
                credits, user_id
            )
    
    @staticmethod
    async def get_free_quota(user_id: int) -> int:
        """获取免费额度"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT free_quota FROM users WHERE id = $1",
                user_id
            )
            return row['free_quota'] if row else 0
    
    @staticmethod
    async def decrease_free_quota(user_id: int) -> bool:
        """减少免费额度"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            result = await conn.execute(
                """
                UPDATE users 
                SET free_quota = free_quota - 1 
                WHERE id = $1 AND free_quota > 0
                """,
                user_id
            )
            return result.split()[-1] == "1"
    
    @staticmethod
    async def record_free_quota_usage(user_id: int, video_id: int) -> None:
        """记录免费额度使用"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO free_quota_usage (user_id, video_id)
                VALUES ($1, $2)
                """,
                user_id, video_id
            )
    
    @staticmethod
    async def update_password(user_id: int, new_password: str) -> None:
        """更新用户密码"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            hashed_password = UserModel.hash_password(new_password)
            await conn.execute(
                "UPDATE users SET password_hash = $1 WHERE id = $2",
                hashed_password, user_id
            )

