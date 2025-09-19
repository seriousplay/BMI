"""
安全相关工具函数
Security Utilities
"""

from passlib.context import CryptContext
from typing import Optional, Any, Union
import secrets
import hashlib
import hmac

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """获取密码哈希"""
    return pwd_context.hash(password)


def generate_random_string(length: int = 32) -> str:
    """生成随机字符串"""
    return secrets.token_urlsafe(length)


def generate_verification_code(length: int = 6) -> str:
    """生成验证码"""
    return ''.join(secrets.choice('0123456789') for _ in range(length))


def create_signature(data: str, secret: str) -> str:
    """创建HMAC签名"""
    return hmac.new(
        secret.encode('utf-8'),
        data.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()


def verify_signature(data: str, signature: str, secret: str) -> bool:
    """验证HMAC签名"""
    expected_signature = create_signature(data, secret)
    return hmac.compare_digest(signature, expected_signature)


def mask_sensitive_data(data: str, mask_char: str = "*", visible_chars: int = 4) -> str:
    """遮掩敏感数据"""
    if len(data) <= visible_chars:
        return mask_char * len(data)
    
    return data[:visible_chars//2] + mask_char * (len(data) - visible_chars) + data[-visible_chars//2:]


def sanitize_filename(filename: str) -> str:
    """清理文件名，移除危险字符"""
    import re
    # 移除路径分隔符和其他危险字符
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    # 移除控制字符
    filename = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', filename)
    # 限制长度
    if len(filename) > 255:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        filename = name[:255-len(ext)-1] + '.' + ext if ext else name[:255]
    
    return filename.strip()


class PasswordValidator:
    """密码强度验证器"""
    
    @staticmethod
    def validate_password_strength(password: str) -> dict:
        """验证密码强度"""
        errors = []
        
        if len(password) < 8:
            errors.append("密码长度至少8位")
        
        if not any(c.isupper() for c in password):
            errors.append("密码需包含大写字母")
        
        if not any(c.islower() for c in password):
            errors.append("密码需包含小写字母")
        
        if not any(c.isdigit() for c in password):
            errors.append("密码需包含数字")
        
        special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        if not any(c in special_chars for c in password):
            errors.append("密码需包含特殊字符")
        
        # 检查常见弱密码
        weak_passwords = [
            "12345678", "password", "123456789", "qwerty123",
            "abc123456", "password123", "admin123", "user123"
        ]
        if password.lower() in weak_passwords:
            errors.append("密码过于简单，请使用更复杂的密码")
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors,
            "strength": "strong" if len(errors) == 0 else "weak"
        }


class InputSanitizer:
    """输入数据清理器"""
    
    @staticmethod
    def sanitize_html(text: str) -> str:
        """清理HTML标签"""
        import re
        # 移除HTML标签
        clean_text = re.sub(r'<[^>]+>', '', text)
        # 解码HTML实体
        import html
        clean_text = html.unescape(clean_text)
        return clean_text.strip()
    
    @staticmethod
    def sanitize_sql_input(text: str) -> str:
        """清理SQL注入风险字符"""
        # 这是基础清理，实际应使用参数化查询
        dangerous_chars = ["'", '"', ';', '--', '/*', '*/', 'xp_', 'sp_']
        for char in dangerous_chars:
            text = text.replace(char, '')
        return text.strip()
    
    @staticmethod
    def sanitize_user_input(text: str, max_length: int = 1000) -> str:
        """通用用户输入清理"""
        if not text:
            return ""
        
        # 限制长度
        text = text[:max_length]
        
        # 移除控制字符（保留换行和制表符）
        import re
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        
        # 清理HTML
        text = InputSanitizer.sanitize_html(text)
        
        return text.strip()


# 安全配置检查
def check_security_config() -> dict:
    """检查安全配置"""
    from app.core.config import settings
    
    issues = []
    
    if len(settings.SECRET_KEY) < 32:
        issues.append("SECRET_KEY长度不足，建议至少32字符")
    
    if settings.ACCESS_TOKEN_EXPIRE_MINUTES > 1440:  # 24小时
        issues.append("访问令牌过期时间过长，存在安全风险")
    
    if settings.DEBUG and settings.ENVIRONMENT == "production":
        issues.append("生产环境不应启用DEBUG模式")
    
    return {
        "is_secure": len(issues) == 0,
        "issues": issues
    }