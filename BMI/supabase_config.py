"""
北冥智学 Supabase 配置模块
Bei Ming Intelligence Supabase Configuration Module
"""

import os
from typing import Optional
from supabase import create_client, Client
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class SupabaseConfig:
    """Supabase 配置和客户端管理"""
    
    def __init__(self):
        self.url: str = os.getenv("SUPABASE_URL", "")
        self.anon_key: str = os.getenv("SUPABASE_ANON_KEY", "")
        self.service_key: str = os.getenv("SUPABASE_SERVICE_KEY", "")
        
        self._client: Optional[Client] = None
        self._admin_client: Optional[Client] = None
    
    def get_client(self) -> Client:
        """获取普通客户端（使用anon key）"""
        if not self._client:
            if not self.url or not self.anon_key:
                raise ValueError("SUPABASE_URL 和 SUPABASE_ANON_KEY 必须在环境变量中设置")
            self._client = create_client(self.url, self.anon_key)
        return self._client
    
    def get_admin_client(self) -> Client:
        """获取管理员客户端（使用service key）"""
        if not self._admin_client:
            if not self.url or not self.service_key:
                raise ValueError("SUPABASE_URL 和 SUPABASE_SERVICE_KEY 必须在环境变量中设置")
            self._admin_client = create_client(self.url, self.service_key)
        return self._admin_client
    
    def is_configured(self) -> bool:
        """检查是否已正确配置"""
        return bool(self.url and self.anon_key)

# 全局配置实例
supabase_config = SupabaseConfig()

# 便捷函数
def get_supabase_client() -> Client:
    """获取 Supabase 客户端"""
    return supabase_config.get_client()

def get_supabase_admin_client() -> Client:
    """获取 Supabase 管理员客户端"""
    return supabase_config.get_admin_client()