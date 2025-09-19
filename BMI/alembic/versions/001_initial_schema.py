"""Initial database schema

Revision ID: 001_initial_schema
Revises: 
Create Date: 2025-09-11 14:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create initial database schema for 北冥智学"""
    
    # 创建枚举类型
    # 用户角色枚举
    user_role_enum = postgresql.ENUM(
        'student', 'teacher', 'parent', 'admin', 'super_admin',
        name='userrole',
        create_type=False
    )
    user_role_enum.create(op.get_bind(), checkfirst=True)
    
    # 用户状态枚举
    user_status_enum = postgresql.ENUM(
        'active', 'inactive', 'suspended', 'banned',
        name='userstatus',
        create_type=False
    )
    user_status_enum.create(op.get_bind(), checkfirst=True)
    
    # 年级枚举
    grade_level_enum = postgresql.ENUM(
        'grade_1', 'grade_2', 'grade_3', 'grade_4', 'grade_5', 'grade_6',
        'grade_7', 'grade_8', 'grade_9', 'grade_10', 'grade_11', 'grade_12',
        name='gradelevel',
        create_type=False
    )
    grade_level_enum.create(op.get_bind(), checkfirst=True)
    
    # 学科枚举
    subject_enum = postgresql.ENUM(
        'chinese', 'math', 'english', 'physics', 'chemistry', 'biology',
        'history', 'geography', 'politics', 'science', 'information_technology',
        'art', 'music', 'physical_education',
        name='subject',
        create_type=False
    )
    subject_enum.create(op.get_bind(), checkfirst=True)
    
    # 难度等级枚举
    difficulty_level_enum = postgresql.ENUM(
        'beginner', 'elementary', 'intermediate', 'advanced', 'expert',
        name='difficultylevel',
        create_type=False
    )
    difficulty_level_enum.create(op.get_bind(), checkfirst=True)
    
    # 课程状态枚举
    course_status_enum = postgresql.ENUM(
        'draft', 'published', 'archived', 'suspended',
        name='coursestatus',
        create_type=False
    )
    course_status_enum.create(op.get_bind(), checkfirst=True)
    
    # 内容类型枚举
    content_type_enum = postgresql.ENUM(
        'text', 'video', 'audio', 'image', 'interactive', 'quiz', 'exercise',
        name='contenttype',
        create_type=False
    )
    content_type_enum.create(op.get_bind(), checkfirst=True)
    
    # 会话状态枚举
    session_status_enum = postgresql.ENUM(
        'started', 'in_progress', 'paused', 'completed', 'abandoned',
        name='sessionstatus',
        create_type=False
    )
    session_status_enum.create(op.get_bind(), checkfirst=True)
    
    # 表现水平枚举
    performance_level_enum = postgresql.ENUM(
        'excellent', 'good', 'average', 'below_average', 'poor',
        name='performancelevel',
        create_type=False
    )
    performance_level_enum.create(op.get_bind(), checkfirst=True)
    
    # AI提供商枚举
    ai_provider_enum = postgresql.ENUM(
        'qwen', 'deepseek', 'openai', 'anthropic', 'baidu', 'zhipu', 'moonshot',
        name='aiprovider',
        create_type=False
    )
    ai_provider_enum.create(op.get_bind(), checkfirst=True)
    
    # AI会话类型枚举
    ai_session_type_enum = postgresql.ENUM(
        'tutoring', 'homework_help', 'qa', 'companion', 'assessment', 'creative', 'problem_solving',
        name='sessiontype',
        create_type=False
    )
    ai_session_type_enum.create(op.get_bind(), checkfirst=True)
    
    # 消息角色枚举
    message_role_enum = postgresql.ENUM(
        'user', 'assistant', 'system', 'tool',
        name='messagerole',
        create_type=False
    )
    message_role_enum.create(op.get_bind(), checkfirst=True)
    
    # 创建用户表
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, comment='唯一标识符'),
        sa.Column('username', sa.String(length=50), nullable=False, comment='用户名'),
        sa.Column('email', sa.String(length=100), nullable=False, comment='邮箱地址'),
        sa.Column('phone', sa.String(length=20), nullable=True, comment='手机号码'),
        sa.Column('hashed_password', sa.String(length=255), nullable=False, comment='加密密码'),
        sa.Column('full_name', sa.String(length=100), nullable=False, comment='真实姓名'),
        sa.Column('nickname', sa.String(length=50), nullable=True, comment='昵称'),
        sa.Column('avatar_url', sa.String(length=500), nullable=True, comment='头像URL'),
        sa.Column('gender', sa.String(length=10), nullable=True, comment='性别'),
        sa.Column('birth_date', sa.String(length=10), nullable=True, comment='出生日期'),
        sa.Column('role', user_role_enum, nullable=False, comment='用户角色'),
        sa.Column('status', user_status_enum, nullable=False, comment='用户状态'),
        sa.Column('grade_level', grade_level_enum, nullable=True, comment='年级水平'),
        sa.Column('school_name', sa.String(length=200), nullable=True, comment='学校名称'),
        sa.Column('preferences', postgresql.JSONB(astext_type=sa.Text()), nullable=True, comment='用户偏好设置'),
        sa.Column('learning_profile', postgresql.JSONB(astext_type=sa.Text()), nullable=True, comment='学习档案'),
        sa.Column('is_email_verified', sa.Boolean(), nullable=False, comment='邮箱是否已验证'),
        sa.Column('is_phone_verified', sa.Boolean(), nullable=False, comment='手机号是否已验证'),
        sa.Column('last_login_at', sa.String(length=30), nullable=True, comment='最后登录时间'),
        sa.Column('login_count', sa.Integer(), nullable=False, comment='登录次数'),
        sa.Column('created_by', postgresql.UUID(as_uuid=True), nullable=True, comment='创建者ID'),
        sa.Column('updated_by', postgresql.UUID(as_uuid=True), nullable=True, comment='更新者ID'),
        sa.Column('version', sa.String(length=50), nullable=False, comment='版本号'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False, comment='创建时间'),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False, comment='更新时间'),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, comment='是否已删除'),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True, comment='删除时间'),
        sa.PrimaryKeyConstraint('id', name='pk_users'),
        comment='用户基础信息表'
    )
    
    # 创建用户表的索引
    op.create_index('idx_user_created_at', 'users', ['created_at'])
    op.create_index('idx_user_grade_school', 'users', ['grade_level', 'school_name'])
    op.create_index('idx_user_role_status', 'users', ['role', 'status'])
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    op.create_index('ix_users_phone', 'users', ['phone'], unique=True)
    op.create_index('ix_users_username', 'users', ['username'], unique=True)
    
    # 创建用户档案表
    op.create_table(
        'user_profiles',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, comment='唯一标识符'),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False, comment='用户ID'),
        sa.Column('bio', sa.Text(), nullable=True, comment='个人简介'),
        sa.Column('interests', postgresql.JSONB(astext_type=sa.Text()), nullable=True, comment='兴趣爱好'),
        sa.Column('learning_goals', postgresql.JSONB(astext_type=sa.Text()), nullable=True, comment='学习目标'),
        sa.Column('learning_style', postgresql.JSONB(astext_type=sa.Text()), nullable=True, comment='学习风格'),
        sa.Column('address', sa.Text(), nullable=True, comment='详细地址'),
        sa.Column('emergency_contact', postgresql.JSONB(astext_type=sa.Text()), nullable=True, comment='紧急联系人'),
        sa.Column('education_history', postgresql.JSONB(astext_type=sa.Text()), nullable=True, comment='教育经历'),
        sa.Column('notification_settings', postgresql.JSONB(astext_type=sa.Text()), nullable=True, comment='通知设置'),
        sa.Column('privacy_settings', postgresql.JSONB(astext_type=sa.Text()), nullable=True, comment='隐私设置'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False, comment='创建时间'),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False, comment='更新时间'),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, comment='是否已删除'),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True, comment='删除时间'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], name='fk_user_profiles_user_id_users', ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name='pk_user_profiles'),
        sa.UniqueConstraint('user_id', name='uq_user_profiles_user_id'),
        comment='用户详细档案表'
    )
    
    # 创建用户会话表
    op.create_table(
        'user_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False, comment='唯一标识符'),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False, comment='用户ID'),
        sa.Column('session_token', sa.String(length=255), nullable=False, comment='会话令牌'),
        sa.Column('refresh_token', sa.String(length=255), nullable=True, comment='刷新令牌'),
        sa.Column('expires_at', sa.String(length=30), nullable=False, comment='过期时间'),
        sa.Column('device_info', postgresql.JSONB(astext_type=sa.Text()), nullable=True, comment='设备信息'),
        sa.Column('ip_address', sa.String(length=45), nullable=True, comment='IP地址'),
        sa.Column('user_agent', sa.Text(), nullable=True, comment='用户代理'),
        sa.Column('is_active', sa.Boolean(), nullable=False, comment='是否活跃'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False, comment='创建时间'),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False, comment='更新时间'),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, comment='是否已删除'),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True, comment='删除时间'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], name='fk_user_sessions_user_id_users', ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name='pk_user_sessions'),
        comment='用户会话表'
    )
    
    # 创建用户会话表的索引
    op.create_index('idx_session_expires', 'user_sessions', ['expires_at'])
    op.create_index('idx_session_token', 'user_sessions', ['session_token'])
    op.create_index('idx_session_user_active', 'user_sessions', ['user_id', 'is_active'])
    op.create_index('ix_user_sessions_refresh_token', 'user_sessions', ['refresh_token'], unique=True)
    op.create_index('ix_user_sessions_session_token', 'user_sessions', ['session_token'], unique=True)
    
    print("✅ 用户相关表创建完成")


def downgrade() -> None:
    """Drop initial database schema"""
    
    # 删除表 (按依赖关系逆序删除)
    op.drop_table('user_sessions')
    op.drop_table('user_profiles')
    op.drop_table('users')
    
    # 删除枚举类型
    op.execute('DROP TYPE IF EXISTS messagerole')
    op.execute('DROP TYPE IF EXISTS sessiontype')
    op.execute('DROP TYPE IF EXISTS aiprovider')
    op.execute('DROP TYPE IF EXISTS performancelevel')
    op.execute('DROP TYPE IF EXISTS sessionstatus')
    op.execute('DROP TYPE IF EXISTS contenttype')
    op.execute('DROP TYPE IF EXISTS coursestatus')
    op.execute('DROP TYPE IF EXISTS difficultylevel')
    op.execute('DROP TYPE IF EXISTS subject')
    op.execute('DROP TYPE IF EXISTS gradelevel')
    op.execute('DROP TYPE IF EXISTS userstatus')
    op.execute('DROP TYPE IF EXISTS userrole')
    
    print("✅ 数据库表删除完成")