"""
验证器工具函数
"""
import re


def is_valid_email(email: str) -> bool:
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def is_valid_phone(phone: str) -> bool:
    """验证手机号格式"""
    pattern = r'^1[3-9]\d{9}$'
    return bool(re.match(pattern, phone))


def is_valid_code(code: str) -> bool:
    """验证验证码格式（6位数字）"""
    return bool(re.match(r'^\d{6}$', code))


def is_valid_prompt(prompt: str) -> bool:
    """验证提示词"""
    if not prompt or not isinstance(prompt, str):
        return False
    
    prompt = prompt.strip()
    return len(prompt) >= 5 and len(prompt) <= 2000

