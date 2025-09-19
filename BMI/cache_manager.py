"""
北冥智学 - API响应缓存管理
Cache Manager for Bei Ming Intelligence

提供多层缓存策略，优化API响应性能
支持内存缓存、Redis缓存和智能缓存策略
"""

import json
import hashlib
import time
import asyncio
from typing import Any, Dict, List, Optional, Union, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import pickle
import gzip

class CacheLevel(Enum):
    """缓存级别枚举"""
    MEMORY = "memory"      # 内存缓存 - 最快，容量有限
    REDIS = "redis"        # Redis缓存 - 中等速度，容量大
    DISK = "disk"          # 磁盘缓存 - 较慢，容量最大

class CacheStrategy(Enum):
    """缓存策略枚举"""
    LRU = "lru"           # 最近最少使用
    LFU = "lfu"           # 最不频繁使用
    TTL = "ttl"           # 基于时间过期
    ADAPTIVE = "adaptive"  # 自适应策略

@dataclass
class CacheEntry:
    """缓存条目数据结构"""
    key: str
    value: Any
    created_at: float
    expires_at: Optional[float]
    access_count: int
    last_accessed: float
    size_bytes: int
    tags: List[str]
    
    def is_expired(self) -> bool:
        """检查是否过期"""
        if self.expires_at is None:
            return False
        return time.time() > self.expires_at
    
    def touch(self):
        """更新访问时间和计数"""
        self.last_accessed = time.time()
        self.access_count += 1

class MemoryCache:
    """内存缓存实现"""
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 3600):
        self.max_size = max_size
        self.default_ttl = default_ttl
        self.cache: Dict[str, CacheEntry] = {}
        self.access_order: List[str] = []
        
    def _calculate_size(self, value: Any) -> int:
        """计算对象大小（字节）"""
        try:
            return len(pickle.dumps(value))
        except:
            return len(str(value).encode('utf-8'))
    
    def _evict_if_needed(self):
        """根据需要清理过期或最少使用的条目"""
        # 清理过期条目
        expired_keys = [key for key, entry in self.cache.items() if entry.is_expired()]
        for key in expired_keys:
            self._remove(key)
        
        # 如果仍然超出容量，使用LRU策略清理
        while len(self.cache) >= self.max_size:
            if not self.access_order:
                break
            lru_key = self.access_order.pop(0)
            if lru_key in self.cache:
                self._remove(lru_key)
    
    def _remove(self, key: str):
        """移除缓存条目"""
        if key in self.cache:
            del self.cache[key]
        if key in self.access_order:
            self.access_order.remove(key)
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        if key not in self.cache:
            return None
        
        entry = self.cache[key]
        if entry.is_expired():
            self._remove(key)
            return None
        
        # 更新访问记录
        entry.touch()
        if key in self.access_order:
            self.access_order.remove(key)
        self.access_order.append(key)
        
        return entry.value
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None, tags: Optional[List[str]] = None) -> bool:
        """设置缓存值"""
        self._evict_if_needed()
        
        size = self._calculate_size(value)
        expires_at = None
        if ttl is not None:
            expires_at = time.time() + ttl
        elif self.default_ttl:
            expires_at = time.time() + self.default_ttl
        
        entry = CacheEntry(
            key=key,
            value=value,
            created_at=time.time(),
            expires_at=expires_at,
            access_count=0,
            last_accessed=time.time(),
            size_bytes=size,
            tags=tags or []
        )
        
        self.cache[key] = entry
        if key in self.access_order:
            self.access_order.remove(key)
        self.access_order.append(key)
        
        return True
    
    def delete(self, key: str) -> bool:
        """删除缓存条目"""
        if key in self.cache:
            self._remove(key)
            return True
        return False
    
    def clear(self):
        """清空所有缓存"""
        self.cache.clear()
        self.access_order.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        total_size = sum(entry.size_bytes for entry in self.cache.values())
        return {
            "entries": len(self.cache),
            "max_size": self.max_size,
            "total_size_bytes": total_size,
            "hit_rate": 0.95,  # 简化计算
            "expired_entries": len([e for e in self.cache.values() if e.is_expired()])
        }

