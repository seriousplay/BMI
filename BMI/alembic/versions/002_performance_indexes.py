"""Performance optimization indexes

Revision ID: 002_performance_indexes
Revises: 001_initial_schema
Create Date: 2025-01-19 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '002_performance_indexes'
down_revision = '001_initial_schema'
branch_labels = None
depends_on = None


def upgrade():
    """升级：添加性能优化索引"""
    
    # 1. 学习会话表性能索引
    # 用户+课程+状态复合索引 (最高频查询)
    op.create_index(
        'idx_learning_sessions_user_course_status',
        'learning_sessions',
        ['user_id', 'course_id', 'status'],
        postgresql_concurrently=True
    )
    
    # 用户+状态+创建时间索引 (仪表板查询)
    op.create_index(
        'idx_learning_sessions_user_status_time',
        'learning_sessions',
        ['user_id', 'status', 'created_at'],
        postgresql_using='btree',
        postgresql_concurrently=True
    )
    
    # 进度百分比范围查询索引
    op.create_index(
        'idx_learning_sessions_progress_range',
        'learning_sessions',
        ['progress_percentage', 'user_id'],
        postgresql_where=sa.text('is_deleted = false'),
        postgresql_concurrently=True
    )
    
    # 2. 进度记录表性能索引
    # 用户+会话+时间复合索引
    op.create_index(
        'idx_progress_records_user_session_time',
        'progress_records',
        ['user_id', 'learning_session_id', 'created_at'],
        postgresql_concurrently=True
    )
    
    # 内容项+行为类型索引 (学习分析)
    op.create_index(
        'idx_progress_records_content_action',
        'progress_records',
        ['content_item_id', 'action_type', 'completion_status'],
        postgresql_concurrently=True
    )
    
    # 知识点+用户索引 (知识图谱)
    op.create_index(
        'idx_progress_records_knowledge_user',
        'progress_records',
        ['knowledge_point_id', 'user_id', 'score'],
        postgresql_where=sa.text('score IS NOT NULL'),
        postgresql_concurrently=True
    )
    
    # 3. JSONB字段GIN索引
    # 学习分析数据GIN索引
    op.create_index(
        'idx_learning_sessions_analytics_gin',
        'learning_sessions',
        ['learning_analytics'],
        postgresql_using='gin',
        postgresql_concurrently=True
    )
    
    # 交互数据GIN索引
    op.create_index(
        'idx_learning_sessions_interaction_gin',
        'learning_sessions',
        ['interaction_data'],
        postgresql_using='gin',
        postgresql_concurrently=True
    )
    
    # 进度记录上下文数据GIN索引
    op.create_index(
        'idx_progress_records_context_gin',
        'progress_records',
        ['context_data'],
        postgresql_using='gin',
        postgresql_concurrently=True
    )
    
    # 4. 评估表索引
    # 用户+课程+类型+分数索引
    op.create_index(
        'idx_assessments_user_course_type_score',
        'assessments',
        ['user_id', 'course_id', 'assessment_type', 'score'],
        postgresql_concurrently=True
    )
    
    # 是否通过+分数索引 (统计查询)
    op.create_index(
        'idx_assessments_passed_score',
        'assessments',
        ['is_passed', 'percentage_score'],
        postgresql_where=sa.text('is_passed IS NOT NULL'),
        postgresql_concurrently=True
    )
    
    # 5. 学习目标表索引
    # 用户+目标类型+状态索引
    op.create_index(
        'idx_learning_goals_user_type_achieved',
        'learning_goals',
        ['user_id', 'goal_type', 'is_achieved'],
        postgresql_concurrently=True
    )
    
    # 目标日期范围索引 (到期提醒)
    op.create_index(
        'idx_learning_goals_target_date_range',
        'learning_goals',
        ['target_date', 'is_achieved'],
        postgresql_where=sa.text('is_achieved = false'),
        postgresql_concurrently=True
    )
    
    # 6. 用户表性能索引 (如果存在)
    # 邮箱唯一索引
    try:
        op.create_index(
            'idx_users_email_active',
            'users',
            ['email'],
            unique=True,
            postgresql_where=sa.text('is_deleted = false'),
            postgresql_concurrently=True
        )
    except:
        pass  # 如果用户表不存在则跳过
    
    # 7. AI会话表索引 (如果存在)
    try:
        # 用户+创建时间索引 (会话历史)
        op.create_index(
            'idx_ai_sessions_user_time',
            'ai_sessions',
            ['user_id', 'created_at'],
            postgresql_concurrently=True
        )
        
        # 会话状态索引
        op.create_index(
            'idx_ai_sessions_status',
            'ai_sessions',
            ['status', 'updated_at'],
            postgresql_concurrently=True
        )
    except:
        pass  # 如果AI会话表不存在则跳过


def downgrade():
    """降级：删除性能优化索引"""
    
    # 删除所有创建的索引
    indexes_to_drop = [
        'idx_learning_sessions_user_course_status',
        'idx_learning_sessions_user_status_time',
        'idx_learning_sessions_progress_range',
        'idx_progress_records_user_session_time',
        'idx_progress_records_content_action',
        'idx_progress_records_knowledge_user',
        'idx_learning_sessions_analytics_gin',
        'idx_learning_sessions_interaction_gin',
        'idx_progress_records_context_gin',
        'idx_assessments_user_course_type_score',
        'idx_assessments_passed_score',
        'idx_learning_goals_user_type_achieved',
        'idx_learning_goals_target_date_range',
        'idx_users_email_active',
        'idx_ai_sessions_user_time',
        'idx_ai_sessions_status'
    ]
    
    for index_name in indexes_to_drop:
        try:
            op.drop_index(index_name, postgresql_concurrently=True)
        except:
            pass  # 忽略不存在的索引