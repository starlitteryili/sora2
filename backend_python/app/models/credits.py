"""
积分模型
"""
from typing import Optional, List, Dict
from ..config.database import get_db_pool


class CreditsModel:
    """积分数据模型"""
    
    @staticmethod
    async def get_balance(user_id: int) -> int:
        """获取用户积分余额"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT credits FROM users WHERE id = $1",
                user_id
            )
            return row['credits'] if row else 0
    
    @staticmethod
    async def add_credits(
        user_id: int,
        amount: int,
        description: str,
        transaction_type: str = "reward",
        payment_order_id: Optional[str] = None,
        payment_method: Optional[str] = None
    ) -> Dict[str, int]:
        """增加积分"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            async with conn.transaction():
                # 更新用户积分
                await conn.execute(
                    "UPDATE users SET credits = credits + $1 WHERE id = $2",
                    amount, user_id
                )
                
                # 获取新余额
                row = await conn.fetchrow(
                    "SELECT credits FROM users WHERE id = $1",
                    user_id
                )
                new_balance = row['credits']
                
                # 记录交易
                transaction_row = await conn.fetchrow(
                    """
                    INSERT INTO credits 
                    (user_id, type, amount, balance_after, description, order_id)
                    VALUES ($1, $2, $3, $4, $5, $6)
                    RETURNING id
                    """,
                    user_id, transaction_type, amount, new_balance, description, payment_order_id
                )
                
                print(f"💰 用户 {user_id} 积分增加: +{amount}，新余额: {new_balance}")
                
                return {
                    "newBalance": new_balance,
                    "transactionId": transaction_row['id']
                }
    
    @staticmethod
    async def deduct_credits(
        user_id: int,
        amount: int,
        description: str,
        video_id: Optional[int] = None
    ) -> Dict[str, int]:
        """扣除积分"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            async with conn.transaction():
                # 检查余额是否足够
                row = await conn.fetchrow(
                    "SELECT credits FROM users WHERE id = $1",
                    user_id
                )
                current_balance = row['credits'] if row else 0
                
                if current_balance < amount:
                    raise Exception("积分余额不足")
                
                # 扣除积分
                await conn.execute(
                    "UPDATE users SET credits = credits - $1 WHERE id = $2",
                    amount, user_id
                )
                
                new_balance = current_balance - amount
                
                # 记录交易（amount为负数）
                transaction_row = await conn.fetchrow(
                    """
                    INSERT INTO credits
                    (user_id, type, amount, balance_after, description, video_id)
                    VALUES ($1, 'consume', $2, $3, $4, $5)
                    RETURNING id
                    """,
                    user_id, -amount, new_balance, description, video_id
                )
                
                print(f"💸 用户 {user_id} 积分扣除: -{amount}，新余额: {new_balance}")
                
                return {
                    "newBalance": new_balance,
                    "transactionId": transaction_row['id']
                }
    
    @staticmethod
    async def get_transactions(user_id: int, page: int = 1, limit: int = 20) -> List[dict]:
        """获取交易记录"""
        offset = (page - 1) * limit
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM credits
                WHERE user_id = $1
                ORDER BY created_at DESC
                LIMIT $2 OFFSET $3
                """,
                user_id, limit, offset
            )
            return [dict(row) for row in rows]
    
    @staticmethod
    async def has_enough_credits(user_id: int, required_amount: int) -> bool:
        """检查用户是否有足够积分"""
        balance = await CreditsModel.get_balance(user_id)
        return balance >= required_amount