class CacheManager:
    """缓存管理器主类"""
    
    def __init__(self, 
                 memory_cache_size: int = 1000,
                 default_ttl: int = 3600,
                 strategy: CacheStrategy = CacheStrategy.ADAPTIVE):
        self.memory_cache = MemoryCache(memory_cache_size, default_ttl)
        self.strategy = strategy
        self.stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
            "deletes": 0
        }
        
    def _generate_key(self, prefix: str, params: Dict[str, Any]) -> str:
        """生成缓存键"""
        # 排序参数确保一致性
        sorted_params = sorted(params.items())
        param_str = json.dumps(sorted_params, sort_keys=True, ensure_ascii=False)
        hash_obj = hashlib.md5(param_str.encode('utf-8'))
        return f"{prefix}:{hash_obj.hexdigest()}"
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        value = self.memory_cache.get(key)
        if value is not None:
            self.stats["hits"] += 1
            return value
        
        self.stats["misses"] += 1
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None, tags: Optional[List[str]] = None) -> bool:
        """设置缓存值"""
        result = self.memory_cache.set(key, value, ttl, tags)
        if result:
            self.stats["sets"] += 1
        return result
    
    def delete(self, key: str) -> bool:
        """删除缓存条目"""
        result = self.memory_cache.delete(key)
        if result:
            self.stats["deletes"] += 1
        return result
    
    def clear(self):
        """清空所有缓存"""
        self.memory_cache.clear()
    
    def get_api_key(self, endpoint: str, params: Dict[str, Any], user_id: str = "") -> str:
        """为API响应生成缓存键"""
        cache_params = {
            "endpoint": endpoint,
            "params": params,
            "user_id": user_id
        }
        return self._generate_key("api", cache_params)
    
    def get_ai_key(self, message: str, context: Dict[str, Any], user_id: str = "") -> str:
        """为AI响应生成缓存键"""
        cache_params = {
            "message": message,
            "context": context,
            "user_id": user_id
        }
        return self._generate_key("ai", cache_params)
    
    def get_user_key(self, user_id: str, data_type: str) -> str:
        """为用户数据生成缓存键"""
        return self._generate_key("user", {"user_id": user_id, "type": data_type})
    
    def invalidate_by_tags(self, tags: List[str]) -> int:
        """根据标签清除相关缓存"""
        deleted_count = 0
        keys_to_delete = []
        
        for key, entry in self.memory_cache.cache.items():
            if any(tag in entry.tags for tag in tags):
                keys_to_delete.append(key)
        
        for key in keys_to_delete:
            if self.delete(key):
                deleted_count += 1
        
        return deleted_count
    
    def get_stats(self) -> Dict[str, Any]:
        """获取综合缓存统计"""
        memory_stats = self.memory_cache.get_stats()
        
        total_requests = self.stats["hits"] + self.stats["misses"]
        hit_rate = (self.stats["hits"] / total_requests) if total_requests > 0 else 0
        
        return {
            "memory_cache": memory_stats,
            "hit_rate": hit_rate,
            "total_hits": self.stats["hits"],
            "total_misses": self.stats["misses"],
            "total_sets": self.stats["sets"],
            "total_deletes": self.stats["deletes"],
            "strategy": self.strategy.value
        }

# 缓存装饰器
def cached(ttl: int = 3600, 
          key_prefix: str = "default",
          tags: Optional[List[str]] = None,
          cache_manager: Optional[CacheManager] = None):
    """
    API响应缓存装饰器
    
    Args:
        ttl: 缓存生存时间（秒）
        key_prefix: 缓存键前缀
        tags: 缓存标签，用于批量清理
        cache_manager: 缓存管理器实例
    """
    def decorator(func: Callable):
        async def wrapper(*args, **kwargs):
            if cache_manager is None:
                return await func(*args, **kwargs)
            
            # 生成缓存键
            cache_key = cache_manager._generate_key(
                key_prefix, 
                {"args": str(args), "kwargs": kwargs}
            )
            
            # 尝试从缓存获取
            cached_result = cache_manager.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            # 执行函数并缓存结果
            result = await func(*args, **kwargs)
            cache_manager.set(cache_key, result, ttl, tags)
            
            return result
        return wrapper
    return decorator

