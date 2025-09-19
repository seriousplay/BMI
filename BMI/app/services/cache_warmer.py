"""
缓存预热服务 - 智能缓存预热机制
Cache Warming Service for Performance Optimization
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Set
from datetime import datetime, timedelta
from dataclasses import dataclass
import json

from app.core.config import settings
from cache_manager import cache_manager, CacheManager

logger = logging.getLogger(__name__)


@dataclass
class WarmupTask:
    """预热任务"""
    key: str
    priority: int  # 1-10, 数字越小优先级越高
    ttl: int
    task_func: str
    params: Dict[str, Any]
    tags: List[str]


class CacheWarmer:
    """缓存预热器"""
    
    def __init__(self, cache_manager: CacheManager):
        self.cache_manager = cache_manager
        self.warmup_stats = {
            "total_warmed": 0,
            "cache_hits_after_warmup": 0,
            "warmup_errors": 0,
            "last_warmup_time": None
        }
        
        # 预热任务池
        self.warmup_tasks: List[WarmupTask] = []
        self.concurrent_warmup_limit = 10
        
        # 预热用户集合 (避免重复预热)
        self.recently_warmed_users: Set[str] = set()
        self.warmup_cooldown = 3600  # 1小时内不重复预热
    
    async def warm_user_cache_on_login(
        self, 
        user_id: str, 
        user_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """用户登录时预热缓存"""
        start_time = datetime.now()
        
        # 检查是否最近已预热
        if user_id in self.recently_warmed_users:
            logger.info(f"⏭️  用户 {user_id} 缓存最近已预热，跳过")
            return {"status": "skipped", "reason": "recently_warmed"}
        
        logger.info(f"🔥 开始为用户 {user_id} 预热缓存")
        
        # 构建预热任务
        warmup_tasks = await self._build_user_warmup_tasks(user_id, user_context)
        
        # 并发执行预热任务
        results = await self._execute_warmup_tasks(warmup_tasks)
        
        # 标记用户已预热
        self.recently_warmed_users.add(user_id)
        
        # 定时清理预热标记
        asyncio.create_task(self._cleanup_warmup_marker(user_id))
        
        elapsed_time = (datetime.now() - start_time).total_seconds()
        
        warmup_summary = {
            "user_id": user_id,
            "total_tasks": len(warmup_tasks),
            "successful_tasks": len([r for r in results if r.get("success")]),
            "failed_tasks": len([r for r in results if not r.get("success")]),
            "warmup_time": f"{elapsed_time:.2f}s",
            "timestamp": start_time.isoformat()
        }
        
        self.warmup_stats["total_warmed"] += 1
        self.warmup_stats["last_warmup_time"] = start_time.isoformat()
        
        logger.info(f"✅ 用户 {user_id} 缓存预热完成: {warmup_summary}")
        return warmup_summary
    
    async def _build_user_warmup_tasks(
        self, 
        user_id: str, 
        user_context: Optional[Dict[str, Any]]
    ) -> List[WarmupTask]:
        """构建用户预热任务列表"""
        tasks = []
        
        # 1. 用户基础信息 (最高优先级)
        tasks.append(WarmupTask(
            key=self.cache_manager.get_user_key(user_id, "profile"),
            priority=1,
            ttl=7200,  # 2小时
            task_func="warm_user_profile",
            params={"user_id": user_id},
            tags=[f"user:{user_id}", "profile"]
        ))
        
        # 2. 学习仪表板数据 (高优先级)
        tasks.append(WarmupTask(
            key=self.cache_manager.get_user_key(user_id, "dashboard"),
            priority=2,
            ttl=3600,  # 1小时
            task_func="warm_learning_dashboard",
            params={"user_id": user_id},
            tags=[f"user:{user_id}", "dashboard"]
        ))
        
        # 3. 学习进度数据
        tasks.append(WarmupTask(
            key=self.cache_manager.get_user_key(user_id, "progress"),
            priority=3,
            ttl=1800,  # 30分钟
            task_func="warm_learning_progress",
            params={"user_id": user_id},
            tags=[f"user:{user_id}", "progress"]
        ))
        
        # 4. 个性化推荐
        tasks.append(WarmupTask(
            key=self.cache_manager.get_user_key(user_id, "recommendations"),
            priority=4,
            ttl=3600,  # 1小时
            task_func="warm_recommendations",
            params={"user_id": user_id, "limit": 20},
            tags=[f"user:{user_id}", "recommendations"]
        ))
        
        # 5. AI对话历史 (如果有上下文)
        if user_context and user_context.get("recent_ai_topics"):
            tasks.append(WarmupTask(
                key=self.cache_manager.get_user_key(user_id, "ai_history"),
                priority=5,
                ttl=1800,  # 30分钟
                task_func="warm_ai_chat_history",
                params={"user_id": user_id, "topics": user_context["recent_ai_topics"]},
                tags=[f"user:{user_id}", "ai_chat"]
            ))
        
        # 6. 课程数据 (如果用户有活跃课程)
        if user_context and user_context.get("active_courses"):
            for course_id in user_context["active_courses"][:5]:  # 最多5个课程
                tasks.append(WarmupTask(
                    key=self.cache_manager._generate_key("course", {"course_id": course_id, "user_id": user_id}),
                    priority=6,
                    ttl=3600,  # 1小时
                    task_func="warm_course_data",
                    params={"user_id": user_id, "course_id": course_id},
                    tags=[f"user:{user_id}", f"course:{course_id}"]
                ))
        
        # 7. 系统配置和常用数据 (低优先级)
        tasks.append(WarmupTask(
            key="system:user_preferences",
            priority=8,
            ttl=7200,  # 2小时
            task_func="warm_user_preferences",
            params={"user_id": user_id},
            tags=[f"user:{user_id}", "preferences"]
        ))
        
        return tasks
    
    async def _execute_warmup_tasks(self, tasks: List[WarmupTask]) -> List[Dict[str, Any]]:
        """并发执行预热任务"""
        # 按优先级排序
        sorted_tasks = sorted(tasks, key=lambda x: x.priority)
        
        # 创建信号量控制并发
        semaphore = asyncio.Semaphore(self.concurrent_warmup_limit)
        
        async def execute_single_task(task: WarmupTask) -> Dict[str, Any]:
            async with semaphore:
                return await self._execute_warmup_task(task)
        
        # 并发执行所有任务
        results = await asyncio.gather(
            *[execute_single_task(task) for task in sorted_tasks],
            return_exceptions=True
        )
        
        # 处理异常结果
        final_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                final_results.append({
                    "task_key": sorted_tasks[i].key,
                    "success": False,
                    "error": str(result)
                })
            else:
                final_results.append(result)
        
        return final_results
    
    async def _execute_warmup_task(self, task: WarmupTask) -> Dict[str, Any]:
        """执行单个预热任务"""
        start_time = datetime.now()
        
        try:
            # 检查缓存是否已存在
            existing_value = self.cache_manager.get(task.key)
            if existing_value is not None:
                return {
                    "task_key": task.key,
                    "success": True,
                    "action": "cache_hit",
                    "execution_time": 0.0
                }
            
            # 执行预热函数
            warmup_func = getattr(self, task.task_func)
            data = await warmup_func(**task.params)
            
            # 存储到缓存
            success = self.cache_manager.set(
                key=task.key,
                value=data,
                ttl=task.ttl,
                tags=task.tags
            )
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            return {
                "task_key": task.key,
                "success": success,
                "action": "warmed",
                "execution_time": execution_time,
                "data_size": len(json.dumps(data, ensure_ascii=False)) if data else 0
            }
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            self.warmup_stats["warmup_errors"] += 1
            
            logger.error(f"❌ 预热任务失败 {task.key}: {e}")
            
            return {
                "task_key": task.key,
                "success": False,
                "action": "error",
                "error": str(e),
                "execution_time": execution_time
            }
    
    # 具体的预热函数实现
    async def warm_user_profile(self, user_id: str) -> Dict[str, Any]:
        """预热用户基础信息"""
        # 这里应该调用用户服务获取数据
        # 由于没有具体的服务实现，返回模拟数据
        return {
            "user_id": user_id,
            "username": f"user_{user_id}",
            "grade_level": "初二",
            "subjects": ["数学", "物理", "化学"],
            "learning_style": "visual",
            "preferences": {
                "difficulty_level": "medium",
                "study_time": "evening"
            },
            "cached_at": datetime.now().isoformat()
        }
    
    async def warm_learning_dashboard(self, user_id: str) -> Dict[str, Any]:
        """预热学习仪表板数据"""
        # 模拟仪表板数据
        return {
            "user_id": user_id,
            "total_study_time": 12800,  # 秒
            "completed_sessions": 45,
            "active_courses": 6,
            "recent_progress": [
                {"date": "2025-01-19", "minutes": 45, "score": 85},
                {"date": "2025-01-18", "minutes": 60, "score": 92},
                {"date": "2025-01-17", "minutes": 30, "score": 78}
            ],
            "performance_trends": {
                "math": {"score": 88, "trend": "up"},
                "physics": {"score": 82, "trend": "stable"},
                "chemistry": {"score": 75, "trend": "down"}
            },
            "cached_at": datetime.now().isoformat()
        }
    
    async def warm_learning_progress(self, user_id: str) -> Dict[str, Any]:
        """预热学习进度数据"""
        return {
            "user_id": user_id,
            "overall_progress": 68.5,
            "subject_progress": {
                "数学": {"progress": 75.2, "last_session": "2025-01-19"},
                "物理": {"progress": 62.8, "last_session": "2025-01-18"},
                "化学": {"progress": 58.3, "last_session": "2025-01-17"}
            },
            "knowledge_points": {
                "mastered": 156,
                "learning": 23,
                "not_started": 45
            },
            "achievements": [
                {"name": "连续学习7天", "unlocked_at": "2025-01-15"},
                {"name": "数学达人", "unlocked_at": "2025-01-12"}
            ],
            "cached_at": datetime.now().isoformat()
        }
    
    async def warm_recommendations(self, user_id: str, limit: int = 20) -> Dict[str, Any]:
        """预热个性化推荐"""
        return {
            "user_id": user_id,
            "recommendations": [
                {
                    "id": f"rec_{i}",
                    "type": "course",
                    "title": f"推荐课程 {i}",
                    "subject": ["数学", "物理", "化学"][i % 3],
                    "difficulty": ["easy", "medium", "hard"][i % 3],
                    "match_score": 95 - i * 2,
                    "reason": f"基于你在{['数学', '物理', '化学'][i % 3]}的表现"
                }
                for i in range(limit)
            ],
            "personalization_factors": {
                "learning_style": "visual",
                "preferred_difficulty": "medium",
                "strong_subjects": ["数学"],
                "improvement_areas": ["化学"]
            },
            "cached_at": datetime.now().isoformat()
        }
    
    async def warm_ai_chat_history(self, user_id: str, topics: List[str]) -> Dict[str, Any]:
        """预热AI对话历史"""
        return {
            "user_id": user_id,
            "recent_topics": topics,
            "chat_summary": {
                "total_conversations": 28,
                "favorite_subjects": ["数学", "物理"],
                "common_questions": [
                    "如何解二次方程？",
                    "物理公式推导",
                    "化学平衡原理"
                ]
            },
            "ai_preferences": {
                "response_style": "detailed",
                "explanation_level": "intermediate"
            },
            "cached_at": datetime.now().isoformat()
        }
    
    async def warm_course_data(self, user_id: str, course_id: str) -> Dict[str, Any]:
        """预热课程数据"""
        return {
            "course_id": course_id,
            "user_id": user_id,
            "course_info": {
                "title": f"课程 {course_id}",
                "subject": "数学",
                "grade_level": "初二",
                "total_lessons": 24,
                "completed_lessons": 18
            },
            "user_progress": {
                "progress_percentage": 75.0,
                "current_lesson": 19,
                "estimated_completion": "2025-02-15",
                "study_streak": 5
            },
            "recent_activities": [
                {"lesson_id": "lesson_18", "completed_at": "2025-01-19", "score": 88},
                {"lesson_id": "lesson_17", "completed_at": "2025-01-18", "score": 92}
            ],
            "cached_at": datetime.now().isoformat()
        }
    
    async def warm_user_preferences(self, user_id: str) -> Dict[str, Any]:
        """预热用户偏好设置"""
        return {
            "user_id": user_id,
            "ui_preferences": {
                "theme": "light",
                "language": "zh-CN",
                "timezone": "Asia/Shanghai"
            },
            "learning_preferences": {
                "session_duration": 45,  # 分钟
                "break_reminder": True,
                "difficulty_auto_adjust": True,
                "ai_assistance_level": "medium"
            },
            "notification_preferences": {
                "daily_reminder": True,
                "progress_reports": True,
                "achievement_notifications": True
            },
            "cached_at": datetime.now().isoformat()
        }
    
    async def _cleanup_warmup_marker(self, user_id: str):
        """清理预热标记 (1小时后)"""
        await asyncio.sleep(self.warmup_cooldown)
        self.recently_warmed_users.discard(user_id)
    
    async def warm_system_cache(self) -> Dict[str, Any]:
        """系统启动时预热公共缓存"""
        logger.info("🔥 开始系统缓存预热")
        start_time = datetime.now()
        
        system_tasks = [
            self._warm_popular_courses(),
            self._warm_ai_prompts(),
            self._warm_system_config(),
            self._warm_knowledge_graph()
        ]
        
        results = await asyncio.gather(*system_tasks, return_exceptions=True)
        
        elapsed_time = (datetime.now() - start_time).total_seconds()
        
        summary = {
            "system_warmup_completed": True,
            "tasks_completed": len([r for r in results if not isinstance(r, Exception)]),
            "tasks_failed": len([r for r in results if isinstance(r, Exception)]),
            "warmup_time": f"{elapsed_time:.2f}s",
            "timestamp": start_time.isoformat()
        }
        
        logger.info(f"✅ 系统缓存预热完成: {summary}")
        return summary
    
    async def _warm_popular_courses(self):
        """预热热门课程"""
        popular_courses = {
            "popular_courses": [
                {"id": f"course_{i}", "title": f"热门课程 {i}", "subject": "数学", "enrollment": 1000 - i * 50}
                for i in range(1, 21)
            ],
            "cached_at": datetime.now().isoformat()
        }
        
        self.cache_manager.set(
            "system:popular_courses",
            popular_courses,
            ttl=7200,  # 2小时
            tags=["system", "courses"]
        )
    
    async def _warm_ai_prompts(self):
        """预热AI提示模板"""
        ai_prompts = {
            "system_prompts": {
                "math_tutor": "你是一个专业的数学导师...",
                "physics_tutor": "你是一个专业的物理导师...",
                "chemistry_tutor": "你是一个专业的化学导师..."
            },
            "cached_at": datetime.now().isoformat()
        }
        
        self.cache_manager.set(
            "system:ai_prompts",
            ai_prompts,
            ttl=86400,  # 24小时
            tags=["system", "ai"]
        )
    
    async def _warm_system_config(self):
        """预热系统配置"""
        system_config = {
            "supported_grades": settings.SUPPORTED_GRADES,
            "supported_subjects": settings.SUPPORTED_SUBJECTS,
            "learning_style_weights": settings.LEARNING_STYLE_WEIGHTS,
            "version": settings.VERSION,
            "cached_at": datetime.now().isoformat()
        }
        
        self.cache_manager.set(
            "system:config",
            system_config,
            ttl=86400,  # 24小时
            tags=["system", "config"]
        )
    
    async def _warm_knowledge_graph(self):
        """预热知识图谱数据"""
        knowledge_graph = {
            "subjects": {
                "数学": {"knowledge_points": 280, "relationships": 450},
                "物理": {"knowledge_points": 220, "relationships": 380},
                "化学": {"knowledge_points": 180, "relationships": 290}
            },
            "difficulty_levels": ["easy", "medium", "hard"],
            "cached_at": datetime.now().isoformat()
        }
        
        self.cache_manager.set(
            "system:knowledge_graph",
            knowledge_graph,
            ttl=43200,  # 12小时
            tags=["system", "knowledge"]
        )
    
    def get_warmup_stats(self) -> Dict[str, Any]:
        """获取预热统计信息"""
        return {
            **self.warmup_stats,
            "recently_warmed_users_count": len(self.recently_warmed_users),
            "cache_stats": self.cache_manager.get_stats()
        }


# 全局缓存预热器实例
cache_warmer = CacheWarmer(cache_manager)


# 便捷函数
async def warm_user_cache(user_id: str, user_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """便捷的用户缓存预热函数"""
    return await cache_warmer.warm_user_cache_on_login(user_id, user_context)


async def warm_system_cache() -> Dict[str, Any]:
    """便捷的系统缓存预热函数"""
    return await cache_warmer.warm_system_cache()


# 自动预热任务
async def auto_warmup_task():
    """定期自动预热热门数据"""
    while True:
        try:
            # 每2小时刷新一次系统缓存
            await cache_warmer.warm_system_cache()
            await asyncio.sleep(7200)  # 2小时
        except Exception as e:
            logger.error(f"自动预热任务错误: {e}")
            await asyncio.sleep(600)  # 10分钟后重试


# 初始化提示
logger.info("🔥 缓存预热系统已加载")
logger.info(f"   - 并发预热限制: {cache_warmer.concurrent_warmup_limit}")
logger.info(f"   - 预热冷却时间: {cache_warmer.warmup_cooldown}s")
logger.info(f"   - 智能预热: 启用")