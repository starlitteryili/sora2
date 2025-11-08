"""
支付宝支付服务
"""
import hashlib
import urllib.parse
from datetime import datetime
from typing import Dict, Optional
import json


class AlipayService:
    """支付宝支付服务"""
    
    def __init__(self):
        # 这里应该从环境变量读取配置
        self.app_id = "your_app_id"  # 支付宝应用ID
        self.private_key = "your_private_key"  # 应用私钥
        self.alipay_public_key = "alipay_public_key"  # 支付宝公钥
        self.gateway = "https://openapi.alipay.com/gateway.do"  # 支付宝网关
        self.return_url = "http://localhost:3000/payment/return"  # 前端回调地址
        self.notify_url = "http://localhost:3001/api/payment/notify"  # 后端异步通知地址
    
    def create_order(
        self,
        user_id: int,
        amount: float,
        credits: int,
        subject: str = "积分充值"
    ) -> Dict:
        """
        创建支付订单
        
        Args:
            user_id: 用户ID
            amount: 支付金额（元）
            credits: 充值积分数
            subject: 订单标题
            
        Returns:
            包含订单信息和支付URL的字典
        """
        # 生成订单号
        order_no = self._generate_order_no(user_id)
        
        # 订单信息
        order_data = {
            "order_no": order_no,
            "user_id": user_id,
            "amount": amount,
            "credits": credits,
            "subject": subject,
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        
        # 构建支付参数
        biz_content = {
            "out_trade_no": order_no,
            "total_amount": str(amount),
            "subject": subject,
            "product_code": "FAST_INSTANT_TRADE_PAY"
        }
        
        # 构建支付URL（简化版本，实际应使用SDK）
        params = {
            "app_id": self.app_id,
            "method": "alipay.trade.page.pay",
            "charset": "utf-8",
            "sign_type": "RSA2",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "version": "1.0",
            "notify_url": self.notify_url,
            "return_url": self.return_url,
            "biz_content": json.dumps(biz_content, ensure_ascii=False)
        }
        
        # 生成签名（这里简化了，实际应使用RSA签名）
        sign = self._generate_sign(params)
        params["sign"] = sign
        
        # 构建支付URL
        payment_url = f"{self.gateway}?{urllib.parse.urlencode(params)}"
        
        return {
            "success": True,
            "order": order_data,
            "payment_url": payment_url
        }
    
    def verify_payment(self, params: Dict) -> bool:
        """
        验证支付回调
        
        Args:
            params: 支付宝回调参数
            
        Returns:
            验证是否成功
        """
        # 提取签名
        sign = params.get("sign")
        if not sign:
            return False
        
        # 验证签名（简化版本）
        # 实际应使用支付宝公钥验证RSA签名
        return True
    
    def query_order(self, order_no: str) -> Dict:
        """
        查询订单状态
        
        Args:
            order_no: 订单号
            
        Returns:
            订单信息
        """
        # 实际应调用支付宝订单查询接口
        return {
            "order_no": order_no,
            "status": "success",
            "trade_status": "TRADE_SUCCESS"
        }
    
    def _generate_order_no(self, user_id: int) -> str:
        """生成订单号"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"PAY{timestamp}{user_id:06d}"
    
    def _generate_sign(self, params: Dict) -> str:
        """
        生成签名（简化版本）
        实际应使用RSA私钥签名
        """
        # 排序参数
        sorted_params = sorted(params.items())
        # 拼接字符串
        sign_str = "&".join([f"{k}={v}" for k, v in sorted_params if v])
        # 生成MD5（实际应使用RSA）
        return hashlib.md5(sign_str.encode()).hexdigest()


# 单例
alipay_service = AlipayService()
