<template>
  <div class="personalized-learning-path">
    <!-- 头部标题区 -->
    <div class="path-header">
      <div class="header-left">
        <h3>
          <el-icon><RouteIcon /></el-icon>
          个性化学习路径
        </h3>
        <p class="subtitle">基于AI智能分析生成的专属学习推荐路径</p>
      </div>
      <div class="header-actions">
        <el-button type="primary" @click="generatePath" :loading="generating">
          <el-icon><MagicStickIcon /></el-icon>
          生成路径
        </el-button>
        <el-button @click="refreshPath" :loading="refreshing">
          <el-icon><RefreshIcon /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <!-- 学生选择区 -->
    <div class="student-selector">
      <el-card>
        <template #header>
          <span>选择学生</span>
        </template>
        <el-select
          v-model="selectedStudent"
          placeholder="请选择学生"
          @change="onStudentChange"
          style="width: 100%"
        >
          <el-option
            v-for="student in students"
            :key="student.id"
            :label="`${student.name} (${student.grade}年级)`"
            :value="student.id"
          />
        </el-select>
      </el-card>
    </div>

    <!-- 学习路径展示区 -->
    <div v-if="currentPath" class="learning-path-display">
      <!-- 学生基本信息 -->
      <el-card class="student-info-card">
        <template #header>
          <span>学生档案</span>
        </template>
        <div class="student-profile">
          <div class="profile-item">
            <strong>姓名:</strong> {{ currentPath.studentInfo.name }}
          </div>
          <div class="profile-item">
            <strong>年级:</strong> {{ currentPath.studentInfo.grade }}年级
          </div>
          <div class="profile-item">
            <strong>学习风格:</strong> {{ currentPath.studentInfo.learningStyle }}
          </div>
          <div class="profile-item">
            <strong>兴趣方向:</strong> {{ currentPath.studentInfo.interests.join(', ') }}
          </div>
          <div class="profile-item">
            <strong>当前水平:</strong> 
            <el-tag :type="getLevelType(currentPath.studentInfo.currentLevel)">
              {{ currentPath.studentInfo.currentLevel }}
            </el-tag>
          </div>
        </div>
      </el-card>

      <!-- 学习目标 -->
      <el-card class="goals-card">
        <template #header>
          <span>学习目标</span>
        </template>
        <div class="goals-list">
          <div 
            v-for="(goal, index) in currentPath.goals" 
            :key="index"
            class="goal-item"
          >
            <el-icon class="goal-icon"><TargetIcon /></el-icon>
            <span class="goal-text">{{ goal.description }}</span>
            <el-tag class="goal-timeline">{{ goal.timeline }}</el-tag>
          </div>
        </div>
      </el-card>

      <!-- 学习路径步骤 -->
      <el-card class="path-steps-card">
        <template #header>
          <span>学习路径 ({{ currentPath.steps.length }}个阶段)</span>
        </template>
        <el-timeline>
          <el-timeline-item
            v-for="(step, index) in currentPath.steps"
            :key="index"
            :timestamp="step.estimatedTime"
            :type="getStepType(step.difficulty)"
          >
            <el-card class="step-card">
              <template #header>
                <div class="step-header">
                  <span class="step-title">{{ step.title }}</span>
                  <el-tag :type="getDifficultyType(step.difficulty)">
                    {{ step.difficulty }}
                  </el-tag>
                </div>
              </template>
              
              <div class="step-content">
                <p class="step-description">{{ step.description }}</p>
                
                <!-- 学习内容 -->
                <div class="learning-materials">
                  <h4>学习内容:</h4>
                  <ul>
                    <li v-for="material in step.materials" :key="material">
                      {{ material }}
                    </li>
                  </ul>
                </div>

                <!-- 实践活动 -->
                <div class="activities">
                  <h4>实践活动:</h4>
                  <div class="activity-tags">
                    <el-tag 
                      v-for="activity in step.activities" 
                      :key="activity"
                      class="activity-tag"
                    >
                      {{ activity }}
                    </el-tag>
                  </div>
                </div>

                <!-- 评估方式 -->
                <div class="assessment">
                  <h4>评估方式:</h4>
                  <p>{{ step.assessment }}</p>
                </div>

                <!-- 预期成果 -->
                <div class="expected-outcomes">
                  <h4>预期成果:</h4>
                  <p>{{ step.expectedOutcome }}</p>
                </div>
              </div>
            </el-card>
          </el-timeline-item>
        </el-timeline>
      </el-card>

      <!-- AI推荐建议 -->
      <el-card class="recommendations-card">
        <template #header>
          <span>AI智能建议</span>
        </template>
        <div class="recommendations">
          <div 
            v-for="(recommendation, index) in currentPath.recommendations"
            :key="index"
            class="recommendation-item"
          >
            <el-icon class="rec-icon"><BulbIcon /></el-icon>
            <div class="rec-content">
              <h4>{{ recommendation.title }}</h4>
              <p>{{ recommendation.description }}</p>
              <div class="rec-tags">
                <el-tag 
                  v-for="tag in recommendation.tags" 
                  :key="tag"
                  size="small"
                >
                  {{ tag }}
                </el-tag>
              </div>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 进度追踪 -->
      <el-card class="progress-card">
        <template #header>
          <span>学习进度</span>
        </template>
        <div class="progress-overview">
          <div class="progress-stats">
            <div class="stat-item">
              <span class="stat-label">总体进度</span>
              <el-progress :percentage="currentPath.progress.overall" />
            </div>
            <div class="stat-item">
              <span class="stat-label">当前阶段</span>
              <span class="stat-value">{{ currentPath.progress.currentStep }}/{{ currentPath.steps.length }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">预计完成时间</span>
              <span class="stat-value">{{ currentPath.progress.estimatedCompletion }}</span>
            </div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 空状态 -->
    <div v-else class="empty-state">
      <el-empty description="请选择学生并生成学习路径">
        <el-button type="primary" @click="generatePath">开始生成</el-button>
      </el-empty>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  Route as RouteIcon,
  MagicStick as MagicStickIcon,
  Refresh as RefreshIcon,
  Target as TargetIcon,
  Lightbulb as BulbIcon
} from '@element-plus/icons-vue'
import { aiService } from '@/services/aiService'