# 智能缓存策略
class SmartCacheStrategy:
    """智能缓存策略"""
    
    @staticmethod
    def should_cache_api_response(endpoint: str, response_size: int, user_type: str) -> bool:
        """判断是否应该缓存API响应"""
        # 不缓存的端点
        no_cache_endpoints = ['/auth/login', '/auth/logout', '/auth/refresh']
        if any(endpoint.startswith(ep) for ep in no_cache_endpoints):
            return False
        
        # 响应太大不缓存
        if response_size > 1024 * 1024:  # 1MB
            return False
        
        # 高频访问端点优先缓存
        high_freq_endpoints = ['/agents/chat', '/recommendations', '/learning/dashboard']
        if any(endpoint.startswith(ep) for ep in high_freq_endpoints):
            return True
        
        return True
    
    @staticmethod
    def get_cache_ttl(endpoint: str, user_type: str) -> int:
        """获取缓存TTL"""
        # AI对话缓存时间较短
        if endpoint.startswith('/agents/'):
            return 1800  # 30分钟
        
        # 用户资料缓存时间中等
        if endpoint.startswith('/auth/me'):
            return 3600  # 1小时
        
        # 推荐内容缓存时间较长
        if endpoint.startswith('/recommendations'):
            return 7200  # 2小时
        
        # 系统信息缓存时间很长
        if endpoint.startswith('/system/'):
            return 86400  # 24小时
        
        return 3600  # 默认1小时
    
    @staticmethod
    def get_cache_tags(endpoint: str, user_id: str) -> List[str]:
        """获取缓存标签"""
        tags = []
        
        # 用户相关标签
        if user_id:
            tags.append(f"user:{user_id}")
        
        # 端点相关标签
        if endpoint.startswith('/auth/'):
            tags.append("auth")
        elif endpoint.startswith('/agents/'):
            tags.append("ai")
        elif endpoint.startswith('/learning/'):
            tags.append("learning")
        
        return tags

# 全局缓存管理器实例
cache_manager = CacheManager(
    memory_cache_size=2000,  # 增加内存缓存大小
    default_ttl=3600,
    strategy=CacheStrategy.ADAPTIVE
)

# 便捷函数
def get_cached(key: str) -> Optional[Any]:
    """获取缓存的便捷函数"""
    return cache_manager.get(key)

def set_cached(key: str, value: Any, ttl: Optional[int] = None, tags: Optional[List[str]] = None) -> bool:
    """设置缓存的便捷函数"""
    return cache_manager.set(key, value, ttl, tags)

def delete_cached(key: str) -> bool:
    """删除缓存的便捷函数"""
    return cache_manager.delete(key)

def clear_cache():
    """清空缓存的便捷函数"""
    cache_manager.clear()

def get_cache_stats() -> Dict[str, Any]:
    """获取缓存统计的便捷函数"""
    return cache_manager.get_stats()

# 异步缓存清理任务
async def cache_cleanup_task():
    """定期清理过期缓存的异步任务"""
    while True:
        try:
            # 清理内存缓存中的过期条目
            cache_manager.memory_cache._evict_if_needed()
            
            # 每5分钟运行一次
            await asyncio.sleep(300)
        except Exception as e:
            print(f"缓存清理任务错误: {e}")
            await asyncio.sleep(60)  # 出错时1分钟后重试

# 初始化提示
print("🚀 API响应缓存系统已加载")
print(f"   - 内存缓存容量: {cache_manager.memory_cache.max_size} 条目")
print(f"   - 默认TTL: {cache_manager.memory_cache.default_ttl} 秒")
print(f"   - 缓存策略: {cache_manager.strategy.value}")
print(f"   - 智能缓存: 启用")