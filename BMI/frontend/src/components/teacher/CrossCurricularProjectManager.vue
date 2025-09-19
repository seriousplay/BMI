<template>
  <div class="cross-curricular-project-manager">
    <!-- 头部操作栏 -->
    <div class="manager-header">
      <div class="header-left">
        <h2 class="manager-title">
          <svg-icon name="project" class="title-icon" />
          跨学科协作项目管理
        </h2>
        <p class="manager-subtitle">设计、实施和评估跨学科融合教学项目</p>
      </div>
      
      <div class="header-actions">
        <el-button-group>
          <el-button 
            :type="viewMode === 'cards' ? 'primary' : ''"
            icon="el-icon-grid"
            @click="setViewMode('cards')"
          >
            卡片视图
          </el-button>
          <el-button 
            :type="viewMode === 'timeline' ? 'primary' : ''"
            icon="el-icon-time"
            @click="setViewMode('timeline')"
          >
            时间线视图
          </el-button>
        </el-button-group>
        
        <el-select v-model="statusFilter" placeholder="筛选状态" style="width: 140px">
          <el-option label="全部状态" value="all" />
          <el-option label="规划中" value="planning" />
          <el-option label="进行中" value="in_progress" />
          <el-option label="评审中" value="review" />
          <el-option label="已完成" value="completed" />
        </el-select>
        
        <el-button type="primary" icon="el-icon-plus" @click="showCreateProject">
          创建项目
        </el-button>
      </div>
    </div>

    <!-- 项目统计概览 -->
    <div class="project-stats">
      <div class="stat-card">
        <div class="stat-icon active-projects">
          <el-icon><Files /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ projectStats.active }}</div>
          <div class="stat-label">进行中项目</div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon total-students">
          <el-icon><UserFilled /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ projectStats.totalStudents }}</div>
          <div class="stat-label">参与学生</div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon collaboration-rate">
          <el-icon><Connection /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ projectStats.collaborationRate }}%</div>
          <div class="stat-label">协作活跃度</div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon success-rate">
          <el-icon><Trophy /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-value">{{ projectStats.successRate }}%</div>
          <div class="stat-label">项目成功率</div>
        </div>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 卡片视图 -->
      <div v-if="viewMode === 'cards'" class="cards-view">
        <div class="projects-grid">
          <div 
            v-for="project in filteredProjects" 
            :key="project.id"
            class="project-card"
            :class="`status-${project.status}`"
            @click="selectProject(project)"
          >
            <!-- 项目头部 -->
            <div class="project-header">
              <div class="project-meta">
                <el-tag :type="getStatusTagType(project.status)" size="small">
                  {{ getStatusText(project.status) }}
                </el-tag>
                <span class="project-type">{{ getProjectTypeText(project.project_type) }}</span>
              </div>
              <el-dropdown @command="handleProjectAction" trigger="click">
                <el-icon class="project-menu"><MoreFilled /></el-icon>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item :command="`view_${project.id}`">查看详情</el-dropdown-item>
                    <el-dropdown-item :command="`edit_${project.id}`">编辑项目</el-dropdown-item>
                    <el-dropdown-item :command="`collaborate_${project.id}`">协作会议</el-dropdown-item>
                    <el-dropdown-item :command="`assess_${project.id}`">项目评估</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>

            <!-- 项目标题 -->
            <h3 class="project-title">{{ project.title }}</h3>
            <p class="project-description">{{ project.description }}</p>

            <!-- 毕业目标标签 -->
            <div class="graduate-aims">
              <div class="aims-header">
                <el-icon><Flag /></el-icon>
                <span>毕业目标</span>
              </div>
              <div class="aims-list">
                <el-tag 
                  v-for="aim in project.graduate_aims" 
                  :key="aim.id"
                  size="mini"
                  class="aim-tag"
                >
                  {{ aim.title }}
                </el-tag>
              </div>
            </div>

            <!-- 涉及学科 -->
            <div class="subjects-involved">
              <div class="subjects-header">
                <el-icon><School /></el-icon>
                <span>涉及学科</span>
              </div>
              <div class="subjects-list">
                <span 
                  v-for="subject in project.subjects_involved" 
                  :key="subject"
                  class="subject-chip"
                  :class="getSubjectClass(subject)"
                >
                  {{ subject }}
                </span>
              </div>
            </div>

            <!-- 参与教师 -->
            <div class="teachers-section">
              <div class="teachers-header">
                <el-icon><User /></el-icon>
                <span>参与教师</span>
              </div>
              <div class="teachers-list">
                <div class="teacher-item lead-teacher">
                  <img :src="project.lead_teacher.avatar" class="teacher-avatar" />
                  <span class="teacher-name">{{ project.lead_teacher.name }}</span>
                  <el-tag size="mini" type="warning">负责人</el-tag>
                </div>
                <div 
                  v-for="teacher in project.participating_teachers.slice(0, 3)" 
                  :key="teacher.id"
                  class="teacher-item"
                >
                  <img :src="teacher.avatar" class="teacher-avatar" />
                  <span class="teacher-name">{{ teacher.name }}</span>
                </div>
                <div v-if="project.participating_teachers.length > 3" class="more-teachers">
                  +{{ project.participating_teachers.length - 3 }}人
                </div>
              </div>
            </div>

            <!-- 项目进展 -->
            <div class="project-progress">
              <div class="progress-header">
                <span>完成进度</span>
                <span class="progress-percentage">{{ project.completion_percentage }}%</span>
              </div>
              <el-progress 
                :percentage="project.completion_percentage" 
                :color="getProgressColor(project.completion_percentage)"
                :show-text="false"
              />
            </div>

            <!-- 时间信息 -->
            <div class="project-timeline">
              <div class="timeline-item">
                <el-icon><Timer /></el-icon>
                <span>开始：{{ formatDate(project.planned_start_date) }}</span>
              </div>
              <div class="timeline-item">
                <el-icon><Flag /></el-icon>
                <span>截止：{{ formatDate(project.planned_end_date) }}</span>
              </div>
              <div class="timeline-item" v-if="project.days_remaining !== undefined">
                <el-icon><Clock /></el-icon>
                <span :class="project.days_remaining < 7 ? 'urgent' : ''">
                  剩余：{{ project.days_remaining }}天
                </span>
              </div>
            </div>

            <!-- 快速操作 -->
            <div class="project-actions">
              <el-button size="small" @click.stop="viewProjectDetails(project)">详情</el-button>
              <el-button size="small" type="primary" @click.stop="joinCollaboration(project)">协作</el-button>
              <el-button 
                size="small" 
                type="success" 
                v-if="project.status === 'in_progress'"
                @click.stop="updateProgress(project)"
              >
                更新进度
              </el-button>
            </div>
          </div>
        </div>
      </div>

      <!-- 时间线视图 -->
      <div v-if="viewMode === 'timeline'" class="timeline-view">
        <div class="timeline-container">
          <div v-for="(monthProjects, month) in projectsByMonth" :key="month" class="month-section">
            <h3 class="month-header">{{ month }}</h3>
            <div class="month-projects">
              <div 
                v-for="project in monthProjects" 
                :key="project.id"
                class="timeline-project"
                :class="`status-${project.status}`"
              >
                <div class="timeline-marker"></div>
                <div class="timeline-content">
                  <div class="timeline-header">
                    <h4 class="timeline-title">{{ project.title }}</h4>
                    <el-tag :type="getStatusTagType(project.status)" size="small">
                      {{ getStatusText(project.status) }}
                    </el-tag>
                  </div>
                  <p class="timeline-description">{{ project.description }}</p>
                  <div class="timeline-meta">
                    <span class="timeline-duration">
                      {{ formatDate(project.planned_start_date) }} - {{ formatDate(project.planned_end_date) }}
                    </span>
                    <div class="timeline-subjects">
                      <span 
                        v-for="subject in project.subjects_involved.slice(0, 3)" 
                        :key="subject"
                        class="subject-mini-chip"
                      >
                        {{ subject }}
                      </span>
                    </div>
                  </div>
                  <div class="timeline-actions">
                    <el-button size="mini" @click="viewProjectDetails(project)">详情</el-button>
                    <el-button size="mini" type="primary" @click="joinCollaboration(project)">协作</el-button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 项目详情弹窗 -->
    <el-drawer
      v-model="projectDetailVisible"
      :title="selectedProject?.title || '项目详情'"
      size="60%"
      direction="rtl"
    >
      <ProjectDetailPanel 
        v-if="selectedProject"
        :project="selectedProject"
        :teacher-id="teacherId"
        @update="handleProjectUpdate"
        @close="projectDetailVisible = false"
      />
    </el-drawer>

    <!-- 创建项目弹窗 -->
    <el-dialog
      v-model="createProjectVisible"
      title="创建跨学科协作项目"
      :width="900"
      :before-close="handleCreateClose"
    >
      <ProjectCreationWizard
        :teacher-id="teacherId"
        @created="handleProjectCreated"
        @cancel="createProjectVisible = false"
      />
    </el-dialog>

    <!-- 协作会议弹窗 -->
    <el-dialog
      v-model="collaborationVisible"
      title="项目协作会议"
      :width="700"
    >
      <CollaborationMeeting
        v-if="selectedProject"
        :project="selectedProject"
        :teacher-id="teacherId"
        @scheduled="handleMeetingScheduled"
        @close="collaborationVisible = false"
      />
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox, ElNotification } from 'element-plus'
import { 
  Files, UserFilled, Connection, Trophy, MoreFilled, Flag, School, 
  User, Timer, Clock, Monitor
} from '@element-plus/icons-vue'

