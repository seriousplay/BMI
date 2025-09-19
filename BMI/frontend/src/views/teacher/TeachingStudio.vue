<template>
  <div class="teaching-studio">
    <div class="studio-header">
      <h1 class="studio-title">
        <el-icon><Reading /></el-icon>
        智能教学工作室
      </h1>
      <p class="studio-subtitle">AI驱动的教学设计与内容创作平台</p>
    </div>

    <!-- 工作台导航 -->
    <div class="studio-nav">
      <el-tabs v-model="activeTab" class="studio-tabs" @tab-click="handleTabChange">
        <el-tab-pane label="🎯 课程设计" name="course-design">
          <div class="tab-content">
            <!-- 课程设计界面 -->
            <div class="design-workspace">
              <div class="workspace-sidebar">
                <h3>我的课程</h3>
                <div class="course-list">
                  <div 
                    v-for="course in courseList" 
                    :key="course.id"
                    class="course-item"
                    :class="{ active: selectedCourse?.id === course.id }"
                    @click="selectCourse(course)"
                  >
                    <div class="course-title">{{ course.title }}</div>
                    <div class="course-status">{{ course.status }}</div>
                  </div>
                </div>
                <el-button type="primary" @click="createNewCourse" class="create-btn">
                  <el-icon><Plus /></el-icon>
                  新建课程
                </el-button>
              </div>

              <div class="workspace-main" v-if="selectedCourse">
                <div class="course-editor">
                  <div class="editor-header">
                    <h2>{{ selectedCourse.title }}</h2>
                    <div class="editor-actions">
                      <el-button @click="previewCourse">预览</el-button>
                      <el-button type="primary" @click="saveCourse">保存</el-button>
                    </div>
                  </div>
                  
                  <div class="editor-content">
                    <el-form :model="selectedCourse" label-width="100px">
                      <el-form-item label="课程标题">
                        <el-input v-model="selectedCourse.title" />
                      </el-form-item>
                      <el-form-item label="课程描述">
                        <el-input 
                          type="textarea" 
                          v-model="selectedCourse.description" 
                          :rows="3"
                        />
                      </el-form-item>
                      <el-form-item label="教学目标">
                        <el-input 
                          type="textarea" 
                          v-model="selectedCourse.objectives" 
                          :rows="3"
                          placeholder="请输入教学目标，AI将帮助您优化"
                        />
                      </el-form-item>
                    </el-form>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="📝 作业管理" name="assignments">
          <div class="assignments-manager">
            <div class="assignments-header">
              <div class="header-stats">
                <div class="stat-card">
                  <div class="stat-value">{{ assignments.length }}</div>
                  <div class="stat-label">总作业数</div>
                </div>
                <div class="stat-card">
                  <div class="stat-value">{{ pendingAssignments }}</div>
                  <div class="stat-label">待批改</div>
                </div>
                <div class="stat-card">
                  <div class="stat-value">{{ (avgScore * 100).toFixed(1) }}%</div>
                  <div class="stat-label">平均分</div>
                </div>
              </div>
              <el-button type="primary" @click="createAssignment">
                <el-icon><Plus /></el-icon>
                布置作业
              </el-button>
            </div>

            <div class="assignments-list">
              <div 
                v-for="assignment in assignments" 
                :key="assignment.id"
                class="assignment-card"
              >
                <div class="assignment-info">
                  <h3 class="assignment-title">{{ assignment.title }}</h3>
                  <p class="assignment-desc">{{ assignment.description }}</p>
                  <div class="assignment-meta">
                    <span class="due-date">截止: {{ formatDate(assignment.dueDate) }}</span>
                    <el-tag :type="getStatusType(assignment.status)">
                      {{ assignment.status }}
                    </el-tag>
                  </div>
                </div>
                <div class="assignment-actions">
                  <el-button size="small" @click="viewAssignment(assignment)">查看</el-button>
                  <el-button size="small" type="primary" @click="gradeAssignment(assignment)">批改</el-button>
                </div>
              </div>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="🤖 AI助手" name="ai-assistant">
          <div class="ai-assistant-panel">
            <div class="assistant-header">
              <div class="assistant-avatar">
                <el-icon><UserFilled /></el-icon>
              </div>
              <div class="assistant-info">
                <h2>智能教学助手</h2>
                <p>我可以帮助您进行课程规划、差异化教学和评估设计</p>
              </div>
            </div>

            <div class="assistant-features">
              <div class="feature-grid">
                <div class="feature-card" @click="startScenario('lesson-planning')">
                  <div class="feature-icon">
                    <el-icon><Document /></el-icon>
                  </div>
                  <h3>课程规划</h3>
                  <p>智能生成教学大纲和课程安排</p>
                </div>

                <div class="feature-card" @click="startScenario('differentiation')">
                  <div class="feature-icon">
                    <el-icon><Operation /></el-icon>
                  </div>
                  <h3>差异化教学</h3>
                  <p>为不同学生制定个性化教学方案</p>
                </div>

                <div class="feature-card" @click="startScenario('assessment')">
                  <div class="feature-icon">
                    <el-icon><Edit /></el-icon>
                  </div>
                  <h3>评估设计</h3>
                  <p>创建多样化的评估方式和标准</p>
                </div>

                <div class="feature-card" @click="startScenario('diagnosis')">
                  <div class="feature-icon">
                    <el-icon><FirstAidKit /></el-icon>
                  </div>
                  <h3>学生诊断</h3>
                  <p>分析学生学习状况并提供建议</p>
                </div>
              </div>
            </div>

            <div class="chat-interface" v-if="showAIChat">
              <div class="chat-messages" ref="chatMessages">
                <div 
                  v-for="message in chatHistory" 
                  :key="message.id"
                  class="message"
                  :class="{ 'user': message.role === 'user', 'assistant': message.role === 'assistant' }"
                >
                  <div class="message-content">{{ message.content }}</div>
                </div>
              </div>
              <div class="chat-input">
                <el-input
                  v-model="currentMessage"
                  placeholder="请输入您的问题..."
                  @keyup.enter="sendMessage"
                >
                  <template #append>
                    <el-button @click="sendMessage">发送</el-button>
                  </template>
                </el-input>
              </div>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="📊 教学分析" name="analytics">
          <div class="teaching-analytics">
            <div class="analytics-overview">
              <h2>教学效果分析</h2>
              <div class="metrics-row">
                <div class="metric-box">
                  <div class="metric-title">学生参与度</div>
                  <div class="metric-value">85%</div>
                  <div class="metric-trend positive">↗ +5%</div>
                </div>
                <div class="metric-box">
                  <div class="metric-title">课程完成率</div>
                  <div class="metric-value">92%</div>
                  <div class="metric-trend positive">↗ +3%</div>
                </div>
                <div class="metric-box">
                  <div class="metric-title">平均满意度</div>
                  <div class="metric-value">4.6/5.0</div>
                  <div class="metric-trend neutral">-</div>
                </div>
              </div>
            </div>

            <div class="analytics-charts">
              <div class="chart-container">
                <h3>学生表现趋势</h3>
                <div class="chart-placeholder">图表加载中...</div>
              </div>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>

    <!-- 课程创建弹窗 -->
    <el-dialog v-model="showCreateDialog" title="创建新课程" width="600px">
      <el-form :model="newCourse" label-width="100px">
        <el-form-item label="课程标题">
          <el-input v-model="newCourse.title" />
        </el-form-item>
        <el-form-item label="课程描述">
          <el-input type="textarea" v-model="newCourse.description" :rows="3" />
        </el-form-item>
        <el-form-item label="学科">
          <el-select v-model="newCourse.subject">
            <el-option label="数学" value="math" />
            <el-option label="语文" value="chinese" />
            <el-option label="英语" value="english" />
            <el-option label="物理" value="physics" />
            <el-option label="化学" value="chemistry" />
            <el-option label="科学课" value="science" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showCreateDialog = false">取消</el-button>
          <el-button type="primary" @click="handleCreateCourse">创建</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  Reading, Plus, Document, Operation, Edit, FirstAidKit, UserFilled 
} from '@element-plus/icons-vue'

