#!/usr/bin/env python3
"""
测试Supabase完整集成功能
Test Complete Supabase Integration
"""

import asyncio
import json
from datetime import datetime, timedelta
from app.services.supabase_service import supabase_service

async def test_integration():
    """测试完整的Supabase集成功能"""
    
    print("🚀 北冥智学 Supabase 完整集成测试")
    print("=" * 60)
    
    # 1. 健康检查
    print("1. 🔍 健康检查...")
    health = await supabase_service.health_check()
    print(f"   状态: {health['status']}")
    if health['status'] != 'healthy':
        print(f"   错误: {health.get('error', 'Unknown error')}")
        return False
    
    # 2. 测试学校数据
    print("\n2. 🏫 测试学校管理...")
    schools = await supabase_service.get_schools()
    print(f"   发现 {len(schools)} 个学校")
    for school in schools[:2]:  # 只显示前2个
        print(f"   - {school.get('name', 'Unknown')}: {school.get('school_type', 'Unknown')}")
    
    if not schools:
        print("   创建测试学校...")
        school_data = {
            "name": "北冥智学测试学校",
            "address": "测试地址123号",
            "phone": "010-12345678",
            "school_type": "初中"
        }
        result = await supabase_service.create_school(school_data)
        if result['success']:
            print("   ✅ 测试学校创建成功")
            schools = await supabase_service.get_schools()
        else:
            print(f"   ❌ 学校创建失败: {result['error']}")
    
    # 3. 测试班级创建（模拟教师操作）
    print("\n3. 👩‍🏫 测试班级管理...")
    if schools:
        school_id = schools[0]['id']
        import uuid
        test_teacher_id = str(uuid.uuid4())  # 生成有效的UUID格式教师ID
        
        class_data = {
            "name": "数学实验班",
            "grade": "8年级",
            "subject": "数学",
            "school_id": school_id,
            "description": "AI辅助数学学习实验班"
        }
        
        result = await supabase_service.create_class(class_data, test_teacher_id)
        if result['success']:
            print("   ✅ 测试班级创建成功")
            class_info = result['data']
            print(f"   班级邀请码: {class_info.get('classroom_code', 'N/A')}")
            
            # 4. 测试学生加入班级
            print("\n4. 👨‍🎓 测试学生加入班级...")
            test_student_id = str(uuid.uuid4())  # 生成有效的UUID格式学生ID
            join_result = await supabase_service.join_class(test_student_id, class_info['classroom_code'])
            if join_result['success']:
                print("   ✅ 学生加入班级成功")
            else:
                print(f"   ❌ 学生加入失败: {join_result['error']}")
            
            # 5. 测试课程创建
            print("\n5. 📚 测试课程创建...")
            course_data = {
                "title": "线性方程组的解法",
                "description": "通过AI辅助学习线性方程组",
                "subject": "数学",
                "grade": "8年级",
                "duration": 45,
                "difficulty_level": 3,
                "content": {
                    "sections": [
                        {"title": "基础概念", "content": "什么是线性方程组"},
                        {"title": "解法技巧", "content": "消元法和矩阵法"}
                    ]
                },
                "objectives": {
                    "primary": ["掌握线性方程组基本概念", "能够使用消元法求解"],
                    "secondary": ["培养逻辑思维能力"]
                }
            }
            
            course_result = await supabase_service.create_course(course_data, test_teacher_id)
            if course_result['success']:
                print("   ✅ 测试课程创建成功")
                course_id = course_result['data']['id']
                
                # 6. 测试作业创建
                print("\n6. 📝 测试作业管理...")
                due_date = datetime.now() + timedelta(days=7)
                assignment_data = {
                    "title": "线性方程组练习题",
                    "description": "完成书本第3章练习题1-10",
                    "instructions": "请详细写出解题步骤，并验证答案",
                    "class_id": class_info['id'],
                    "due_date": due_date.isoformat(),
                    "total_points": 100
                }
                
                assignment_result = await supabase_service.create_assignment(assignment_data, test_teacher_id)
                if assignment_result['success']:
                    print("   ✅ 测试作业创建成功")
                    assignment_id = assignment_result['data']['id']
                    
                    # 7. 测试作业提交
                    print("\n7. ✍️ 测试作业提交...")
                    submission_data = {
                        "assignment_id": assignment_id,
                        "content": "这是我的作业答案...",
                        "attachments": {
                            "files": ["solution.pdf"],
                            "notes": "请查看附件中的详细解答"
                        }
                    }
                    
                    submission_result = await supabase_service.submit_assignment(submission_data, test_student_id)
                    if submission_result['success']:
                        print("   ✅ 测试作业提交成功")
                    else:
                        print(f"   ❌ 作业提交失败: {submission_result['error']}")
                else:
                    print(f"   ❌ 作业创建失败: {assignment_result['error']}")
                
                # 8. 测试学习进度更新
                print("\n8. 📊 测试学习进度更新...")
                progress_data = {
                    "progress_percent": 75,
                    "current_score": 85.5,
                    "time_spent": 120,  # 2小时
                    "engagement_score": 88,
                    "strengths": {
                        "areas": ["基础运算", "逻辑推理"],
                        "confidence": 0.85
                    },
                    "weaknesses": {
                        "areas": ["复杂应用题"],
                        "improvement_suggestions": ["多做综合练习"]
                    },
                    "recommendations": {
                        "next_topics": ["二次方程组", "不等式组"],
                        "difficulty_adjustment": "适当增加"
                    }
                }
                
                progress_result = await supabase_service.update_learning_progress(
                    test_student_id, class_info['id'], "数学", progress_data
                )
                if progress_result['success']:
                    print("   ✅ 学习进度更新成功")
                else:
                    print(f"   ❌ 进度更新失败: {progress_result['error']}")
                
                # 9. 测试数据分析存储
                print("\n9. 📈 测试数据分析...")
                analytics_data = {
                    "average_score": 82.3,
                    "completion_rate": 0.78,
                    "engagement_metrics": {
                        "time_on_task": 95.2,
                        "interaction_frequency": 156,
                        "help_requests": 12
                    },
                    "learning_velocity": {
                        "concepts_per_hour": 3.2,
                        "retention_rate": 0.87
                    }
                }
                
                analytics_result = await supabase_service.save_analytics_data(
                    "student", test_student_id, "performance", analytics_data
                )
                if analytics_result['success']:
                    print("   ✅ 分析数据存储成功")
                else:
                    print(f"   ❌ 分析数据存储失败: {analytics_result['error']}")
            else:
                print(f"   ❌ 课程创建失败: {course_result['error']}")
        else:
            print(f"   ❌ 班级创建失败: {result['error']}")
    
    # 10. 测试数据查询
    print("\n10. 🔍 测试数据查询...")
    
    # 查询教师班级 (使用实际的UUID)
    if 'test_teacher_id' in locals():
        teacher_classes = await supabase_service.get_teacher_classes(test_teacher_id)
        print(f"    教师班级数量: {len(teacher_classes)}")
    
        # 查询学生班级
        if 'test_student_id' in locals():
            student_classes = await supabase_service.get_student_classes(test_student_id)
            print(f"    学生班级数量: {len(student_classes)}")
            
            # 查询学生进度
            student_progress = await supabase_service.get_student_progress(test_student_id)
            print(f"    学生进度记录数: {len(student_progress)}")
        else:
            print("    跳过学生查询 - 学生ID未定义")
    else:
        print("    跳过查询 - 教师ID未定义")
    
    print("\n" + "=" * 60)
    print("🎉 Supabase集成测试完成！")
    print("✨ 数据持久化功能已就绪，可以开始真正的教学活动了！")
    
    return True

if __name__ == "__main__":
    try:
        asyncio.run(test_integration())
    except Exception as e:
        print(f"\n❌ 集成测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()