// 组件导入
import SvgIcon from '@/components/common/SvgIcon.vue'
// import ProjectDetailPanel from './ProjectDetailPanel.vue'
// import ProjectCreationWizard from './ProjectCreationWizard.vue'
// import CollaborationMeeting from './CollaborationMeeting.vue'

// Props
interface Props {
  teacherId: string
}

const props = defineProps<Props>()

// 响应式数据
const viewMode = ref('cards')
const statusFilter = ref('all')
const projectDetailVisible = ref(false)
const createProjectVisible = ref(false)
const collaborationVisible = ref(false)
const selectedProject = ref(null)

// 项目统计
const projectStats = reactive({
  active: 5,
  totalStudents: 126,
  collaborationRate: 89,
  successRate: 92
})

// 项目数据
const projects = ref([
  {
    id: 'proj_001',
    title: '可持续发展创新项目',
    description: '结合数学建模、科学实验和社会调研，探索城市可持续发展解决方案',
    status: 'in_progress',
    project_type: 'interdisciplinary',
    completion_percentage: 68,
    planned_start_date: '2024-01-15',
    planned_end_date: '2024-04-30',
    days_remaining: 45,
    graduate_aims: [
      { id: 'aim_001', title: '批判性思维' },
      { id: 'aim_002', title: '创新创造' },
      { id: 'aim_003', title: '全球公民意识' }
    ],
    subjects_involved: ['数学', '科学', '语文', '社会'],
    lead_teacher: {
      id: 'teacher_001',
      name: '张老师',
      avatar: '/avatars/teacher1.png'
    },
    participating_teachers: [
      { id: 'teacher_002', name: '李老师', avatar: '/avatars/teacher2.png' },
      { id: 'teacher_003', name: '王老师', avatar: '/avatars/teacher3.png' },
      { id: 'teacher_004', name: '陈老师', avatar: '/avatars/teacher4.png' }
    ]
  },
  {
    id: 'proj_002',
    title: '智慧城市设计挑战',
    description: '运用STEM知识设计未来智慧城市，培养学生系统思维和创新能力',
    status: 'planning',
    project_type: 'project_based',
    completion_percentage: 15,
    planned_start_date: '2024-03-01',
    planned_end_date: '2024-06-15',
    days_remaining: 78,
    graduate_aims: [
      { id: 'aim_004', title: '系统思维' },
      { id: 'aim_005', title: '技术素养' }
    ],
    subjects_involved: ['数学', '科学', '信息技术', '艺术'],
    lead_teacher: {
      id: 'teacher_002',
      name: '李老师',
      avatar: '/avatars/teacher2.png'
    },
    participating_teachers: [
      { id: 'teacher_001', name: '张老师', avatar: '/avatars/teacher1.png' },
      { id: 'teacher_005', name: '刘老师', avatar: '/avatars/teacher5.png' }
    ]
  },
  {
    id: 'proj_003',
    title: '文化遗产数字化保护',
    description: '整合历史、艺术、技术多学科知识，创建数字化文化遗产展示平台',
    status: 'review',
    project_type: 'cross_subject',
    completion_percentage: 85,
    planned_start_date: '2023-11-01',
    planned_end_date: '2024-02-29',
    days_remaining: 12,
    graduate_aims: [
      { id: 'aim_006', title: '文化理解' },
      { id: 'aim_007', title: '数字素养' }
    ],
    subjects_involved: ['历史', '艺术', '信息技术', '语文'],
    lead_teacher: {
      id: 'teacher_003',
      name: '王老师',
      avatar: '/avatars/teacher3.png'
    },
    participating_teachers: [
      { id: 'teacher_006', name: '赵老师', avatar: '/avatars/teacher6.png' },
      { id: 'teacher_007', name: '孙老师', avatar: '/avatars/teacher7.png' }
    ]
  }
])

