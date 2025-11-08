"""
支付订单模型
"""
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from ..config.database import get_db_pool


class PaymentOrderModel:
    """支付订单数据模型"""
    
    @staticmethod
    async def create(
        user_id: int,
        order_no: str,
        amount: Decimal,
        credits_amount: int,
        payment_method: str = 'alipay'
    ) -> dict:
        """创建支付订单"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO payment_orders (user_id, order_no, amount, credits_amount, payment_method)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING *
                """,
                user_id, order_no, amount, credits_amount, payment_method
            )
            return dict(row)
    
    @staticmethod
    async def find_by_order_no(order_no: str) -> Optional[dict]:
        """根据订单号查找订单"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM payment_orders WHERE order_no = $1",
                order_no
            )
            return dict(row) if row else None
    
    @staticmethod
    async def find_by_trade_no(trade_no: str) -> Optional[dict]:
        """根据支付宝交易号查找订单"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM payment_orders WHERE trade_no = $1",
                trade_no
            )
            return dict(row) if row else None
    
    @staticmethod
    async def update_paid(
        order_no: str,
        trade_no: str,
        callback_data: str
    ) -> None:
        """更新订单为已支付"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE payment_orders
                SET status = 'paid',
                    trade_no = $1,
                    paid_at = $2,
                    callback_data = $3
                WHERE order_no = $4
                """,
                trade_no, datetime.utcnow(), callback_data, order_no
            )
    
    @staticmethod
    async def update_status(order_no: str, status: str) -> None:
        """更新订单状态"""
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                "UPDATE payment_orders SET status = $1 WHERE order_no = $2",
                status, order_no
            )
    
    @staticmethod
    async def find_by_user_id(user_id: int, page: int = 1, limit: int = 20) -> List[dict]:
        """获取用户的支付订单列表"""
        offset = (page - 1) * limit
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM payment_orders
                WHERE user_id = $1
                ORDER BY created_at DESC
                LIMIT $2 OFFSET $3
                """,
                user_id, limit, offset
            )
            return [dict(row) for row in rows]

