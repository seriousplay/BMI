"""
示例单元测试
展示TDD和测试最佳实践
"""

import pytest
from unittest.mock import MagicMock, patch, AsyncMock


class TestExampleUserService:
    """示例用户服务测试类
    
    展示如何编写高质量的单元测试
    """
    
    def test_user_creation_success(self):
        """测试用户创建成功流程
        
        TDD Red-Green-Refactor示例:
        1. Red: 先写失败的测试
        2. Green: 写最少代码让测试通过  
        3. Refactor: 重构改进代码质量
        """
        # Arrange - 准备测试数据
        user_data = {
            "name": "小明",
            "email": "xiaoming@example.com",
            "grade": "初二",
            "age": 14
        }
        
        # 这里应该有实际的UserService实现
        # from app.services.user_service import UserService
        # user_service = UserService()
        
        # 临时使用Mock来展示测试结构
        user_service = MagicMock()
        expected_user = {"id": 1, **user_data}
        user_service.create_user.return_value = expected_user
        
        # Act - 执行被测试的操作
        result = user_service.create_user(user_data)
        
        # Assert - 验证结果
        assert result["id"] == 1
        assert result["name"] == "小明"
        assert result["email"] == "xiaoming@example.com"
        assert result["grade"] == "初二"
        user_service.create_user.assert_called_once_with(user_data)
    
    def test_user_creation_validation_error(self):
        """测试用户创建验证错误"""
        # Arrange
        invalid_user_data = {
            "name": "",  # 空名称应该失败
            "email": "invalid-email",  # 无效邮箱
            "age": -1  # 无效年龄
        }
        
        user_service = MagicMock()
        user_service.create_user.side_effect = ValueError("验证失败")
        
        # Act & Assert
        with pytest.raises(ValueError, match="验证失败"):
            user_service.create_user(invalid_user_data)
    
    @pytest.mark.parametrize("grade,expected_level", [
        ("小一", "primary"),
        ("小六", "primary"),
        ("初一", "junior"), 
        ("初三", "junior"),
        ("高一", "senior"),
        ("高三", "senior"),
    ])
    def test_grade_to_level_mapping(self, grade, expected_level):
        """测试年级到学段的映射
        
        使用参数化测试提高测试覆盖率
        """
        # Mock implementation
        def grade_to_level(grade_str):
            if grade_str.startswith("小"):
                return "primary"
            elif grade_str.startswith("初"):
                return "junior"
            elif grade_str.startswith("高"):
                return "senior"
            else:
                return "unknown"
        
        # Act
        result = grade_to_level(grade)
        
        # Assert
        assert result == expected_level
    
    @pytest.mark.asyncio
    async def test_async_user_update(self):
        """测试异步用户更新"""
        # Arrange
        user_id = 1
        update_data = {"name": "小明改名"}
        
        # Mock async service
        user_service = AsyncMock()
        user_service.update_user.return_value = {
            "id": user_id,
            "name": "小明改名",
            "updated_at": "2024-01-01T00:00:00"
        }
        
        # Act
        result = await user_service.update_user(user_id, update_data)
        
        # Assert
        assert result["id"] == user_id
        assert result["name"] == "小明改名"
        assert "updated_at" in result
        user_service.update_user.assert_called_once_with(user_id, update_data)
    
    def test_user_search_with_filters(self):
        """测试带过滤器的用户搜索"""
        # Arrange
        filters = {
            "grade": "初二",
            "subject_interest": "数学",
            "active": True
        }
        expected_users = [
            {"id": 1, "name": "小明", "grade": "初二"},
            {"id": 2, "name": "小红", "grade": "初二"}
        ]
        
        user_service = MagicMock()
        user_service.search_users.return_value = expected_users
        
        # Act
        result = user_service.search_users(filters)
        
        # Assert
        assert len(result) == 2
        assert all(user["grade"] == "初二" for user in result)
        user_service.search_users.assert_called_once_with(filters)
    
    @patch('builtins.open', new_callable=MagicMock)
    def test_user_export_to_file(self, mock_open):
        """测试用户数据导出到文件"""
        # Arrange
        users = [
            {"id": 1, "name": "小明"},
            {"id": 2, "name": "小红"}
        ]
        filename = "users_export.csv"
        
        # Mock file operations
        mock_file = MagicMock()
        mock_open.return_value.__enter__.return_value = mock_file
        
        # Mock export service
        export_service = MagicMock()
        export_service.export_users_to_csv.return_value = True
        
        # Act
        result = export_service.export_users_to_csv(users, filename)
        
        # Assert
        assert result is True
        export_service.export_users_to_csv.assert_called_once_with(users, filename)
    
    def test_user_service_integration_with_database(self, sync_session):
        """测试用户服务与数据库的集成
        
        使用测试数据库会话进行集成测试
        """
        # 这里应该有实际的数据库模型和服务
        # 当前使用Mock展示测试结构
        
        # Arrange
        user_data = {"name": "测试用户", "email": "test@example.com"}
        
        # Mock database operations
        mock_user_repo = MagicMock()
        mock_user_repo.create.return_value = {"id": 1, **user_data}
        
        # Act
        result = mock_user_repo.create(user_data)
        
        # Assert
        assert result["id"] == 1
        assert result["name"] == "测试用户"
        mock_user_repo.create.assert_called_once_with(user_data)
    
    def test_error_handling_and_logging(self):
        """测试错误处理和日志记录"""
        # Arrange
        user_service = MagicMock()
        user_service.get_user.side_effect = Exception("数据库连接失败")
        
        # Act & Assert
        with pytest.raises(Exception, match="数据库连接失败"):
            user_service.get_user(999)
    
    @pytest.mark.slow
    def test_performance_bulk_user_creation(self, performance_timer):
        """测试批量用户创建性能"""
        # Arrange
        users_data = [
            {"name": f"用户{i}", "email": f"user{i}@example.com"}
            for i in range(100)
        ]
        
        user_service = MagicMock()
        user_service.bulk_create_users.return_value = len(users_data)
        
        # Act
        timer = performance_timer.start()
        result = user_service.bulk_create_users(users_data)
        timer.stop()
        
        # Assert
        assert result == 100
        assert timer.elapsed < 1.0  # 应该在1秒内完成
    
    def test_user_data_validation_edge_cases(self):
        """测试用户数据验证的边界情况"""
        edge_cases = [
            {"name": "a" * 100, "email": "long@example.com"},  # 长名称
            {"name": "用户", "email": "unicode@测试.com"},  # Unicode邮箱
            {"name": "用户", "age": 0},  # 边界年龄
            {"name": "用户", "age": 18},  # 边界年龄
        ]
        
        validator = MagicMock()
        validator.validate_user_data.return_value = True
        
        for case in edge_cases:
            result = validator.validate_user_data(case)
            assert result is True
    
    def test_concurrent_user_operations(self):
        """测试并发用户操作"""
        import threading
        import time
        
        # Arrange
        user_service = MagicMock()
        results = []
        
        def create_user_thread(user_id):
            time.sleep(0.01)  # 模拟处理时间
            result = user_service.create_user({"id": user_id, "name": f"用户{user_id}"})
            results.append(result)
        
        user_service.create_user.side_effect = lambda data: data
        
        # Act
        threads = []
        for i in range(5):
            thread = threading.Thread(target=create_user_thread, args=(i,))
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # Assert
        assert len(results) == 5
        assert user_service.create_user.call_count == 5


