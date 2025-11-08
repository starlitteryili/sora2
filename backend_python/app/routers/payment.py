"""
支付路由
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from typing import Dict, Optional
from ..services.alipay_service import alipay_service
from ..middlewares.auth import require_auth

router = APIRouter(prefix="/api/payment", tags=["Payment"])


class CreateOrderRequest(BaseModel):
    """创建订单请求"""
    amount: float  # 支付金额（元）
    credits: int  # 充值积分数
    payment_method: str = "alipay"  # 支付方式


class OrderResponse(BaseModel):
    """订单响应"""
    success: bool
    order_no: str
    amount: float
    credits: int
    payment_url: str
    message: Optional[str] = None


@router.post("/create-order", response_model=OrderResponse)
async def create_order(
    request: CreateOrderRequest,
    user_id: int = Depends(require_auth)
):
    """
    创建支付订单
    """
    try:
        print(f"💰 创建支付订单:")
        print(f"   用户ID: {user_id}")
        print(f"   金额: ¥{request.amount}")
        print(f"   积分: {request.credits}")
        
        # 验证金额
        if request.amount <= 0 or request.credits <= 0:
            raise HTTPException(status_code=400, detail="金额或积分必须大于0")
        
        # 创建订单
        result = alipay_service.create_order(
            user_id=user_id,
            amount=request.amount,
            credits=request.credits,
            subject=f"充值{request.credits}积分"
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=500, detail="创建订单失败")
        
        order = result["order"]
        
        print(f"✅ 订单创建成功: {order['order_no']}")
        
        return OrderResponse(
            success=True,
            order_no=order["order_no"],
            amount=order["amount"],
            credits=order["credits"],
            payment_url=result["payment_url"],
            message="订单创建成功"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ 创建订单失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/notify")
async def payment_notify(request: Request):
    """
    支付宝异步通知回调
    """
    try:
        # 获取支付宝POST过来的数据
        form_data = await request.form()
        params = dict(form_data)
        
        print(f"📥 收到支付回调通知:")
        print(f"   参数: {params}")
        
        # 验证签名
        if not alipay_service.verify_payment(params):
            print("❌ 签名验证失败")
            return "fail"
        
        # 获取订单信息
        out_trade_no = params.get("out_trade_no")
        trade_status = params.get("trade_status")
        
        if trade_status == "TRADE_SUCCESS":
            # 支付成功，更新用户积分
            # 这里应该查询订单表获取积分数量，然后给用户加积分
            print(f"✅ 支付成功: {out_trade_no}")
            
            # TODO: 更新订单状态和用户积分
            
        print(f"✅ 通知处理完成")
        return "success"
    
    except Exception as e:
        print(f"❌ 处理支付通知失败: {e}")
        import traceback
        traceback.print_exc()
        return "fail"


@router.get("/query/{order_no}")
async def query_order(
    order_no: str,
    user_id: int = Depends(require_auth)
):
    """
    查询订单状态
    """
    try:
        result = alipay_service.query_order(order_no)
        return {
            "success": True,
            "order": result
        }
    except Exception as e:
        print(f"❌ 查询订单失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# 充值套餐配置
@router.get("/packages")
async def get_payment_packages():
    """
    获取充值套餐列表
    """
    packages = [
        {
            "id": 1,
            "name": "体验套餐",
            "credits": 100,
            "amount": 9.9,
            "original_amount": 19.9,
            "discount": "5折",
            "description": "适合新手体验",
            "popular": False
        },
        {
            "id": 2,
            "name": "基础套餐",
            "credits": 500,
            "amount": 39.9,
            "original_amount": 99.9,
            "discount": "4折",
            "description": "最受欢迎的选择",
            "popular": True
        },
        {
            "id": 3,
            "name": "进阶套餐",
            "credits": 1000,
            "amount": 69.9,
            "original_amount": 199.9,
            "discount": "3.5折",
            "description": "高频用户首选",
            "popular": False
        },
        {
            "id": 4,
            "name": "专业套餐",
            "credits": 3000,
            "amount": 199.9,
            "original_amount": 599.9,
            "discount": "3.3折",
            "description": "专业创作者专属",
            "popular": False
        },
        {
            "id": 5,
            "name": "旗舰套餐",
            "credits": 10000,
            "amount": 599.9,
            "original_amount": 1999.9,
            "discount": "3折",
            "description": "企业级超值套餐",
            "popular": False
        }
    ]
    
    return {
        "success": True,
        "packages": packages
    }