// 计算属性
const filteredProjects = computed(() => {
  if (statusFilter.value === 'all') {
    return projects.value
  }
  return projects.value.filter(project => project.status === statusFilter.value)
})

const projectsByMonth = computed(() => {
  const grouped = {}
  
  filteredProjects.value.forEach(project => {
    const startDate = new Date(project.planned_start_date)
    const monthKey = `${startDate.getFullYear()}年${startDate.getMonth() + 1}月`
    
    if (!grouped[monthKey]) {
      grouped[monthKey] = []
    }
    grouped[monthKey].push(project)
  })
  
  return grouped
})

// 方法
const setViewMode = (mode: string) => {
  viewMode.value = mode
}

const selectProject = (project: any) => {
  selectedProject.value = project
  projectDetailVisible.value = true
}

const showCreateProject = () => {
  createProjectVisible.value = true
}

const getStatusTagType = (status: string) => {
  const typeMap = {
    'draft': '',
    'planning': 'warning',
    'in_progress': 'primary',
    'review': 'info',
    'completed': 'success',
    'cancelled': 'danger'
  }
  return typeMap[status] || ''
}

const getStatusText = (status: string) => {
  const textMap = {
    'draft': '草稿',
    'planning': '规划中',
    'in_progress': '进行中',
    'review': '评审中',
    'completed': '已完成',
    'cancelled': '已取消'
  }
  return textMap[status] || status
}

