"""
北冥智学 - 国际化消息系统单元测试
Unit Tests for Internationalization Messages System
"""

import pytest
from unittest.mock import patch, Mock
from datetime import datetime

from i18n_messages import (
    Language, MessageCategory, MessageManager, get_message,
    format_message, set_language, get_current_language,
    get_available_languages, get_message_categories,
    validate_message_key, get_fallback_message, MESSAGES
)


class TestLanguageEnum:
    """测试语言枚举类"""
    
    def test_language_values(self):
        """测试语言枚举值"""
        assert Language.CHINESE.value == "zh"
        assert Language.ENGLISH.value == "en"
    
    def test_language_count(self):
        """测试语言数量"""
        languages = list(Language)
        assert len(languages) == 2


class TestMessageCategoryEnum:
    """测试消息分类枚举类"""
    
    def test_category_values(self):
        """测试分类枚举值"""
        assert MessageCategory.AUTH.value == "auth"
        assert MessageCategory.API.value == "api"
        assert MessageCategory.UI.value == "ui"
        assert MessageCategory.VALIDATION.value == "validation"
        assert MessageCategory.ERROR.value == "error"
        assert MessageCategory.SUCCESS.value == "success"
    
    def test_category_count(self):
        """测试分类数量"""
        categories = list(MessageCategory)
        assert len(categories) == 6


