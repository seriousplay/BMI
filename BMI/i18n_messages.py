"""
北冥智学 - 国际化消息管理
Internationalization Messages for Bei Ming Intelligence

支持中文(zh)和英文(en)的错误消息和用户界面文本统一管理
"""

from typing import Dict, Any, Optional, List
import os
from enum import Enum

class Language(Enum):
    """支持的语言枚举"""
    CHINESE = "zh"
    ENGLISH = "en"
    CHINESE_TRADITIONAL = "zh_TW"

class MessageCategory(Enum):
    """消息类别枚举"""
    AUTH = "auth"
    VALIDATION = "validation"
    SECURITY = "security"
    AI = "ai"
    SYSTEM = "system"
    UI = "ui"

# 国际化消息字典
MESSAGES = {
    Language.CHINESE.value: {
        MessageCategory.AUTH.value: {
            "login_success": "登录成功",
            "login_failed": "用户名或密码错误",
            "logout_success": "登出成功",
            "token_invalid": "令牌无效或已过期",
            "token_expired": "令牌已过期，请重新登录",
            "unauthorized": "需要登录才能访问此资源",
            "forbidden": "权限不足，无法访问此资源",
            "registration_success": "注册成功",
            "registration_failed": "注册失败，请检查输入信息",
            "password_too_short": "密码长度至少需要6个字符",
            "password_changed": "密码修改成功",
            "password_change_failed": "密码修改失败",
            "email_invalid": "邮箱格式无效",
            "username_exists": "用户名已存在",
            "email_exists": "邮箱已被注册",
            "account_locked": "账户已被锁定，请稍后再试",
            "too_many_attempts": "登录尝试次数过多，账户已被锁定",
            "profile_updated": "个人资料更新成功",
            "forgot_password_sent": "如果该邮箱存在，我们已发送重置密码链接",
            "password_reset_success": "密码重置成功",
            "reset_token_invalid": "重置令牌无效或已过期"
        },
        
        MessageCategory.VALIDATION.value: {
            "input_invalid": "输入数据无效",
            "input_dangerous": "输入数据包含不安全内容",
            "field_required": "此字段为必填项",
            "field_too_long": "字段内容过长",
            "field_too_short": "字段内容过短",
            "format_invalid": "格式不正确",
            "sql_injection_detected": "检测到SQL注入攻击",
            "xss_attack_detected": "检测到跨站脚本攻击",
            "command_injection_detected": "检测到命令注入攻击",
            "path_traversal_detected": "检测到路径遍历攻击",
            "dangerous_file_detected": "检测到危险文件类型",
            "file_too_large": "文件大小超过限制",
            "json_invalid": "JSON格式无效",
            "data_corrupted": "数据已损坏或格式错误"
        },
        
        MessageCategory.SECURITY.value: {
            "rate_limit_exceeded": "请求过于频繁，请稍后再试",
            "ip_blocked": "您的IP地址已被暂时阻止",
            "suspicious_activity": "检测到可疑活动",
            "security_violation": "安全策略违规",
            "access_denied": "访问被拒绝",
            "session_expired": "会话已过期，请重新登录",
            "csrf_token_invalid": "CSRF令牌无效",
            "cors_violation": "跨域请求违规",
            "encryption_failed": "加密处理失败",
            "decryption_failed": "解密处理失败"
        },
        
        MessageCategory.AI.value: {
            "chat_success": "AI对话成功",
            "chat_failed": "AI对话失败，请稍后重试",
            "model_unavailable": "AI模型暂时不可用",
            "context_too_long": "对话上下文过长，请开始新对话",
            "content_filtered": "内容已被过滤，请使用适当的语言",
            "tokens_exceeded": "令牌使用量超出限制",
            "session_created": "对话会话已创建",
            "session_not_found": "对话会话不存在",
            "history_retrieved": "对话历史已获取",
            "recommendation_generated": "推荐内容已生成",
            "provider_error": "AI服务提供商错误",
            "timeout": "AI响应超时，请稍后重试"
        },
        
        MessageCategory.SYSTEM.value: {
            "service_healthy": "服务运行正常",
            "service_unavailable": "服务暂时不可用",
            "maintenance_mode": "系统正在维护中",
            "database_error": "数据库连接错误",
            "cache_error": "缓存系统错误",
            "network_error": "网络连接错误",
            "timeout": "请求超时",
            "internal_error": "内部服务器错误",
            "not_found": "请求的资源不存在",
            "method_not_allowed": "不支持的请求方法",
            "upgrade_required": "需要升级客户端版本",
            "feature_disabled": "此功能已被禁用"
        },
        
        MessageCategory.UI.value: {
            "welcome": "欢迎使用北冥智学",
            "loading": "加载中...",
            "saving": "保存中...",
            "processing": "处理中...",
            "success": "操作成功",
            "error": "操作失败",
            "confirm": "确认",
            "cancel": "取消",
            "submit": "提交",
            "reset": "重置",
            "retry": "重试",
            "close": "关闭",
            "next": "下一步",
            "previous": "上一步",
            "continue": "继续",
            "finish": "完成",
            "search": "搜索",
            "filter": "筛选",
            "sort": "排序",
            "refresh": "刷新",
            "upload": "上传",
            "download": "下载",
            "edit": "编辑",
            "delete": "删除",
            "add": "添加",
            "create": "创建",
            "update": "更新",
            "view": "查看",
            "settings": "设置",
            "profile": "个人资料",
            "logout": "退出登录",
            "help": "帮助",
            "about": "关于"
        }
    },
    
    Language.ENGLISH.value: {
        MessageCategory.AUTH.value: {
            "login_success": "Login successful",
            "login_failed": "Invalid username or password",
            "logout_success": "Logout successful",
            "token_invalid": "Invalid or expired token",
            "token_expired": "Token expired, please login again",
            "unauthorized": "Authentication required to access this resource",
            "forbidden": "Insufficient permissions to access this resource",
            "registration_success": "Registration successful",
            "registration_failed": "Registration failed, please check your input",
            "password_too_short": "Password must be at least 6 characters long",
            "password_changed": "Password changed successfully",
            "password_change_failed": "Failed to change password",
            "email_invalid": "Invalid email format",
            "username_exists": "Username already exists",
            "email_exists": "Email already registered",
            "account_locked": "Account locked, please try again later",
            "too_many_attempts": "Too many login attempts, account locked",
            "profile_updated": "Profile updated successfully",
            "forgot_password_sent": "If the email exists, we've sent a reset link",
            "password_reset_success": "Password reset successful",
            "reset_token_invalid": "Reset token invalid or expired"
        },
        
        MessageCategory.VALIDATION.value: {
            "input_invalid": "Invalid input data",
            "input_dangerous": "Input contains unsafe content",
            "field_required": "This field is required",
            "field_too_long": "Field content is too long",
            "field_too_short": "Field content is too short", 
            "format_invalid": "Invalid format",
            "sql_injection_detected": "SQL injection attack detected",
            "xss_attack_detected": "Cross-site scripting attack detected",
            "command_injection_detected": "Command injection attack detected",
            "path_traversal_detected": "Path traversal attack detected",
            "dangerous_file_detected": "Dangerous file type detected",
            "file_too_large": "File size exceeds limit",
            "json_invalid": "Invalid JSON format",
            "data_corrupted": "Data corrupted or invalid format"
        },
        
        MessageCategory.SECURITY.value: {
            "rate_limit_exceeded": "Too many requests, please try again later",
            "ip_blocked": "Your IP address has been temporarily blocked",
            "suspicious_activity": "Suspicious activity detected",
            "security_violation": "Security policy violation",
            "access_denied": "Access denied",
            "session_expired": "Session expired, please login again",
            "csrf_token_invalid": "Invalid CSRF token",
            "cors_violation": "Cross-origin request violation",
            "encryption_failed": "Encryption failed",
            "decryption_failed": "Decryption failed"
        },
        
        MessageCategory.AI.value: {
            "chat_success": "AI chat successful",
            "chat_failed": "AI chat failed, please try again",
            "model_unavailable": "AI model temporarily unavailable",
            "context_too_long": "Conversation context too long, please start new chat",
            "content_filtered": "Content filtered, please use appropriate language",
            "tokens_exceeded": "Token usage limit exceeded",
            "session_created": "Chat session created",
            "session_not_found": "Chat session not found",
            "history_retrieved": "Chat history retrieved",
            "recommendation_generated": "Recommendations generated",
            "provider_error": "AI service provider error",
            "timeout": "AI response timeout, please try again"
        },
        
        MessageCategory.SYSTEM.value: {
            "service_healthy": "Service running normally",
            "service_unavailable": "Service temporarily unavailable",
            "maintenance_mode": "System under maintenance",
            "database_error": "Database connection error",
            "cache_error": "Cache system error",
            "network_error": "Network connection error",
            "timeout": "Request timeout",
            "internal_error": "Internal server error",
            "not_found": "Requested resource not found",
            "method_not_allowed": "Method not allowed",
            "upgrade_required": "Client upgrade required",
            "feature_disabled": "This feature is disabled"
        },
        
        MessageCategory.UI.value: {
            "welcome": "Welcome to Bei Ming Intelligence",
            "loading": "Loading...",
            "saving": "Saving...",
            "processing": "Processing...",
            "success": "Operation successful",
            "error": "Operation failed",
            "confirm": "Confirm",
            "cancel": "Cancel",
            "submit": "Submit",
            "reset": "Reset",
            "retry": "Retry",
            "close": "Close",
            "next": "Next",
            "previous": "Previous",
            "continue": "Continue",
            "finish": "Finish",
            "search": "Search",
            "filter": "Filter",
            "sort": "Sort",
            "refresh": "Refresh",
            "upload": "Upload",
            "download": "Download",
            "edit": "Edit",
            "delete": "Delete",
            "add": "Add",
            "create": "Create",
            "update": "Update",
            "view": "View",
            "settings": "Settings",
            "profile": "Profile",
            "logout": "Logout",
            "help": "Help",
            "about": "About"
        }
    }
}