// 响应式数据
const activeTab = ref('course-design')
const showCreateDialog = ref(false)
const showAIChat = ref(false)
const currentMessage = ref('')
const selectedCourse = ref(null)

// 课程列表
const courseList = ref([
  {
    id: 'course_001',
    title: '高二数学-函数与导数',
    description: '深入学习函数概念和导数应用',
    status: '进行中',
    objectives: '掌握函数的基本性质，理解导数的几何意义'
  },
  {
    id: 'course_002', 
    title: '高二物理-电磁感应',
    description: '探索电磁感应现象和规律',
    status: '待开始',
    objectives: '理解电磁感应定律，掌握感应电动势的计算'
  }
])

// 作业列表
const assignments = ref([
  {
    id: 'assignment_001',
    title: '函数性质练习',
    description: '完成函数单调性和奇偶性的练习题',
    dueDate: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000),
    status: '进行中',
    submissions: 25,
    total: 30
  },
  {
    id: 'assignment_002',
    title: '导数应用题',
    description: '利用导数解决实际问题',
    dueDate: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000),
    status: '待批改',
    submissions: 28,
    total: 30
  }
])

// 新课程表单
const newCourse = reactive({
  title: '',
  description: '',
  subject: ''
})

// 聊天历史
const chatHistory = ref([
  {
    id: 1,
    role: 'assistant',
    content: '您好！我是您的智能教学助手。我可以帮助您进行课程规划、差异化教学设计和学生评估。请问您需要什么帮助？'
  }
])