class TestMessageManager:
    """测试消息管理器类"""
    
    def setup_method(self):
        """设置测试环境"""
        self.manager = MessageManager()
    
    def test_manager_initialization(self):
        """测试管理器初始化"""
        assert self.manager.current_language == Language.CHINESE.value
        assert self.manager.fallback_language == Language.ENGLISH.value
    
    def test_set_language_valid(self):
        """测试设置有效语言"""
        self.manager.set_language("en")
        assert self.manager.current_language == "en"
        
        self.manager.set_language("zh")
        assert self.manager.current_language == "zh"
    
    def test_set_language_invalid(self):
        """测试设置无效语言"""
        original_lang = self.manager.current_language
        
        self.manager.set_language("fr")  # 不支持的语言
        
        # 应该保持原语言
        assert self.manager.current_language == original_lang
    
    def test_get_message_valid_key(self):
        """测试获取有效消息键"""
        # 测试中文消息
        self.manager.set_language("zh")
        message = self.manager.get_message("auth", "login_success")
        assert message == "登录成功"
        
        # 测试英文消息
        self.manager.set_language("en")
        message = self.manager.get_message("auth", "login_success")
        assert message == "Login successful"
    
    def test_get_message_invalid_category(self):
        """测试获取无效分类的消息"""
        message = self.manager.get_message("invalid_category", "some_key")
        assert "Message not found" in message
    
    def test_get_message_invalid_key(self):
        """测试获取无效键的消息"""
        message = self.manager.get_message("auth", "invalid_key")
        assert "Message not found" in message
    
    def test_get_message_with_fallback(self):
        """测试回退语言消息获取"""
        # 设置当前语言为中文，但假设某个键在中文中不存在
        self.manager.set_language("zh")
        
        # 模拟中文消息中缺少某个键的情况
        original_messages = MESSAGES["zh"]["auth"].copy()
        
        # 临时删除一个键
        if "login_success" in MESSAGES["zh"]["auth"]:
            del MESSAGES["zh"]["auth"]["login_success"]
        
        try:
            # 应该回退到英文
            message = self.manager.get_message("auth", "login_success")
            assert message == "Login successful"  # 英文版本
        finally:
            # 恢复原始消息
            MESSAGES["zh"]["auth"].update(original_messages)
    
    def test_format_message_without_params(self):
        """测试不带参数的消息格式化"""
        message = self.manager.format_message("auth", "login_success")
        assert "登录成功" in message or "Login successful" in message
    
    def test_format_message_with_params(self):
        """测试带参数的消息格式化"""
        # 测试用户名参数
        message = self.manager.format_message(
            "auth", "welcome_user", 
            username="张三"
        )
        assert "张三" in message
    
    def test_format_message_with_multiple_params(self):
        """测试多参数消息格式化"""
        # 测试多个参数
        message = self.manager.format_message(
            "api", "rate_limit_exceeded",
            limit=100,
            window=60
        )
        assert "100" in message
        assert "60" in message
    
    def test_get_available_languages(self):
        """测试获取可用语言列表"""
        languages = self.manager.get_available_languages()
        
        assert isinstance(languages, list)
        assert len(languages) == 2
        assert "zh" in languages
        assert "en" in languages
    
    def test_get_message_categories(self):
        """测试获取消息分类列表"""
        categories = self.manager.get_message_categories()
        
        assert isinstance(categories, list)
        assert len(categories) == 6
        assert "auth" in categories
        assert "api" in categories
        assert "ui" in categories
        assert "validation" in categories
        assert "error" in categories
        assert "success" in categories
    
    def test_validate_message_key_valid(self):
        """测试有效消息键验证"""
        result = self.manager.validate_message_key("auth", "login_success")
        assert result is True
        
        result = self.manager.validate_message_key("api", "server_error")
        assert result is True
    
    def test_validate_message_key_invalid(self):
        """测试无效消息键验证"""
        result = self.manager.validate_message_key("invalid_category", "some_key")
        assert result is False
        
        result = self.manager.validate_message_key("auth", "invalid_key")
        assert result is False
    
    def test_get_fallback_message(self):
        """测试获取回退消息"""
        fallback = self.manager.get_fallback_message("auth", "login_success")
        
        # 如果当前语言是中文，回退应该是英文
        if self.manager.current_language == "zh":
            assert fallback == "Login successful"
        else:
            assert fallback == "登录成功"
    
    def test_get_message_stats(self):
        """测试获取消息统计信息"""
        stats = self.manager.get_message_stats()
        
        assert "total_languages" in stats
        assert "total_categories" in stats
        assert "total_messages" in stats
        assert "current_language" in stats
        
        assert stats["total_languages"] == 2
        assert stats["total_categories"] == 6
        assert stats["current_language"] == self.manager.current_language
    
    def test_export_messages(self):
        """测试导出消息"""
        exported = self.manager.export_messages()
        
        assert isinstance(exported, dict)
        assert "zh" in exported
        assert "en" in exported
        assert "metadata" in exported
        
        # 检查元数据
        metadata = exported["metadata"]
        assert "exported_at" in metadata
        assert "total_languages" in metadata
        assert "total_categories" in metadata


class TestGlobalFunctions:
    """测试全局函数"""
    
    def test_get_message_function(self):
        """测试全局get_message函数"""
        message = get_message("auth", "login_success")
        assert isinstance(message, str)
        assert len(message) > 0
    
    def test_format_message_function(self):
        """测试全局format_message函数"""
        message = format_message("auth", "welcome_user", username="测试用户")
        assert "测试用户" in message or "测试用户" in str(message)
    
    def test_set_language_function(self):
        """测试全局set_language函数"""
        original_lang = get_current_language()
        
        try:
            # 设置为英文
            set_language("en")
            assert get_current_language() == "en"
            
            # 设置为中文
            set_language("zh")
            assert get_current_language() == "zh"
        finally:
            # 恢复原始语言
            set_language(original_lang)
    
    def test_get_current_language_function(self):
        """测试全局get_current_language函数"""
        current = get_current_language()
        assert current in ["zh", "en"]
    
    def test_get_available_languages_function(self):
        """测试全局get_available_languages函数"""
        languages = get_available_languages()
        assert isinstance(languages, list)
        assert "zh" in languages
        assert "en" in languages
    
    def test_get_message_categories_function(self):
        """测试全局get_message_categories函数"""
        categories = get_message_categories()
        assert isinstance(categories, list)
        assert len(categories) == 6
    
    def test_validate_message_key_function(self):
        """测试全局validate_message_key函数"""
        assert validate_message_key("auth", "login_success") is True
        assert validate_message_key("invalid", "key") is False
    
    def test_get_fallback_message_function(self):
        """测试全局get_fallback_message函数"""
        fallback = get_fallback_message("auth", "login_success")
        assert isinstance(fallback, str)
        assert len(fallback) > 0