// 接口定义
interface Student {
  id: string
  name: string
  grade: number
  learningStyle: string
  interests: string[]
  currentLevel: string
}

interface Goal {
  description: string
  timeline: string
}

interface Step {
  title: string
  description: string
  difficulty: string
  estimatedTime: string
  materials: string[]
  activities: string[]
  assessment: string
  expectedOutcome: string
}

interface Recommendation {
  title: string
  description: string
  tags: string[]
}

interface LearningPath {
  studentInfo: Student
  goals: Goal[]
  steps: Step[]
  recommendations: Recommendation[]
  progress: {
    overall: number
    currentStep: number
    estimatedCompletion: string
  }
}

// 响应式数据
const selectedStudent = ref<string>('')
const generating = ref(false)
const refreshing = ref(false)
const currentPath = ref<LearningPath | null>(null)

// 模拟学生数据
const students = ref<Student[]>([
  {
    id: '1',
    name: '张小明',
    grade: 6,
    learningStyle: '视觉型学习者',
    interests: ['数学', '科学实验', '编程'],
    currentLevel: '中等'
  },
  {
    id: '2', 
    name: '李小红',
    grade: 5,
    learningStyle: '听觉型学习者',
    interests: ['语文', '历史', '音乐'],
    currentLevel: '优秀'
  },
  {
    id: '3',
    name: '王小华',
    grade: 4,
    learningStyle: '动觉型学习者',
    interests: ['体育', '美术', '手工'],
    currentLevel: '良好'
  }
])

// 生成学习路径
const generatePath = async () => {
  if (!selectedStudent.value) {
    ElMessage.warning('请先选择学生')
    return
  }

  generating.value = true
  
  try {
    const student = students.value.find(s => s.id === selectedStudent.value)
    if (!student) return

    // 使用AI服务生成个性化学习路径
    const pathData = await generateAILearningPath(student)
    currentPath.value = pathData
    
    ElMessage.success('学习路径生成成功！')
  } catch (error) {
    console.error('生成学习路径失败:', error)
    ElMessage.error('生成失败，请重试')
  } finally {
    generating.value = false
  }
}

// 使用AI生成学习路径
const generateAILearningPath = async (student: Student): Promise<LearningPath> => {
  const prompt = `
请为以下学生生成个性化学习路径：

学生信息：
- 姓名：${student.name}
- 年级：${student.grade}年级
- 学习风格：${student.learningStyle}
- 兴趣爱好：${student.interests.join(', ')}
- 当前水平：${student.currentLevel}

请生成包含以下内容的完整学习路径：
1. 学习目标（短期和长期）
2. 详细的学习步骤（至少5个阶段）
3. 每个阶段的学习材料和活动
4. 评估方式和预期成果
5. 个性化建议

请确保路径适合学生的学习风格和兴趣。
`

  try {
    const response = await aiService.sendMessage(
      [{ id: 'user', role: 'user', content: prompt, timestamp: Date.now() }],
      '你是一个专业的教育顾问，擅长制定个性化学习路径。请根据学生特点生成详细、可执行的学习计划。',
      'lesson_planning'
    )

    // 解析AI返回的内容并转换为结构化数据
    return parseAIResponse(response.message, student)
  } catch (error) {
    console.error('AI生成失败:', error)
    // 返回默认路径作为后备
    return generateDefaultPath(student)
  }
}

// 解析AI响应为结构化数据
const parseAIResponse = (aiResponse: string, student: Student): LearningPath => {
  // 这里应该有更复杂的解析逻辑，暂时返回示例数据
  return generateDefaultPath(student)
}