// 计算属性
const pendingAssignments = computed(() => 
  assignments.value.filter(a => a.status === '待批改').length
)

const avgScore = computed(() => 0.85) // 模拟数据

// 方法
const handleTabChange = (tab: any) => {
  console.log('切换到标签:', tab.name)
}

const selectCourse = (course: any) => {
  selectedCourse.value = { ...course }
}

const createNewCourse = () => {
  showCreateDialog.value = true
}

const handleCreateCourse = () => {
  if (!newCourse.title) {
    ElMessage.warning('请输入课程标题')
    return
  }
  
  const course = {
    id: `course_${Date.now()}`,
    title: newCourse.title,
    description: newCourse.description,
    subject: newCourse.subject,
    status: '待开始',
    objectives: ''
  }
  
  courseList.value.push(course)
  showCreateDialog.value = false
  Object.assign(newCourse, { title: '', description: '', subject: '' })
  ElMessage.success('课程创建成功')
}

const saveCourse = () => {
  ElMessage.success('课程保存成功')
}

const previewCourse = () => {
  ElMessage.info('预览功能开发中')
}

const createAssignment = () => {
  ElMessage.info('作业创建功能开发中')
}

const viewAssignment = (assignment: any) => {
  ElMessage.info(`查看作业: ${assignment.title}`)
}

const gradeAssignment = (assignment: any) => {
  ElMessage.info(`批改作业: ${assignment.title}`)
}

const startScenario = (scenario: string) => {
  showAIChat.value = true
  const messages = {
    'lesson-planning': '我想为您的课程制定一个详细的教学计划。请告诉我您要教授的具体内容和学生情况。',
    'differentiation': '让我帮您设计差异化教学方案。请描述一下班级中不同学生的学习特点。',
    'assessment': '我来协助您设计有效的评估方式。您希望评估学生的哪些能力？',
    'diagnosis': '我可以帮您分析学生的学习状况。请提供一些具体的学习问题或表现。'
  }
  
  chatHistory.value.push({
    id: Date.now(),
    role: 'assistant',
    content: messages[scenario] || '请问您需要什么帮助？'
  })
}

const sendMessage = () => {
  if (!currentMessage.value.trim()) return
  
  chatHistory.value.push({
    id: Date.now(),
    role: 'user',
    content: currentMessage.value
  })
  
  // 模拟AI回复
  setTimeout(() => {
    chatHistory.value.push({
      id: Date.now(),
      role: 'assistant',
      content: '这是一个很好的问题。基于您的描述，我建议...'
    })
  }, 1000)
  
  currentMessage.value = ''
}

const formatDate = (date: Date) => {
  return date.toLocaleDateString('zh-CN')
}

const getStatusType = (status: string) => {
  const typeMap = {
    '进行中': 'primary',
    '待批改': 'warning',
    '已完成': 'success',
    '已截止': 'danger'
  }
  return typeMap[status] || 'info'
}
</script>

<style scoped>
.teaching-studio {
  padding: 24px;
  background: #f5f7fa;
  min-height: 100vh;
}

.studio-header {
  text-align: center;
  margin-bottom: 32px;
}

.studio-title {
  font-size: 2rem;
  font-weight: 700;
  color: #333;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 8px;
}

.studio-subtitle {
  color: #666;
  margin: 0;
}