class TestMessageContent:
    """测试消息内容完整性"""
    
    def test_all_categories_exist_in_both_languages(self):
        """测试所有分类在两种语言中都存在"""
        categories = [cat.value for cat in MessageCategory]
        
        for lang in ["zh", "en"]:
            assert lang in MESSAGES
            for category in categories:
                assert category in MESSAGES[lang], f"Category {category} missing in {lang}"
    
    def test_message_consistency_between_languages(self):
        """测试语言间消息一致性"""
        # 获取中文消息的所有键
        zh_messages = MESSAGES["zh"]
        en_messages = MESSAGES["en"]
        
        for category in zh_messages:
            assert category in en_messages, f"Category {category} missing in English"
            
            zh_keys = set(zh_messages[category].keys())
            en_keys = set(en_messages[category].keys())
            
            # 检查键是否一致
            missing_in_en = zh_keys - en_keys
            missing_in_zh = en_keys - zh_keys
            
            assert not missing_in_en, f"Keys {missing_in_en} missing in English for category {category}"
            assert not missing_in_zh, f"Keys {missing_in_zh} missing in Chinese for category {category}"
    
    def test_no_empty_messages(self):
        """测试没有空消息"""
        for lang in MESSAGES:
            for category in MESSAGES[lang]:
                for key, message in MESSAGES[lang][category].items():
                    assert message.strip(), f"Empty message for {lang}.{category}.{key}"
    
    def test_specific_message_existence(self):
        """测试特定重要消息的存在"""
        important_messages = [
            ("auth", "login_success"),
            ("auth", "login_failed"),
            ("auth", "unauthorized"),
            ("api", "server_error"),
            ("validation", "required_field"),
            ("error", "unknown_error")
        ]
        
        for category, key in important_messages:
            for lang in ["zh", "en"]:
                assert key in MESSAGES[lang][category], \
                    f"Important message {category}.{key} missing in {lang}"
    
    def test_parameter_placeholders(self):
        """测试参数占位符格式"""
        # 检查包含参数的消息格式是否正确
        messages_with_params = [
            ("auth", "welcome_user"),
            ("api", "rate_limit_exceeded"),
            ("validation", "field_length_error")
        ]
        
        for category, key in messages_with_params:
            for lang in ["zh", "en"]:
                if key in MESSAGES[lang][category]:
                    message = MESSAGES[lang][category][key]
                    # 检查是否包含 {参数名} 格式的占位符
                    assert "{" in message and "}" in message, \
                        f"Message {lang}.{category}.{key} should contain parameter placeholders"