class TestTDDExample:
    """TDD开发流程示例"""
    
    def test_calculate_learning_score_basic(self):
        """TDD示例: 计算学习分数
        
        Red: 先写失败的测试
        """
        # 假设我们要实现一个学习分数计算函数
        
        # Arrange
        learning_data = {
            "completed_exercises": 10,
            "total_exercises": 20,
            "correct_answers": 8,
            "time_spent": 30,  # 分钟
            "difficulty_level": "medium"
        }
        
        # 这个函数还不存在，应该导致测试失败
        # from app.utils.scoring import calculate_learning_score
        
        # Green: 实现最简单的版本让测试通过
        def calculate_learning_score(data):
            completion_rate = data["completed_exercises"] / data["total_exercises"]
            accuracy_rate = data["correct_answers"] / data["completed_exercises"]
            return completion_rate * accuracy_rate * 100
        
        # Act
        score = calculate_learning_score(learning_data)
        
        # Assert
        expected_score = (10/20) * (8/10) * 100  # 40分
        assert score == expected_score
        assert 0 <= score <= 100
    
    def test_learning_score_with_time_factor(self):
        """TDD示例: 添加时间因子
        
        Refactor: 改进算法考虑时间因素
        """
        learning_data = {
            "completed_exercises": 10,
            "total_exercises": 20, 
            "correct_answers": 8,
            "time_spent": 15,  # 快速完成应该加分
            "difficulty_level": "medium"
        }
        
        def calculate_learning_score_v2(data):
            completion_rate = data["completed_exercises"] / data["total_exercises"]
            accuracy_rate = data["correct_answers"] / data["completed_exercises"]
            
            # 时间因子：越快完成分数越高
            expected_time = data["completed_exercises"] * 2  # 假设每题2分钟
            time_factor = min(expected_time / data["time_spent"], 2.0)  # 最多2倍加成
            
            return completion_rate * accuracy_rate * time_factor * 100
        
        score = calculate_learning_score_v2(learning_data)
        
        # 由于快速完成，分数应该更高
        assert score > 40
        assert score <= 200  # 有时间加成上限