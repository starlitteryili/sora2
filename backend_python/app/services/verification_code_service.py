"""
验证码服务（支持Redis和数据库存储）
"""
import random
from typing import Optional
from ..config.redis import get_redis
from ..config.settings import get_settings
from ..models.verification_code import VerificationCodeModel

settings = get_settings()


class VerificationCodeService:
    """验证码服务类"""
    
    @staticmethod
    def generate_code() -> str:
        """生成6位随机验证码"""
        return str(random.randint(100000, 999999))
    
    @staticmethod
    async def save_code(email: str, code: str) -> None:
        """保存验证码"""
        if settings.VERIFICATION_CODE_STORAGE == "redis":
            # 使用Redis存储
            redis = await get_redis()
            key = f"verify_code:{email}"
            await redis.setex(key, settings.VERIFICATION_CODE_EXPIRE, code)
            print(f"✅ 验证码已存储到Redis: {email} -> {code}")
        else:
            # 使用数据库存储
            await VerificationCodeModel.create(email, code)
            print(f"✅ 验证码已存储到数据库: {email} -> {code}")
    
    @staticmethod
    async def verify_code(email: str, code: str) -> bool:
        """验证验证码"""
        if settings.VERIFICATION_CODE_STORAGE == "redis":
            # 从Redis验证
            redis = await get_redis()
            key = f"verify_code:{email}"
            stored_code = await redis.get(key)
            
            if stored_code and stored_code == code:
                # 验证成功，删除验证码
                await redis.delete(key)
                print(f"✅ 验证码验证成功: {email}")
                return True
            
            print(f"❌ 验证码验证失败: {email}")
            return False
        else:
            # 从数据库验证
            is_valid = await VerificationCodeModel.verify(email, code)
            if is_valid:
                print(f"✅ 验证码验证成功: {email}")
            else:
                print(f"❌ 验证码验证失败: {email}")
            return is_valid
    
    @staticmethod
    async def get_remaining_time(email: str) -> Optional[int]:
        """获取验证码剩余有效时间（秒）"""
        if settings.VERIFICATION_CODE_STORAGE == "redis":
            redis = await get_redis()
            key = f"verify_code:{email}"
            ttl = await redis.ttl(key)
            return ttl if ttl > 0 else None
        return None


# 创建全局实例
verification_code_service = VerificationCodeService()

