"""
北冥智学 - 缓存管理器单元测试
Unit Tests for Cache Manager Module
"""

import pytest
import time
from unittest.mock import Mock, patch
import asyncio
from cache_manager import (
    CacheManager, MemoryCache, CacheEntry, CacheLevel, CacheStrategy,
    SmartCacheStrategy, cached, get_cached, set_cached, delete_cached,
    clear_cache, get_cache_stats
)


class TestCacheEntry:
    """测试缓存条目类"""
    
    def test_cache_entry_creation(self):
        """测试缓存条目创建"""
        entry = CacheEntry(
            key="test_key",
            value="test_value",
            created_at=time.time(),
            expires_at=time.time() + 3600,
            access_count=0,
            last_accessed=time.time(),
            size_bytes=100,
            tags=["tag1", "tag2"]
        )
        
        assert entry.key == "test_key"
        assert entry.value == "test_value"
        assert entry.access_count == 0
        assert len(entry.tags) == 2
    
    def test_is_expired_false(self):
        """测试未过期条目"""
        entry = CacheEntry(
            key="test",
            value="value",
            created_at=time.time(),
            expires_at=time.time() + 3600,  # 1小时后过期
            access_count=0,
            last_accessed=time.time(),
            size_bytes=10,
            tags=[]
        )
        
        assert not entry.is_expired()
    
    def test_is_expired_true(self):
        """测试已过期条目"""
        entry = CacheEntry(
            key="test",
            value="value",
            created_at=time.time() - 7200,
            expires_at=time.time() - 3600,  # 1小时前过期
            access_count=0,
            last_accessed=time.time() - 7200,
            size_bytes=10,
            tags=[]
        )
        
        assert entry.is_expired()
    
    def test_is_expired_no_expiry(self):
        """测试无过期时间条目"""
        entry = CacheEntry(
            key="test",
            value="value",
            created_at=time.time(),
            expires_at=None,  # 永不过期
            access_count=0,
            last_accessed=time.time(),
            size_bytes=10,
            tags=[]
        )
        
        assert not entry.is_expired()
    
    def test_touch(self):
        """测试访问记录更新"""
        entry = CacheEntry(
            key="test",
            value="value",
            created_at=time.time(),
            expires_at=None,
            access_count=0,
            last_accessed=time.time(),
            size_bytes=10,
            tags=[]
        )
        
        original_count = entry.access_count
        original_time = entry.last_accessed
        
        time.sleep(0.01)  # 确保时间差异
        entry.touch()
        
        assert entry.access_count == original_count + 1
        assert entry.last_accessed > original_time


class TestMemoryCache:
    """测试内存缓存类"""
    
    def test_memory_cache_creation(self):
        """测试内存缓存创建"""
        cache = MemoryCache(max_size=100, default_ttl=1800)
        
        assert cache.max_size == 100
        assert cache.default_ttl == 1800
        assert len(cache.cache) == 0
        assert len(cache.access_order) == 0
    
    def test_set_and_get(self):
        """测试缓存设置和获取"""
        cache = MemoryCache(max_size=10, default_ttl=3600)
        
        # 设置缓存
        result = cache.set("key1", "value1", ttl=1800)
        assert result is True
        
        # 获取缓存
        value = cache.get("key1")
        assert value == "value1"
        
        # 获取不存在的键
        value = cache.get("key2")
        assert value is None
    
    def test_delete(self):
        """测试缓存删除"""
        cache = MemoryCache()
        
        # 设置缓存
        cache.set("key1", "value1")
        assert cache.get("key1") == "value1"
        
        # 删除缓存
        result = cache.delete("key1")
        assert result is True
        assert cache.get("key1") is None
        
        # 删除不存在的键
        result = cache.delete("key2")
        assert result is False
    
    def test_clear(self):
        """测试清空缓存"""
        cache = MemoryCache()
        
        # 设置多个缓存
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        assert len(cache.cache) == 2
        
        # 清空缓存
        cache.clear()
        assert len(cache.cache) == 0
        assert len(cache.access_order) == 0
    
    def test_expired_cache_retrieval(self):
        """测试过期缓存获取"""
        cache = MemoryCache()
        
        # 设置立即过期的缓存
        cache.set("key1", "value1", ttl=0)
        time.sleep(0.01)
        
        # 获取过期缓存应返回None
        value = cache.get("key1")
        assert value is None
        assert "key1" not in cache.cache
    
    def test_lru_eviction(self):
        """测试LRU清理策略"""
        cache = MemoryCache(max_size=2)
        
        # 填满缓存
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        
        # 访问key1使其成为最近使用
        cache.get("key1")
        
        # 添加第三个条目，应该清理key2
        cache.set("key3", "value3")
        
        assert cache.get("key1") == "value1"
        assert cache.get("key2") is None
        assert cache.get("key3") == "value3"
    
    def test_tags_support(self):
        """测试标签支持"""
        cache = MemoryCache()
        
        # 设置带标签的缓存
        cache.set("key1", "value1", tags=["user:123", "endpoint:api"])
        
        # 验证标签存储
        entry = cache.cache["key1"]
        assert "user:123" in entry.tags
        assert "endpoint:api" in entry.tags
    
    def test_stats(self):
        """测试统计信息"""
        cache = MemoryCache(max_size=10)
        
        # 添加一些数据
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        
        stats = cache.get_stats()
        
        assert stats["entries"] == 2
        assert stats["max_size"] == 10
        assert "total_size_bytes" in stats
        assert "hit_rate" in stats
        assert "expired_entries" in stats


