"""
应用配置
"""
from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra='ignore'  # 忽略额外字段
    )
    
    # 服务器配置
    PORT: int = 3001
    SERVER_PUBLIC_URL: str = "https://lumiart.cloud"
    NODE_ENV: str = "production"
    
    # 数据库配置
    DB_TYPE: Optional[str] = "postgres"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_USER: str = "postgres"
    DB_PASSWORD: str
    DB_NAME: str = "postgres"
    
    # JWT配置
    JWT_SECRET: str
    JWT_EXPIRES_IN: str = "7d"
    JWT_ALGORITHM: str = "HS256"
    
    # SMTP邮件配置
    SMTP_HOST: Optional[str] = "smtp.qq.com"
    SMTP_PORT: Optional[int] = 587
    SMTP_SECURE: Optional[str] = "false"
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAIL_FROM: Optional[str] = None  # 发件人邮箱，默认使用SMTP_USER
    
    # Sora API配置
    SORA_API_HOST: str = "https://grsai.dakka.com.cn"
    SORA_API_KEY: Optional[str] = None
    
    # AI优化服务配置
    INTERNLM_API_KEY: Optional[str] = None
    INTERNLM_API_BASE: Optional[str] = None
    MODELSCOPE_API_KEY: Optional[str] = None
    MODELSCOPE_API_BASE: Optional[str] = None
    
    # Qwen VL 多模态模型配置（用于提示词生成）
    QWEN_API_KEY: str = "ms-c10fd4ae-04d1-4aef-8a3e-c3c334f36cfc"  # ModelScope Token
    QWEN_API_BASE: str = "https://api-inference.modelscope.cn/v1"
    QWEN_MODEL: str = "Qwen/Qwen3-VL-235B-A22B-Instruct"
    
    # 阿里云配置（已废弃，但保留兼容）
    ALIYUN_ACCESS_KEY_ID: Optional[str] = None
    ALIYUN_ACCESS_KEY_SECRET: Optional[str] = None
    ALIYUN_OSS_BUCKET: Optional[str] = None
    ALIYUN_OSS_REGION: str = "oss-cn-hangzhou"
    ALIYUN_SMS_SIGN_NAME: Optional[str] = None
    
    # Redis配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0
    
    # 缓存配置
    CACHE_ENABLED: bool = True
    CACHE_TTL: int = 3600  # 1小时
    
    # 验证码配置
    VERIFICATION_CODE_EXPIRE: int = 300  # 5分钟
    VERIFICATION_CODE_STORAGE: str = "redis"  # redis 或 database
    
    # 文件上传配置
    UPLOAD_DIR: str = "/var/www/lumiart/uploads"
    MAX_FILE_SIZE: int = 104857600  # 100MB
    UPLOAD_URL_PREFIX: str = "https://lumiart.cloud/uploads"  # 上传文件的公开访问URL前缀
    
    # CORS配置
    CORS_ORIGINS: Optional[str] = '["https://lumiart.cloud", "http://localhost:3000"]'
    
    # 支付宝配置
    ALIPAY_APP_ID: Optional[str] = None
    ALIPAY_APP_PRIVATE_KEY: Optional[str] = None
    ALIPAY_PUBLIC_KEY: Optional[str] = None
    ALIPAY_GATEWAY_URL: str = "https://openapi.alipay.com/gateway.do"  # 正式环境


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()