.studio-nav {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.studio-tabs {
  padding: 24px;
}

.design-workspace {
  display: flex;
  height: 600px;
  gap: 24px;
}

.workspace-sidebar {
  width: 250px;
  border-right: 1px solid #e5e7eb;
  padding-right: 24px;
}

.course-list {
  margin: 16px 0;
}

.course-item {
  padding: 12px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.course-item:hover,
.course-item.active {
  border-color: #3b82f6;
  background: #f0f9ff;
}

.course-title {
  font-weight: 600;
  margin-bottom: 4px;
}

.course-status {
  font-size: 0.75rem;
  color: #666;
}

.create-btn {
  width: 100%;
  margin-top: 16px;
}

.workspace-main {
  flex: 1;
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.editor-header h2 {
  margin: 0;
  color: #333;
}

.editor-actions {
  display: flex;
  gap: 12px;
}

.assignments-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.header-stats {
  display: flex;
  gap: 24px;
}

.stat-card {
  text-align: center;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #333;
}

.stat-label {
  font-size: 0.875rem;
  color: #666;
}

.assignments-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.assignment-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #f9fafb;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.assignment-title {
  font-size: 1.125rem;
  font-weight: 600;
  color: #333;
  margin: 0 0 8px 0;
}

.assignment-desc {
  color: #666;
  margin: 0 0 8px 0;
}

.assignment-meta {
  display: flex;
  gap: 12px;
  align-items: center;
}

.due-date {
  font-size: 0.875rem;
  color: #666;
}

.assignment-actions {
  display: flex;
  gap: 8px;
}

.ai-assistant-panel {
  padding: 20px 0;
}

.assistant-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 32px;
  padding: 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  color: white;
}

.assistant-avatar {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
}

.assistant-info h2 {
  margin: 0 0 8px 0;
}

.assistant-info p {
  margin: 0;
  opacity: 0.9;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 32px;
}

.feature-card {
  padding: 24px;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.feature-card:hover {
  border-color: #3b82f6;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.15);
}

.feature-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: #3b82f6;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  color: white;
  margin: 0 auto 16px;
}

.feature-card h3 {
  font-size: 1.125rem;
  font-weight: 600;
  color: #333;
  margin: 0 0 8px 0;
}

.feature-card p {
  color: #666;
  margin: 0;
  font-size: 0.875rem;
}

.chat-interface {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  height: 400px;
  display: flex;
  flex-direction: column;
}

.chat-messages {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
}

.message {
  margin-bottom: 16px;
}

.message.user .message-content {
  background: #3b82f6;
  color: white;
  margin-left: auto;
  max-width: 70%;
}

.message.assistant .message-content {
  background: #f3f4f6;
  color: #333;
  max-width: 70%;
}

.message-content {
  padding: 12px 16px;
  border-radius: 12px;
  line-height: 1.5;
}

.chat-input {
  padding: 16px;
  border-top: 1px solid #e5e7eb;
}

.teaching-analytics {
  padding: 20px 0;
}

.analytics-overview {
  margin-bottom: 32px;
}

.metrics-row {
  display: flex;
  gap: 24px;
  margin-top: 20px;
}

.metric-box {
  flex: 1;
  padding: 20px;
  background: #f9fafb;
  border-radius: 8px;
  text-align: center;
}

.metric-title {
  font-size: 0.875rem;
  color: #666;
  margin-bottom: 8px;
}

.metric-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #333;
  margin-bottom: 4px;
}

.metric-trend {
  font-size: 0.75rem;
  font-weight: 600;
}

.metric-trend.positive {
  color: #10b981;
}

.metric-trend.neutral {
  color: #9ca3af;
}

.chart-container {
  background: #f9fafb;
  border-radius: 8px;
  padding: 20px;
}

.chart-placeholder {
  height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
  background: white;
  border-radius: 4px;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .design-workspace {
    flex-direction: column;
    height: auto;
  }
  
  .workspace-sidebar {
    width: 100%;
    border-right: none;
    border-bottom: 1px solid #e5e7eb;
    padding-bottom: 24px;
    margin-bottom: 24px;
  }
  
  .feature-grid {
    grid-template-columns: 1fr;
  }
  
  .metrics-row {
    flex-direction: column;
  }
}

@media (max-width: 768px) {
  .teaching-studio {
    padding: 16px;
  }
  
  .assignment-card {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }
  
  .header-stats {
    flex-direction: column;
    gap: 12px;
  }
}
</style>