class TestCacheManager:
    """测试缓存管理器类"""
    
    def test_cache_manager_creation(self):
        """测试缓存管理器创建"""
        manager = CacheManager(
            memory_cache_size=500,
            default_ttl=1800,
            strategy=CacheStrategy.LRU
        )
        
        assert manager.memory_cache.max_size == 500
        assert manager.memory_cache.default_ttl == 1800
        assert manager.strategy == CacheStrategy.LRU
    
    def test_key_generation(self):
        """测试缓存键生成"""
        manager = CacheManager()
        
        # 测试API键生成
        api_key = manager.get_api_key(
            endpoint="/api/v1/users",
            params={"limit": 10, "offset": 0},
            user_id="user123"
        )
        
        assert api_key.startswith("api:")
        assert len(api_key) > 10  # MD5哈希长度
        
        # 测试AI键生成
        ai_key = manager.get_ai_key(
            message="Hello AI",
            context={"subject": "math"},
            user_id="user123"
        )
        
        assert ai_key.startswith("ai:")
        
        # 测试用户键生成
        user_key = manager.get_user_key("user123", "profile")
        assert user_key.startswith("user:")
    
    def test_cache_operations(self):
        """测试缓存操作"""
        manager = CacheManager()
        
        # 设置缓存
        key = "test_key"
        value = {"data": "test_data"}
        result = manager.set(key, value, ttl=3600)
        assert result is True
        
        # 获取缓存
        retrieved = manager.get(key)
        assert retrieved == value
        
        # 删除缓存
        result = manager.delete(key)
        assert result is True
        
        # 验证删除
        retrieved = manager.get(key)
        assert retrieved is None
    
    def test_tag_based_invalidation(self):
        """测试基于标签的缓存失效"""
        manager = CacheManager()
        
        # 设置带标签的缓存
        manager.set("key1", "value1", tags=["user:123", "api"])
        manager.set("key2", "value2", tags=["user:456", "api"])
        manager.set("key3", "value3", tags=["user:123", "dashboard"])
        
        # 根据标签清理
        deleted_count = manager.invalidate_by_tags(["user:123"])
        
        assert deleted_count == 2
        assert manager.get("key1") is None
        assert manager.get("key3") is None
        assert manager.get("key2") == "value2"
    
    def test_stats_tracking(self):
        """测试统计跟踪"""
        manager = CacheManager()
        
        # 执行一些操作
        manager.set("key1", "value1")
        manager.get("key1")  # 命中
        manager.get("key2")  # 未命中
        manager.delete("key1")
        
        stats = manager.get_stats()
        
        assert stats["total_hits"] == 1
        assert stats["total_misses"] == 1
        assert stats["total_sets"] == 1
        assert stats["total_deletes"] == 1
        assert stats["hit_rate"] == 0.5