class TestErrorHandling:
    """测试错误处理"""
    
    def setup_method(self):
        """设置测试环境"""
        self.manager = MessageManager()
    
    def test_corrupted_messages_handling(self):
        """测试损坏消息处理"""
        # 模拟消息数据损坏的情况
        original_messages = MESSAGES.copy()
        
        try:
            # 临时损坏消息结构
            MESSAGES.clear()
            
            message = self.manager.get_message("auth", "login_success")
            assert "Message not found" in message
            
        finally:
            # 恢复原始消息
            MESSAGES.update(original_messages)
    
    def test_missing_fallback_language(self):
        """测试缺少回退语言的情况"""
        # 临时设置不存在的回退语言
        original_fallback = self.manager.fallback_language
        self.manager.fallback_language = "nonexistent"
        
        try:
            fallback = self.manager.get_fallback_message("auth", "login_success")
            assert "Message not found" in fallback
        finally:
            self.manager.fallback_language = original_fallback
    
    def test_unicode_handling(self):
        """测试Unicode字符处理"""
        # 测试包含特殊Unicode字符的消息
        self.manager.set_language("zh")
        
        # 获取中文消息，应该正确处理中文字符
        message = self.manager.get_message("auth", "login_success")
        assert isinstance(message, str)
        
        # 测试格式化包含Unicode的消息
        formatted = self.manager.format_message(
            "auth", "welcome_user",
            username="用户测试👤"
        )
        assert "用户测试👤" in formatted
    
    def test_large_parameter_handling(self):
        """测试大参数处理"""
        # 测试格式化包含大量参数的消息
        large_params = {f"param_{i}": f"value_{i}" for i in range(100)}
        
        try:
            message = self.manager.format_message("auth", "login_success", **large_params)
            assert isinstance(message, str)
        except Exception as e:
            pytest.fail(f"Failed to handle large parameters: {e}")


class TestPerformance:
    """测试性能相关功能"""
    
    def setup_method(self):
        """设置测试环境"""
        self.manager = MessageManager()
    
    def test_message_retrieval_performance(self):
        """测试消息检索性能"""
        import time
        
        # 测试大量消息检索的性能
        start_time = time.time()
        
        for _ in range(1000):
            self.manager.get_message("auth", "login_success")
        
        end_time = time.time()
        duration = end_time - start_time
        
        # 1000次检索应该在1秒内完成
        assert duration < 1.0, f"Message retrieval too slow: {duration}s"
    
    def test_language_switching_performance(self):
        """测试语言切换性能"""
        import time
        
        start_time = time.time()
        
        # 频繁切换语言
        for i in range(100):
            lang = "zh" if i % 2 == 0 else "en"
            self.manager.set_language(lang)
            self.manager.get_message("auth", "login_success")
        
        end_time = time.time()
        duration = end_time - start_time
        
        # 100次切换和检索应该在0.5秒内完成
        assert duration < 0.5, f"Language switching too slow: {duration}s"


class TestIntegration:
    """测试集成功能"""
    
    def test_real_world_usage_scenario(self):
        """测试真实使用场景"""
        # 模拟真实的API响应场景
        manager = MessageManager()
        
        # 用户登录成功
        manager.set_language("zh")
        login_msg = manager.get_message("auth", "login_success")
        assert "登录成功" in login_msg
        
        # 切换到英文
        manager.set_language("en")
        login_msg_en = manager.get_message("auth", "login_success")
        assert "Login successful" in login_msg_en
        
        # 格式化错误消息
        error_msg = manager.format_message(
            "validation", "field_required",
            field="email"
        )
        assert "email" in error_msg
        
        # 获取API错误消息
        api_error = manager.get_message("api", "server_error")
        assert len(api_error) > 0
    
    def test_thread_safety_simulation(self):
        """测试线程安全性模拟"""
        import threading
        import time
        
        manager = MessageManager()
        results = []
        errors = []
        
        def worker(worker_id):
            try:
                for i in range(50):
                    # 随机切换语言和获取消息
                    lang = "zh" if (worker_id + i) % 2 == 0 else "en"
                    manager.set_language(lang)
                    
                    message = manager.get_message("auth", "login_success")
                    results.append((worker_id, i, message))
                    
                    time.sleep(0.001)  # 模拟处理时间
            except Exception as e:
                errors.append((worker_id, e))
        
        # 创建多个线程
        threads = []
        for i in range(5):
            thread = threading.Thread(target=worker, args=(i,))
            threads.append(thread)
            thread.start()
        
        # 等待所有线程完成
        for thread in threads:
            thread.join()
        
        # 检查结果
        assert len(errors) == 0, f"Thread safety issues: {errors}"
        assert len(results) == 250  # 5 threads * 50 iterations


if __name__ == "__main__":
    pytest.main([__file__])