// 生成默认学习路径
const generateDefaultPath = (student: Student): LearningPath => {
  return {
    studentInfo: student,
    goals: [
      {
        description: `提高${student.interests[0]}学科成绩`,
        timeline: '3个月'
      },
      {
        description: '培养自主学习能力',
        timeline: '6个月'
      },
      {
        description: '发展批判性思维',
        timeline: '1年'
      }
    ],
    steps: [
      {
        title: '基础知识巩固',
        description: '复习和巩固基础概念',
        difficulty: '简单',
        estimatedTime: '2周',
        materials: ['教科书第1-3章', '基础练习册', '在线视频教程'],
        activities: ['每日练习', '小组讨论', '概念图制作'],
        assessment: '单元测试 + 概念理解检查',
        expectedOutcome: '掌握80%的基础概念'
      },
      {
        title: '应用技能培养',
        description: '将基础知识应用到实际问题中',
        difficulty: '中等',
        estimatedTime: '3周',
        materials: ['应用练习册', '案例研究', '实验指导'],
        activities: ['问题解决练习', '实验操作', '项目制作'],
        assessment: '实践项目评估',
        expectedOutcome: '能够独立解决中等难度问题'
      },
      {
        title: '综合能力提升',
        description: '培养综合分析和创新能力',
        difficulty: '困难',
        estimatedTime: '4周',
        materials: ['高级教材', '研究论文', '创新案例'],
        activities: ['研究项目', '创新设计', '同伴教学'],
        assessment: '综合项目展示',
        expectedOutcome: '具备创新思维和综合分析能力'
      }
    ],
    recommendations: [
      {
        title: '学习时间安排',
        description: `根据${student.learningStyle}特点，建议采用分段式学习`,
        tags: ['时间管理', '学习效率']
      },
      {
        title: '学习方法优化',
        description: '结合多感官学习方式，提高记忆效果',
        tags: ['学习方法', '记忆技巧']
      },
      {
        title: '兴趣拓展',
        description: `利用对${student.interests.join('、')}的兴趣，开展跨学科学习`,
        tags: ['兴趣驱动', '跨学科']
      }
    ],
    progress: {
      overall: 0,
      currentStep: 1,
      estimatedCompletion: '10周后'
    }
  }
}

// 刷新路径
const refreshPath = async () => {
  if (!selectedStudent.value) return
  
  refreshing.value = true
  await generatePath()
  refreshing.value = false
}

// 学生选择变化
const onStudentChange = () => {
  currentPath.value = null
}

// 获取水平类型样式
const getLevelType = (level: string) => {
  const typeMap: Record<string, string> = {
    '优秀': 'success',
    '良好': 'primary', 
    '中等': 'warning',
    '待提高': 'danger'
  }
  return typeMap[level] || 'info'
}

// 获取步骤类型
const getStepType = (difficulty: string) => {
  const typeMap: Record<string, string> = {
    '简单': 'success',
    '中等': 'primary',
    '困难': 'warning'
  }
  return typeMap[difficulty] || 'primary'
}

// 获取难度类型
const getDifficultyType = (difficulty: string) => {
  const typeMap: Record<string, string> = {
    '简单': 'success',
    '中等': 'warning', 
    '困难': 'danger'
  }
  return typeMap[difficulty] || 'info'
}

onMounted(() => {
  // 组件挂载时的初始化逻辑
})
</script>

<style scoped>
.personalized-learning-path {
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}

.path-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.header-left h3 {
  margin: 0 0 8px 0;
  color: #303133;
  display: flex;
  align-items: center;
  gap: 8px;
}

.subtitle {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.student-selector {
  margin-bottom: 20px;
}

.student-info-card,
.goals-card,
.path-steps-card,
.recommendations-card,
.progress-card {
  margin-bottom: 20px;
}

.student-profile {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.profile-item {
  padding: 8px 0;
}

.goals-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.goal-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 6px;
}

.goal-icon {
  color: #409eff;
}

.goal-text {
  flex: 1;
}

.goal-timeline {
  font-size: 12px;
}

.step-card {
  margin-bottom: 16px;
}

.step-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.step-title {
  font-weight: 600;
  color: #303133;
}

.step-content {
  line-height: 1.6;
}

.step-description {
  margin-bottom: 16px;
  color: #606266;
}

.learning-materials h4,
.activities h4,
.assessment h4,
.expected-outcomes h4 {
  margin: 16px 0 8px 0;
  color: #303133;
  font-size: 14px;
  font-weight: 600;
}

.learning-materials ul {
  margin: 0;
  padding-left: 20px;
}

.learning-materials li {
  margin-bottom: 4px;
  color: #606266;
}

.activity-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.activity-tag {
  font-size: 12px;
}

.assessment p,
.expected-outcomes p {
  margin: 0;
  color: #606266;
}

.recommendations {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.recommendation-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 4px solid #409eff;
}

.rec-icon {
  color: #409eff;
  margin-top: 2px;
}

.rec-content h4 {
  margin: 0 0 8px 0;
  color: #303133;
  font-size: 16px;
}

.rec-content p {
  margin: 0 0 12px 0;
  color: #606266;
  line-height: 1.6;
}

.rec-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.progress-overview {
  padding: 16px 0;
}

.progress-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.stat-value {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

@media (max-width: 768px) {
  .path-header {
    flex-direction: column;
    gap: 16px;
  }

  .header-actions {
    align-self: stretch;
  }

  .student-profile {
    grid-template-columns: 1fr;
  }

  .progress-stats {
    grid-template-columns: 1fr;
  }
}
</style>