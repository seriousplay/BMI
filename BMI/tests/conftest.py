"""
北冥智学测试配置
Pytest配置和共享fixtures - 简化版
"""

import asyncio
import os
import sys
from typing import AsyncGenerator, Generator
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """创建事件循环用于整个测试会话"""
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()


# 测试用户数据
@pytest.fixture
def test_user_data():
    """测试用户数据"""
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpassword123",
        "real_name": "测试用户",
        "role": "student"
    }


@pytest.fixture  
def test_teacher_data():
    """测试教师数据"""
    return {
        "username": "teacher",
        "email": "teacher@example.com", 
        "password": "teacherpass123",
        "real_name": "张老师",
        "role": "teacher"
    }


# Agent测试相关fixtures
@pytest.fixture
def mock_openai_client():
    """Mock OpenAI客户端"""
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = "这是一个测试回复"
    mock_client.chat.completions.create.return_value = mock_response
    return mock_client


@pytest.fixture
def mock_anthropic_client():
    """Mock Anthropic Claude客户端"""
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.content = [MagicMock()]
    mock_response.content[0].text = "这是一个测试回复"
    mock_client.messages.create.return_value = mock_response
    return mock_client


@pytest.fixture
def sample_student_data():
    """示例学生数据"""
    return {
        "id": 1,
        "name": "小明",
        "grade": "初二",
        "learning_style": "visual",
        "interests": ["数学", "科学"],
        "current_level": "intermediate",
        "learning_goals": ["提高数学成绩", "培养科学兴趣"]
    }


@pytest.fixture
def sample_teacher_data():
    """示例教师数据"""
    return {
        "id": 1,
        "name": "张老师",
        "subject": "数学",
        "grade_levels": ["初一", "初二"],
        "experience_years": 5,
        "teaching_style": "interactive"
    }


@pytest.fixture
def sample_course_data():
    """示例课程数据"""
    return {
        "id": 1,
        "title": "初二数学 - 几何基础",
        "subject": "数学",
        "grade": "初二",
        "difficulty": "intermediate",
        "duration": 45,
        "objectives": ["理解几何基本概念", "掌握面积计算"],
        "materials": ["教科书", "练习册", "几何工具"]
    }


@pytest.fixture
def sample_ai_response():
    """示例AI响应数据"""
    return {
        "analysis": "基于学生表现分析",
        "recommendations": [
            "建议加强基础练习",
            "推荐相关学习资源",
            "安排个性化辅导"
        ],
        "next_steps": [
            "完成基础评估测试",
            "制定个性化学习计划",
            "开始辅导课程"
        ],
        "confidence": 0.85
    }


# 测试环境配置
@pytest.fixture(autouse=True)
def setup_test_environment():
    """设置测试环境"""
    # 设置测试环境变量
    os.environ["TESTING"] = "true"
    os.environ["SECRET_KEY"] = "test-secret-key"
    os.environ["OPENAI_API_KEY"] = "test-openai-key"
    os.environ["ANTHROPIC_API_KEY"] = "test-anthropic-key"
    
    yield
    
    # 清理环境变量
    test_vars = ["TESTING", "SECRET_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"]
    for var in test_vars:
        if var in os.environ:
            del os.environ[var]


# 性能测试fixtures
@pytest.fixture
def performance_timer():
    """性能计时器"""
    import time
    
    class Timer:
        def __init__(self):
            self.start_time = None
            self.end_time = None
        
        def start(self):
            self.start_time = time.time()
            return self
        
        def stop(self):
            self.end_time = time.time()
            return self
        
        @property
        def elapsed(self):
            if self.start_time and self.end_time:
                return self.end_time - self.start_time
            return None
    
    return Timer()


# 标记定义
pytestmark = [
    pytest.mark.asyncio,
]


# 全局测试配置
def pytest_configure(config):
    """Pytest配置"""
    config.addinivalue_line(
        "markers", "slow: 标记为慢速测试"
    )
    config.addinivalue_line(
        "markers", "integration: 标记为集成测试"
    )
    config.addinivalue_line(
        "markers", "unit: 标记为单元测试"
    )
    config.addinivalue_line(
        "markers", "agent: 标记为Agent功能测试"
    )
    config.addinivalue_line(
        "markers", "ai: 标记为需要AI模型访问的测试"
    )


def pytest_collection_modifyitems(config, items):
    """修改测试收集项"""
    # 自动为不同目录的测试添加标记
    for item in items:
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        elif "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "agents" in str(item.fspath):
            item.add_marker(pytest.mark.agent)
        elif "e2e" in str(item.fspath):
            item.add_marker(pytest.mark.slow)


# 异步测试配置
pytest_plugins = ["pytest_asyncio"]