class I18nManager:
    """国际化消息管理器"""
    
    def __init__(self, default_language: Language = Language.CHINESE):
        self.default_language = default_language.value
        self.current_language = self.default_language
        
    def set_language(self, language: Language):
        """设置当前语言"""
        self.current_language = language.value
        
    def get_message(
        self, 
        category: MessageCategory, 
        key: str, 
        language: Optional[Language] = None,
        fallback: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        获取国际化消息
        
        Args:
            category: 消息类别
            key: 消息键
            language: 指定语言（可选）
            fallback: 备用消息（可选）
            **kwargs: 消息格式化参数
            
        Returns:
            格式化后的消息字符串
        """
        lang = language.value if language else self.current_language
        
        try:
            message = MESSAGES[lang][category.value][key]
        except KeyError:
            # 尝试使用默认语言
            try:
                message = MESSAGES[self.default_language][category.value][key]
            except KeyError:
                # 使用备用消息或返回key
                message = fallback or f"[{category.value}.{key}]"
        
        # 格式化消息
        if kwargs:
            try:
                message = message.format(**kwargs)
            except (KeyError, ValueError):
                pass  # 格式化失败时返回原消息
                
        return message
    
    def get_auth_message(self, key: str, **kwargs) -> str:
        """获取认证相关消息"""
        return self.get_message(MessageCategory.AUTH, key, **kwargs)
    
    def get_validation_message(self, key: str, **kwargs) -> str:
        """获取验证相关消息"""
        return self.get_message(MessageCategory.VALIDATION, key, **kwargs)
    
    def get_security_message(self, key: str, **kwargs) -> str:
        """获取安全相关消息"""
        return self.get_message(MessageCategory.SECURITY, key, **kwargs)
    
    def get_ai_message(self, key: str, **kwargs) -> str:
        """获取AI相关消息"""
        return self.get_message(MessageCategory.AI, key, **kwargs)
    
    def get_system_message(self, key: str, **kwargs) -> str:
        """获取系统相关消息"""
        return self.get_message(MessageCategory.SYSTEM, key, **kwargs)
    
    def get_ui_message(self, key: str, **kwargs) -> str:
        """获取UI相关消息"""
        return self.get_message(MessageCategory.UI, key, **kwargs)
    
    def get_error_response(
        self, 
        category: MessageCategory, 
        key: str, 
        details: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        获取标准化的错误响应
        
        Args:
            category: 错误类别
            key: 错误消息键
            details: 错误详细信息
            **kwargs: 消息格式化参数
            
        Returns:
            标准化错误响应字典
        """
        message = self.get_message(category, key, **kwargs)
        
        response = {
            "message": message,
            "code": f"{category.value.upper()}_{key.upper()}",
            "category": category.value
        }
        
        if details:
            response["details"] = details
            
        return response
    
    def get_supported_languages(self) -> List[str]:
        """获取支持的语言列表"""
        return list(MESSAGES.keys())
    
    def validate_translation_coverage(self) -> Dict[str, List[str]]:
        """验证翻译覆盖情况"""
        coverage = {}
        base_lang = self.default_language
        base_messages = MESSAGES[base_lang]
        
        for lang in MESSAGES:
            if lang == base_lang:
                continue
                
            missing_keys = []
            lang_messages = MESSAGES[lang]
            
            for category in base_messages:
                if category not in lang_messages:
                    missing_keys.append(f"{category}.*")
                    continue
                    
                for key in base_messages[category]:
                    if key not in lang_messages[category]:
                        missing_keys.append(f"{category}.{key}")
            
            if missing_keys:
                coverage[lang] = missing_keys
                
        return coverage

# 全局实例
i18n = I18nManager()

# 便捷函数
def get_message(category: MessageCategory, key: str, **kwargs) -> str:
    """获取消息的便捷函数"""
    return i18n.get_message(category, key, **kwargs)

def get_auth_message(key: str, **kwargs) -> str:
    """获取认证消息的便捷函数"""
    return i18n.get_auth_message(key, **kwargs)

def get_validation_message(key: str, **kwargs) -> str:
    """获取验证消息的便捷函数"""
    return i18n.get_validation_message(key, **kwargs)

def get_security_message(key: str, **kwargs) -> str:
    """获取安全消息的便捷函数"""
    return i18n.get_security_message(key, **kwargs)

def get_error_response(category: MessageCategory, key: str, **kwargs) -> Dict[str, Any]:
    """获取错误响应的便捷函数"""
    return i18n.get_error_response(category, key, **kwargs)

def set_language(language: Language):
    """设置语言的便捷函数"""
    i18n.set_language(language)

# 环境变量支持
default_lang = os.getenv("BMI_DEFAULT_LANGUAGE", "zh")
if default_lang == "en":
    set_language(Language.ENGLISH)
elif default_lang == "zh_TW":
    set_language(Language.CHINESE_TRADITIONAL)

# 验证翻译覆盖
coverage_issues = i18n.validate_translation_coverage()
if coverage_issues:
    print("⚠️  国际化翻译覆盖问题:")
    for lang, missing in coverage_issues.items():
        print(f"   {lang}: 缺失 {len(missing)} 项翻译")

print(f"🌐 国际化系统已加载")
print(f"   - 默认语言: {i18n.default_language}")
print(f"   - 当前语言: {i18n.current_language}")
print(f"   - 支持语言: {', '.join(i18n.get_supported_languages())}")
print(f"   - 消息类别: {len(MessageCategory)} 种")
print(f"   - 消息总数: {sum(len(MESSAGES[lang][cat]) for lang in MESSAGES for cat in MESSAGES[lang])}")