const getProjectTypeText = (type: string) => {
  const typeMap = {
    'cross_subject': '跨学科',
    'team_teaching': '团队教学',
    'project_based': '项目式',
    'interdisciplinary': '跨领域',
    'thematic': '主题式'
  }
  return typeMap[type] || type
}

const getSubjectClass = (subject: string) => {
  const classMap = {
    '数学': 'math',
    '科学': 'science',
    '语文': 'language',
    '英语': 'english',
    '历史': 'history',
    '地理': 'geography',
    '艺术': 'art',
    '体育': 'pe',
    '信息技术': 'it',
    '社会': 'social'
  }
  return classMap[subject] || 'default'
}

const getProgressColor = (percentage: number) => {
  if (percentage < 30) return '#f56c6c'
  if (percentage < 70) return '#e6a23c'
  return '#67c23a'
}

const formatDate = (dateStr: string) => {
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}/${date.getDate()}`
}

const handleProjectAction = (command: string) => {
  const [action, projectId] = command.split('_')
  const project = projects.value.find(p => p.id === projectId)
  
  if (!project) return
  
  switch (action) {
    case 'view':
      selectProject(project)
      break
    case 'edit':
      // 编辑项目
      ElMessage.info('编辑功能开发中...')
      break
    case 'collaborate':
      selectedProject.value = project
      collaborationVisible.value = true
      break
    case 'assess':
      // 项目评估
      ElMessage.info('评估功能开发中...')
      break
  }
}

const viewProjectDetails = (project: any) => {
  selectedProject.value = project
  projectDetailVisible.value = true
}

const joinCollaboration = (project: any) => {
  selectedProject.value = project
  collaborationVisible.value = true
}

const updateProgress = async (project: any) => {
  try {
    const { value } = await ElMessageBox.prompt(
      `当前进度: ${project.completion_percentage}%`,
      '更新项目进度',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        inputType: 'number',
        inputValue: project.completion_percentage,
        inputValidator: (value) => {
          const num = parseInt(value)
          if (isNaN(num) || num < 0 || num > 100) {
            return '请输入0-100之间的数字'
          }
          return true
        }
      }
    )
    
    project.completion_percentage = parseInt(value)
    ElMessage.success('进度更新成功')
    
    // 这里应该调用API更新进度
    
  } catch (error) {
    // 用户取消操作
  }
}

const handleProjectUpdate = (updatedProject: any) => {
  const index = projects.value.findIndex(p => p.id === updatedProject.id)
  if (index !== -1) {
    projects.value[index] = { ...projects.value[index], ...updatedProject }
  }
  ElMessage.success('项目更新成功')
}

const handleProjectCreated = (newProject: any) => {
  projects.value.unshift(newProject)
  createProjectVisible.value = false
  ElNotification.success({
    title: '项目创建成功',
    message: `跨学科项目"${newProject.title}"已创建并开始规划`
  })
}

const handleCreateClose = () => {
  createProjectVisible.value = false
}

const handleMeetingScheduled = (meetingData: any) => {
  collaborationVisible.value = false
  ElNotification.success({
    title: '会议已安排',
    message: `协作会议已安排在${meetingData.time}`
  })
}

const loadProjects = async () => {
  try {
    // 这里应该调用API加载项目数据
    console.log('加载项目数据...')
  } catch (error) {
    console.error('加载项目失败:', error)
    ElMessage.error('项目数据加载失败')
  }
}

const loadStats = async () => {
  try {
    // 这里应该调用API加载统计数据
    console.log('加载统计数据...')
  } catch (error) {
    console.error('加载统计失败:', error)
  }
}

// 生命周期
onMounted(() => {
  loadProjects()
  loadStats()
})
</script>

<style scoped>
.cross-curricular-project-manager {
  background: #f5f7fa;
  min-height: 100vh;
  padding: 20px;
}

.manager-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
  padding: 24px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.header-left .manager-title {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px;
}

.title-icon {
  color: #3b82f6;
  font-size: 28px;
}

.manager-subtitle {
  color: #6b7280;
  font-size: 14px;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 16px;
  align-items: center;
}

.project-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 32px;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 24px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: transform 0.2s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: white;
  margin-right: 16px;
}

.stat-icon.active-projects {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stat-icon.total-students {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stat-icon.collaboration-rate {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stat-icon.success-rate {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1f2937;
  line-height: 1;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #6b7280;
}

.main-content {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  min-height: 600px;
}

.projects-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 24px;
  padding: 24px;
}

.project-card {
  background: white;
  border: 2px solid #e5e7eb;
  border-radius: 16px;
  padding: 24px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.project-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
  border-color: #3b82f6;
}

.project-card.status-in_progress {
  border-left: 4px solid #3b82f6;
}

.project-card.status-planning {
  border-left: 4px solid #f59e0b;
}

.project-card.status-review {
  border-left: 4px solid #8b5cf6;
}

.project-card.status-completed {
  border-left: 4px solid #10b981;
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.project-meta {
  display: flex;
  gap: 8px;
  align-items: center;
}

.project-type {
  font-size: 12px;
  color: #6b7280;
  background: #f3f4f6;
  padding: 4px 8px;
  border-radius: 4px;
}

.project-menu {
  cursor: pointer;
  color: #6b7280;
  font-size: 20px;
}

.project-menu:hover {
  color: #3b82f6;
}

.project-title {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px;
  line-height: 1.3;
}

.project-description {
  font-size: 14px;
  color: #6b7280;
  line-height: 1.5;
  margin: 0 0 16px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.graduate-aims,
.subjects-involved,
.teachers-section {
  margin-bottom: 16px;
}

.aims-header,
.subjects-header,
.teachers-header {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  color: #4b5563;
  margin-bottom: 8px;
}

.aims-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.aim-tag {
  background: #eff6ff;
  color: #1d4ed8;
  border: 1px solid #bfdbfe;
}

.subjects-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.subject-chip {
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 500;
  color: white;
}

.subject-chip.math { background: #3b82f6; }
.subject-chip.science { background: #10b981; }
.subject-chip.language { background: #f59e0b; }
.subject-chip.english { background: #ef4444; }
.subject-chip.history { background: #8b5cf6; }
.subject-chip.geography { background: #06b6d4; }
.subject-chip.art { background: #ec4899; }
.subject-chip.pe { background: #84cc16; }
.subject-chip.it { background: #6366f1; }
.subject-chip.social { background: #f97316; }
.subject-chip.default { background: #6b7280; }

.teachers-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.teacher-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  background: #f9fafb;
  border-radius: 20px;
  font-size: 12px;
}

.teacher-item.lead-teacher {
  background: #fef3c7;
  border: 1px solid #fbbf24;
}

.teacher-avatar {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  object-fit: cover;
}

.teacher-name {
  color: #1f2937;
  font-weight: 500;
}

.more-teachers {
  padding: 6px 10px;
  background: #e5e7eb;
  border-radius: 20px;
  font-size: 11px;
  color: #6b7280;
}

.project-progress {
  margin-bottom: 16px;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-size: 13px;
  color: #4b5563;
}

.progress-percentage {
  font-weight: 600;
  color: #1f2937;
}

.project-timeline {
  margin-bottom: 20px;
}

.timeline-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #6b7280;
  margin-bottom: 4px;
}

.timeline-item .urgent {
  color: #ef4444;
  font-weight: 600;
}

.project-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

/* 时间线视图样式 */
.timeline-view {
  padding: 24px;
}

.month-section {
  margin-bottom: 32px;
}

.month-header {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 2px solid #e5e7eb;
}

.month-projects {
  position: relative;
  padding-left: 24px;
}

.month-projects::before {
  content: '';
  position: absolute;
  left: 8px;
  top: 0;
  bottom: 0;
  width: 2px;
  background: #e5e7eb;
}

.timeline-project {
  position: relative;
  margin-bottom: 24px;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 20px;
  margin-left: 16px;
  transition: all 0.2s ease;
}

.timeline-project:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: #3b82f6;
}

.timeline-marker {
  position: absolute;
  left: -28px;
  top: 20px;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #3b82f6;
  border: 3px solid white;
  box-shadow: 0 0 0 2px #e5e7eb;
}

.timeline-project.status-completed .timeline-marker {
  background: #10b981;
}

.timeline-project.status-planning .timeline-marker {
  background: #f59e0b;
}

.timeline-project.status-review .timeline-marker {
  background: #8b5cf6;
}

.timeline-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
}

.timeline-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
}

.timeline-description {
  font-size: 14px;
  color: #6b7280;
  line-height: 1.5;
  margin: 0 0 12px;
}

.timeline-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.timeline-duration {
  font-size: 13px;
  color: #6b7280;
}

.timeline-subjects {
  display: flex;
  gap: 4px;
}

.subject-mini-chip {
  padding: 2px 6px;
  border-radius: 6px;
  font-size: 10px;
  font-weight: 500;
  background: #f3f4f6;
  color: #6b7280;
}

.timeline-actions {
  display: flex;
  gap: 8px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .project-stats {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .projects-grid {
    grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  }
}

@media (max-width: 768px) {
  .cross-curricular-project-manager {
    padding: 12px;
  }
  
  .manager-header {
    flex-direction: column;
    gap: 16px;
  }
  
  .header-actions {
    width: 100%;
    justify-content: space-between;
    flex-wrap: wrap;
  }
  
  .project-stats {
    grid-template-columns: 1fr;
  }
  
  .projects-grid {
    grid-template-columns: 1fr;
    padding: 16px;
  }
  
  .timeline-view {
    padding: 16px;
  }
}

/* 动画效果 */
@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.project-card,
.timeline-project {
  animation: slideInUp 0.3s ease forwards;
}

.project-card:nth-child(2) { animation-delay: 0.1s; }
.project-card:nth-child(3) { animation-delay: 0.2s; }
.project-card:nth-child(4) { animation-delay: 0.3s; }
</style>