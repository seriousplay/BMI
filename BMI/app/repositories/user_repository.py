"""
用户仓库类
User Repository Classes
"""

from typing import Optional, List, Dict, Any
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload

from app.models import User, UserProfile, UserSession, UserRole, UserStatus
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """用户仓库类"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(User, session)
    
    async def get_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        return await self.get_by_field("username", username)
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        return await self.get_by_field("email", email)
    
    async def get_by_phone(self, phone: str) -> Optional[User]:
        """根据手机号获取用户"""
        return await self.get_by_field("phone", phone)
    
    async def get_with_profile(self, user_id: UUID) -> Optional[User]:
        """获取用户及其档案信息"""
        stmt = select(User).where(
            and_(
                User.id == user_id,
                User.is_deleted == False
            )
        ).options(selectinload(User.profile))
        
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    
    async def search_users(
        self,
        search_term: str,
        role: Optional[UserRole] = None,
        status: Optional[UserStatus] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """搜索用户"""
        stmt = select(User).where(User.is_deleted == False)
        
        # 搜索条件
        if search_term:
            search_conditions = or_(
                User.username.ilike(f"%{search_term}%"),
                User.email.ilike(f"%{search_term}%"),
                User.full_name.ilike(f"%{search_term}%"),
                User.nickname.ilike(f"%{search_term}%")
            )
            stmt = stmt.where(search_conditions)
        
        # 角色过滤
        if role:
            stmt = stmt.where(User.role == role)
        
        # 状态过滤
        if status:
            stmt = stmt.where(User.status == status)
        
        stmt = stmt.offset(skip).limit(limit).order_by(User.created_at.desc())
        
        result = await self.session.execute(stmt)
        return result.scalars().all()
    
    async def get_users_by_role(
        self,
        role: UserRole,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """根据角色获取用户列表"""
        return await self.get_multi(skip=skip, limit=limit, role=role)
    
    async def get_users_by_school(
        self,
        school_name: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """根据学校获取用户列表"""
        return await self.get_multi(skip=skip, limit=limit, school_name=school_name)
    
    async def update_login_info(self, user_id: UUID, login_time: str, ip_address: str = None) -> bool:
        """更新登录信息"""
        user = await self.get(user_id)
        if not user:
            return False
        
        update_data = {
            "last_login_at": login_time,
            "login_count": user.login_count + 1
        }
        
        await self.update(user_id, update_data)
        return True
    
    async def change_password(self, user_id: UUID, new_password_hash: str) -> bool:
        """修改密码"""
        return await self.update(user_id, {"hashed_password": new_password_hash}) is not None
    
    async def verify_email(self, user_id: UUID) -> bool:
        """验证邮箱"""
        return await self.update(user_id, {"is_email_verified": True}) is not None
    
    async def verify_phone(self, user_id: UUID) -> bool:
        """验证手机号"""
        return await self.update(user_id, {"is_phone_verified": True}) is not None
    
    async def update_status(self, user_id: UUID, status: UserStatus) -> bool:
        """更新用户状态"""
        return await self.update(user_id, {"status": status}) is not None
    
    async def get_user_statistics(self) -> Dict[str, Any]:
        """获取用户统计信息"""
        # 总用户数
        total_users = await self.count()
        
        # 活跃用户数
        active_users = await self.count(status=UserStatus.ACTIVE)
        
        # 按角色统计
        role_stats = {}
        for role in UserRole:
            count = await self.count(role=role)
            role_stats[role.value] = count
        
        # 按状态统计
        status_stats = {}
        for status in UserStatus:
            count = await self.count(status=status)
            status_stats[status.value] = count
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "role_distribution": role_stats,
            "status_distribution": status_stats
        }


class UserProfileRepository(BaseRepository[UserProfile]):
    """用户档案仓库类"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(UserProfile, session)
    
    async def get_by_user_id(self, user_id: UUID) -> Optional[UserProfile]:
        """根据用户ID获取档案"""
        return await self.get_by_field("user_id", user_id)
    
    async def create_or_update_profile(
        self,
        user_id: UUID,
        profile_data: Dict[str, Any]
    ) -> UserProfile:
        """创建或更新用户档案"""
        existing_profile = await self.get_by_user_id(user_id)
        
        if existing_profile:
            # 更新现有档案
            await self.update(existing_profile.id, profile_data)
            return await self.get(existing_profile.id)
        else:
            # 创建新档案
            profile_data["user_id"] = user_id
            return await self.create(profile_data)


class UserSessionRepository(BaseRepository[UserSession]):
    """用户会话仓库类"""
    
    def __init__(self, session: AsyncSession):
        super().__init__(UserSession, session)
    
    async def get_by_token(self, session_token: str) -> Optional[UserSession]:
        """根据会话令牌获取会话"""
        return await self.get_by_field("session_token", session_token)
    
    async def get_active_sessions(self, user_id: UUID) -> List[UserSession]:
        """获取用户的活跃会话"""
        return await self.get_multi(user_id=user_id, is_active=True)
    
    async def deactivate_session(self, session_token: str) -> bool:
        """停用会话"""
        session = await self.get_by_token(session_token)
        if not session:
            return False
        
        await self.update(session.id, {"is_active": False})
        return True
    
    async def deactivate_user_sessions(self, user_id: UUID, exclude_token: str = None) -> int:
        """停用用户的所有会话（除了指定的令牌）"""
        sessions = await self.get_active_sessions(user_id)
        
        count = 0
        for session in sessions:
            if exclude_token and session.session_token == exclude_token:
                continue
            
            await self.update(session.id, {"is_active": False})
            count += 1
        
        return count
    
    async def cleanup_expired_sessions(self) -> int:
        """清理过期的会话"""
        from datetime import datetime
        
        current_time = datetime.utcnow().isoformat()
        
        # 这里需要根据具体的时间格式来实现
        # 暂时返回0，实际实现时需要查询expires_at < current_time的会话
        expired_sessions = await self.execute_raw_query(
            "SELECT id FROM user_sessions WHERE expires_at < :current_time AND is_active = true",
            {"current_time": current_time}
        )
        
        count = 0
        for session_data in expired_sessions:
            await self.update(session_data["id"], {"is_active": False})
            count += 1
        
        return count
    
    async def get_session_statistics(self, user_id: UUID = None) -> Dict[str, Any]:
        """获取会话统计信息"""
        if user_id:
            # 特定用户的会话统计
            total_sessions = await self.count(user_id=user_id)
            active_sessions = await self.count(user_id=user_id, is_active=True)
        else:
            # 全局会话统计
            total_sessions = await self.count()
            active_sessions = await self.count(is_active=True)
        
        return {
            "total_sessions": total_sessions,
            "active_sessions": active_sessions
        }