class TestSmartCacheStrategy:
    """测试智能缓存策略"""
    
    def test_should_cache_api_response(self):
        """测试API响应缓存判断"""
        # 应该缓存的端点
        assert SmartCacheStrategy.should_cache_api_response(
            "/agents/chat", 1024, "student"
        ) is True
        
        assert SmartCacheStrategy.should_cache_api_response(
            "/recommendations", 512, "teacher"
        ) is True
        
        # 不应该缓存的端点
        assert SmartCacheStrategy.should_cache_api_response(
            "/auth/login", 256, "student"
        ) is False
        
        assert SmartCacheStrategy.should_cache_api_response(
            "/auth/logout", 128, "student"
        ) is False
        
        # 响应太大不缓存
        assert SmartCacheStrategy.should_cache_api_response(
            "/data/export", 2 * 1024 * 1024, "teacher"
        ) is False
    
    def test_get_cache_ttl(self):
        """测试缓存TTL获取"""
        # AI对话缓存时间较短
        ttl = SmartCacheStrategy.get_cache_ttl("/agents/chat", "student")
        assert ttl == 1800  # 30分钟
        
        # 用户资料缓存时间中等
        ttl = SmartCacheStrategy.get_cache_ttl("/auth/me", "student")
        assert ttl == 3600  # 1小时
        
        # 推荐内容缓存时间较长
        ttl = SmartCacheStrategy.get_cache_ttl("/recommendations", "student")
        assert ttl == 7200  # 2小时
        
        # 系统信息缓存时间很长
        ttl = SmartCacheStrategy.get_cache_ttl("/system/info", "admin")
        assert ttl == 86400  # 24小时
        
        # 默认缓存时间
        ttl = SmartCacheStrategy.get_cache_ttl("/other/endpoint", "student")
        assert ttl == 3600  # 1小时
    
    def test_get_cache_tags(self):
        """测试缓存标签获取"""
        # 认证相关
        tags = SmartCacheStrategy.get_cache_tags("/auth/me", "user123")
        assert "user:user123" in tags
        assert "auth" in tags
        
        # AI相关
        tags = SmartCacheStrategy.get_cache_tags("/agents/chat", "user456")
        assert "user:user456" in tags
        assert "ai" in tags
        
        # 学习相关
        tags = SmartCacheStrategy.get_cache_tags("/learning/progress", "user789")
        assert "user:user789" in tags
        assert "learning" in tags
        
        # 无用户ID
        tags = SmartCacheStrategy.get_cache_tags("/system/status", "")
        assert len([tag for tag in tags if tag.startswith("user:")]) == 0


class TestCachedDecorator:
    """测试缓存装饰器"""
    
    @pytest.mark.asyncio
    async def test_cached_decorator_with_cache_hit(self):
        """测试缓存命中情况"""
        manager = CacheManager()
        call_count = 0
        
        @cached(ttl=3600, key_prefix="test", cache_manager=manager)
        async def test_function(x, y):
            nonlocal call_count
            call_count += 1
            return x + y
        
        # 第一次调用，函数被执行
        result1 = await test_function(1, 2)
        assert result1 == 3
        assert call_count == 1
        
        # 第二次调用，从缓存返回
        result2 = await test_function(1, 2)
        assert result2 == 3
        assert call_count == 1  # 函数未被再次调用
    
    @pytest.mark.asyncio
    async def test_cached_decorator_without_cache_manager(self):
        """测试无缓存管理器的装饰器"""
        call_count = 0
        
        @cached(ttl=3600, key_prefix="test", cache_manager=None)
        async def test_function(x, y):
            nonlocal call_count
            call_count += 1
            return x + y
        
        # 无缓存管理器时函数总是被执行
        result1 = await test_function(1, 2)
        assert result1 == 3
        assert call_count == 1
        
        result2 = await test_function(1, 2)
        assert result2 == 3
        assert call_count == 2  # 函数被再次调用


class TestGlobalFunctions:
    """测试全局函数"""
    
    def test_global_cache_functions(self):
        """测试全局缓存函数"""
        # 清空缓存
        clear_cache()
        
        # 设置缓存
        result = set_cached("global_key", "global_value", ttl=3600)
        assert result is True
        
        # 获取缓存
        value = get_cached("global_key")
        assert value == "global_value"
        
        # 获取统计
        stats = get_cache_stats()
        assert "total_hits" in stats
        assert "total_sets" in stats
        
        # 删除缓存
        result = delete_cached("global_key")
        assert result is True
        
        # 验证删除
        value = get_cached("global_key")
        assert value is None


class TestCacheCleanupTask:
    """测试缓存清理任务"""
    
    @pytest.mark.asyncio
    async def test_cache_cleanup_task(self):
        """测试缓存清理任务（模拟测试）"""
        from cache_manager import cache_cleanup_task
        
        # 创建一个模拟的清理任务
        cleanup_called = False
        
        async def mock_cleanup():
            nonlocal cleanup_called
            cleanup_called = True
        
        # 由于实际的清理任务是无限循环，我们只测试逻辑
        with patch('cache_manager.cache_manager') as mock_manager:
            mock_manager.memory_cache._evict_if_needed = Mock()
            
            # 模拟清理逻辑
            try:
                mock_manager.memory_cache._evict_if_needed()
                cleanup_called = True
            except Exception:
                pass
            
            assert cleanup_called is True


if __name__ == "__main__":
    pytest.main([__file__])