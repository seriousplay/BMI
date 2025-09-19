<template>
  <div class="assignments-view">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">
          <el-icon><EditPen /></el-icon>
          作业管理
        </h1>
        <p class="page-description">智能作业布置与批改，提升教学效率</p>
      </div>
      <div class="header-right">
        <el-button type="primary" :icon="Plus" @click="createAssignment">
          布置新作业
        </el-button>
      </div>
    </div>

    <!-- 快速统计 -->
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-value">{{ assignmentStats.total }}</div>
        <div class="stat-label">
          <el-icon><Document /></el-icon>
          总作业数
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ assignmentStats.pending }}</div>
        <div class="stat-label">
          <el-icon><Clock /></el-icon>
          待批改
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ assignmentStats.graded }}</div>
        <div class="stat-label">
          <el-icon><Check /></el-icon>
          已批改
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ assignmentStats.avgScore }}</div>
        <div class="stat-label">
          <el-icon><TrophyBase /></el-icon>
          平均分数
        </div>
      </div>
    </div>

    <!-- 过滤和搜索 -->
    <div class="filter-section">
      <div class="filter-left">
        <el-input
          v-model="searchQuery"
          placeholder="搜索作业标题..."
          :prefix-icon="Search"
          class="search-input"
          clearable
        />
        <el-select v-model="filterStatus" placeholder="选择状态" clearable>
          <el-option label="全部状态" value="" />
          <el-option label="进行中" value="active" />
          <el-option label="已截止" value="ended" />
          <el-option label="草稿" value="draft" />
        </el-select>
        <el-select v-model="filterClass" placeholder="选择班级" clearable>
          <el-option label="全部班级" value="" />
          <el-option label="九年级1班" value="grade9-1" />
          <el-option label="九年级2班" value="grade9-2" />
          <el-option label="八年级1班" value="grade8-1" />
        </el-select>
      </div>
      <div class="filter-right">
        <el-button-group>
          <el-button :type="viewMode === 'cards' ? 'primary' : ''" @click="viewMode = 'cards'">
            <el-icon><Grid /></el-icon>
          </el-button>
          <el-button :type="viewMode === 'table' ? 'primary' : ''" @click="viewMode = 'table'">
            <el-icon><List /></el-icon>
          </el-button>
        </el-button-group>
      </div>
    </div>

    <!-- 作业列表 - 卡片视图 -->
    <div v-if="viewMode === 'cards'" class="assignments-grid">
      <div
        v-for="assignment in filteredAssignments"
        :key="assignment.id"
        class="assignment-card"
        @click="viewAssignment(assignment)"
      >
        <div class="assignment-header">
          <div class="assignment-status" :class="assignment.status">
            <el-icon v-if="assignment.status === 'active'"><Clock /></el-icon>
            <el-icon v-else-if="assignment.status === 'ended'"><Check /></el-icon>
            <el-icon v-else><Edit /></el-icon>
            {{ assignment.statusText }}
          </div>
          <el-dropdown @command="handleAssignmentAction">
            <el-button size="small" type="text">
              <el-icon><MoreFilled /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item :command="{ action: 'view', assignment }">
                  <el-icon><View /></el-icon>查看详情
                </el-dropdown-item>
                <el-dropdown-item :command="{ action: 'edit', assignment }">
                  <el-icon><Edit /></el-icon>编辑
                </el-dropdown-item>
                <el-dropdown-item :command="{ action: 'grade', assignment }">
                  <el-icon><EditPen /></el-icon>批改
                </el-dropdown-item>
                <el-dropdown-item :command="{ action: 'duplicate', assignment }">
                  <el-icon><CopyDocument /></el-icon>复制
                </el-dropdown-item>
                <el-dropdown-item :command="{ action: 'delete', assignment }" divided>
                  <el-icon><Delete /></el-icon>删除
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
        
        <div class="assignment-content">
          <h3 class="assignment-title">{{ assignment.title }}</h3>
          <p class="assignment-description">{{ assignment.description }}</p>
          
          <div class="assignment-meta">
            <div class="meta-item">
              <el-icon><School /></el-icon>
              {{ assignment.className }}
            </div>
            <div class="meta-item">
              <el-icon><Calendar /></el-icon>
              {{ assignment.dueDate }}
            </div>
            <div class="meta-item">
              <el-icon><User /></el-icon>
              {{ assignment.submittedCount }}/{{ assignment.totalStudents }}
            </div>
          </div>

          <div class="assignment-progress">
            <div class="progress-info">
              <span>提交进度</span>
              <span>{{ Math.round((assignment.submittedCount / assignment.totalStudents) * 100) }}%</span>
            </div>
            <el-progress
              :percentage="Math.round((assignment.submittedCount / assignment.totalStudents) * 100)"
              :color="getProgressColor(assignment.submittedCount / assignment.totalStudents)"
              :show-text="false"
            />
          </div>
        </div>

        <div class="assignment-actions">
          <el-button
            size="small"
            type="primary"
            @click.stop="gradeAssignment(assignment)"
            :disabled="assignment.submittedCount === 0"
          >
            <el-icon><EditPen /></el-icon>
            批改 ({{ assignment.pendingGrade }})
          </el-button>
          <el-button size="small" @click.stop="viewSubmissions(assignment)">
            <el-icon><View /></el-icon>
            查看提交
          </el-button>
        </div>
      </div>
      
      <!-- 新建作业卡片 -->
      <div class="assignment-card new-assignment-card" @click="createAssignment">
        <div class="new-assignment-content">
          <el-icon class="new-assignment-icon"><Plus /></el-icon>
          <h3>布置新作业</h3>
          <p>使用AI助手快速生成作业内容</p>
        </div>
      </div>
    </div>

    <!-- 作业列表 - 表格视图 -->
    <div v-else class="assignments-table">
      <el-table :data="filteredAssignments" style="width: 100%">
        <el-table-column prop="title" label="作业标题" min-width="200">
          <template #default="{ row }">
            <div class="assignment-title-cell">
              <div class="title-text">{{ row.title }}</div>
              <div class="description-text">{{ row.description }}</div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="className" label="班级" width="120" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusTagType(row.status)" size="small">
              {{ row.statusText }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="提交情况" width="150">
          <template #default="{ row }">
            <div class="submission-cell">
              <span>{{ row.submittedCount }}/{{ row.totalStudents }}</span>
              <el-progress
                :percentage="Math.round((row.submittedCount / row.totalStudents) * 100)"
                :show-text="false"
                :stroke-width="6"
              />
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="dueDate" label="截止时间" width="120" />
        <el-table-column prop="pendingGrade" label="待批改" width="100">
          <template #default="{ row }">
            <el-badge :value="row.pendingGrade" :max="99" type="warning" />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="viewAssignment(row)">查看</el-button>
            <el-button
              size="small"
              type="primary"
              @click="gradeAssignment(row)"
              :disabled="row.pendingGrade === 0"
            >
              批改
            </el-button>
            <el-dropdown @command="handleAssignmentAction">
              <el-button size="small" type="text">
                <el-icon><MoreFilled /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item :command="{ action: 'edit', assignment: row }">
                    编辑
                  </el-dropdown-item>
                  <el-dropdown-item :command="{ action: 'duplicate', assignment: row }">
                    复制
                  </el-dropdown-item>
                  <el-dropdown-item :command="{ action: 'delete', assignment: row }" divided>
                    删除
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- AI批改助手 -->
    <div class="ai-grading-panel">
      <div class="panel-header">
        <h3>
          <el-icon><MagicStick /></el-icon>
          AI智能批改助手
        </h3>
        <el-button size="small" @click="toggleGradingAssistant">
          {{ showGradingAssistant ? '收起' : '展开' }}
        </el-button>
      </div>
      <div v-show="showGradingAssistant" class="panel-content">
        <el-tabs v-model="gradingTab">
          <el-tab-pane label="快速批改" name="quick">
            <div class="quick-grading">
              <div class="grading-options">
                <el-select v-model="selectedAssignment" placeholder="选择要批改的作业">
                  <el-option
                    v-for="assignment in pendingAssignments"
                    :key="assignment.id"
                    :label="assignment.title"
                    :value="assignment.id"
                  />
                </el-select>
                <el-button type="primary" @click="startAIGrading" :loading="aiGrading">
                  <el-icon><MagicStick /></el-icon>
                  开始AI批改
                </el-button>
              </div>
              <div v-if="aiGrading" class="grading-progress">
                <el-progress :percentage="gradingProgress" />
                <p>AI正在分析学生答案，请稍候...</p>
              </div>
            </div>
          </el-tab-pane>
          <el-tab-pane label="批改标准" name="criteria">
            <div class="grading-criteria">
              <el-form :model="gradingCriteria" label-width="120px">
                <el-form-item label="评分维度">
                  <el-checkbox-group v-model="gradingCriteria.dimensions">
                    <el-checkbox label="accuracy">答案准确性</el-checkbox>
                    <el-checkbox label="completeness">答案完整性</el-checkbox>
                    <el-checkbox label="reasoning">推理过程</el-checkbox>
                    <el-checkbox label="presentation">表达清晰度</el-checkbox>
                  </el-checkbox-group>
                </el-form-item>
                <el-form-item label="严格程度">
                  <el-radio-group v-model="gradingCriteria.strictness">
                    <el-radio label="lenient">宽松</el-radio>
                    <el-radio label="moderate">适中</el-radio>
                    <el-radio label="strict">严格</el-radio>
                  </el-radio-group>
                </el-form-item>
                <el-form-item label="附加评语">
                  <el-switch v-model="gradingCriteria.includeComments" />
                </el-form-item>
              </el-form>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  EditPen,
  Plus,
  Document,
  Clock,
  Check,
  TrophyBase,
  Search,
  Grid,
  List,
  View,
  MoreFilled,
  Edit,
  CopyDocument,
  Delete,
  School,
  Calendar,
  User,
  MagicStick
} from '@element-plus/icons-vue'

// 数据定义
const viewMode = ref<'cards' | 'table'>('cards')
const searchQuery = ref('')
const filterStatus = ref('')
const filterClass = ref('')
const showGradingAssistant = ref(false)
const gradingTab = ref('quick')
const selectedAssignment = ref('')
const aiGrading = ref(false)
const gradingProgress = ref(0)

// 统计数据
const assignmentStats = ref({
  total: 42,
  pending: 15,
  graded: 27,
  avgScore: 85.6
})

// 批改标准
const gradingCriteria = ref({
  dimensions: ['accuracy', 'completeness'],
  strictness: 'moderate',
  includeComments: true
})

// 作业数据
const assignments = ref([
  {
    id: 1,
    title: '数学函数综合练习',
    description: '包含一次函数、二次函数的图像与性质相关题目',
    className: '九年级1班',
    status: 'active',
    statusText: '进行中',
    dueDate: '2024-01-20',
    submittedCount: 28,
    totalStudents: 35,
    pendingGrade: 12,
    createTime: '2024-01-15'
  },
  {
    id: 2,
    title: '英语阅读理解训练',
    description: '科技类文章阅读理解，提升学生阅读能力',
    className: '九年级2班',
    status: 'ended',
    statusText: '已截止',
    dueDate: '2024-01-18',
    submittedCount: 32,
    totalStudents: 33,
    pendingGrade: 5,
    createTime: '2024-01-12'
  },
  {
    id: 3,
    title: '历史专题研究作业',
    description: '关于近代中国历史发展的研究性作业',
    className: '九年级1班',
    status: 'active',
    statusText: '进行中',
    dueDate: '2024-01-25',
    submittedCount: 15,
    totalStudents: 35,
    pendingGrade: 8,
    createTime: '2024-01-14'
  },
  {
    id: 4,
    title: '物理实验报告',
    description: '电路实验的观察记录与分析报告',
    className: '八年级1班',
    status: 'draft',
    statusText: '草稿',
    dueDate: '2024-01-30',
    submittedCount: 0,
    totalStudents: 30,
    pendingGrade: 0,
    createTime: '2024-01-16'
  }
])

// 计算属性
const filteredAssignments = computed(() => {
  let filtered = assignments.value

  if (searchQuery.value) {
    filtered = filtered.filter(assignment => 
      assignment.title.includes(searchQuery.value) ||
      assignment.description.includes(searchQuery.value)
    )
  }

  if (filterStatus.value) {
    filtered = filtered.filter(assignment => assignment.status === filterStatus.value)
  }

  if (filterClass.value) {
    filtered = filtered.filter(assignment => assignment.className === filterClass.value)
  }

  return filtered
})

const pendingAssignments = computed(() => {
  return assignments.value.filter(assignment => assignment.pendingGrade > 0)
})

// 方法定义
const getProgressColor = (ratio: number) => {
  if (ratio < 0.3) return '#f56565'
  if (ratio < 0.7) return '#ed8936'
  return '#48bb78'
}

const getStatusTagType = (status: string) => {
  const types: Record<string, string> = {
    'active': 'success',
    'ended': 'info',
    'draft': 'warning'
  }
  return types[status] || ''
}

const createAssignment = () => {
  ElMessage.success('跳转到作业创建页面')
}

const viewAssignment = (assignment: any) => {
  ElMessage.info(`查看作业: ${assignment.title}`)
}

const gradeAssignment = (assignment: any) => {
  ElMessage.info(`批改作业: ${assignment.title}`)
}

const viewSubmissions = (assignment: any) => {
  ElMessage.info(`查看提交情况: ${assignment.title}`)
}

const handleAssignmentAction = ({ action, assignment }: any) => {
  switch (action) {
    case 'view':
      viewAssignment(assignment)
      break
    case 'edit':
      ElMessage.info(`编辑作业: ${assignment.title}`)
      break
    case 'grade':
      gradeAssignment(assignment)
      break
    case 'duplicate':
      ElMessage.success(`作业 "${assignment.title}" 已复制`)
      break
    case 'delete':
      ElMessageBox.confirm(`确定要删除作业 "${assignment.title}" 吗？`, '确认删除', {
        type: 'warning'
      }).then(() => {
        ElMessage.success('作业已删除')
      }).catch(() => {
        ElMessage.info('已取消删除')
      })
      break
  }
}

const toggleGradingAssistant = () => {
  showGradingAssistant.value = !showGradingAssistant.value
}

const startAIGrading = () => {
  if (!selectedAssignment.value) {
    ElMessage.warning('请选择要批改的作业')
    return
  }
  
  aiGrading.value = true
  gradingProgress.value = 0
  
  // 模拟AI批改进度
  const interval = setInterval(() => {
    gradingProgress.value += 10
    if (gradingProgress.value >= 100) {
      clearInterval(interval)
      aiGrading.value = false
      ElMessage.success('AI批改完成！')
    }
  }, 300)
}

onMounted(() => {
  console.log('Assignments view mounted')
})
</script>

<style scoped>
.assignments-view {
  padding: 1.5rem;
  background-color: #f8f9fc;
  min-height: calc(100vh - 60px);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.header-left {
  flex: 1;
}

.page-title {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1.8rem;
  font-weight: 600;
  color: #1a202c;
  margin: 0 0 0.5rem 0;
}

.page-description {
  color: #64748b;
  margin: 0;
  font-size: 1rem;
}

.header-right {
  flex-shrink: 0;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.stat-card {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  text-align: center;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: #4f46e5;
  margin-bottom: 0.5rem;
}

.stat-label {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.25rem;
  color: #64748b;
  font-size: 0.875rem;
}

.filter-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  padding: 1rem;
  border-radius: 12px;
  margin-bottom: 2rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.filter-left {
  display: flex;
  gap: 1rem;
  flex: 1;
}

.search-input {
  width: 300px;
}

.filter-right {
  flex-shrink: 0;
}

.assignments-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.assignment-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  transition: all 0.2s;
  cursor: pointer;
}

.assignment-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.assignment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.assignment-status {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.375rem 0.75rem;
  border-radius: 20px;
  font-size: 0.875rem;
  font-weight: 500;
}

.assignment-status.active {
  background: #def7ec;
  color: #03543f;
}

.assignment-status.ended {
  background: #e1effe;
  color: #1e3a8a;
}

.assignment-status.draft {
  background: #fef3c7;
  color: #92400e;
}

.assignment-content {
  margin-bottom: 1.5rem;
}

.assignment-title {
  font-size: 1.125rem;
  font-weight: 600;
  color: #1a202c;
  margin: 0 0 0.5rem 0;
  line-height: 1.4;
}

.assignment-description {
  color: #64748b;
  font-size: 0.875rem;
  line-height: 1.5;
  margin: 0 0 1rem 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.assignment-meta {
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.875rem;
  color: #64748b;
}

.assignment-progress {
  margin-bottom: 1rem;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
  font-size: 0.875rem;
  color: #374151;
}

.assignment-actions {
  display: flex;
  gap: 0.75rem;
}

.new-assignment-card {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 280px;
  border: 2px dashed #d1d5db;
  background: #f9fafb;
}

.new-assignment-card:hover {
  border-color: #4f46e5;
  background: #f0f4ff;
}

.new-assignment-content {
  text-align: center;
  color: #6b7280;
}

.new-assignment-icon {
  font-size: 3rem;
  color: #4f46e5;
  margin-bottom: 1rem;
}

.new-assignment-content h3 {
  margin: 0 0 0.5rem 0;
  font-size: 1.125rem;
  color: #374151;
}

.new-assignment-content p {
  margin: 0;
  font-size: 0.875rem;
}

.assignments-table {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-bottom: 2rem;
}

.assignment-title-cell {
  padding: 0.5rem 0;
}

.title-text {
  font-weight: 500;
  color: #1a202c;
  margin-bottom: 0.25rem;
}

.description-text {
  font-size: 0.875rem;
  color: #64748b;
}

.submission-cell {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.ai-grading-panel {
  background: white;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.panel-header h3 {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0;
  font-size: 1.125rem;
}

.panel-content {
  padding: 1.5rem;
}

.quick-grading {
  max-width: 600px;
}

.grading-options {
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
}

.grading-progress {
  padding: 1rem;
  background: #f8f9fc;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.grading-progress p {
  margin: 0.5rem 0 0 0;
  font-size: 0.875rem;
  color: #6b7280;
}

.grading-criteria {
  max-width: 500px;
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: 1rem;
    align-items: flex-start;
  }

  .filter-section {
    flex-direction: column;
    gap: 1rem;
  }

  .filter-left {
    flex-direction: column;
  }

  .search-input {
    width: 100%;
  }

  .assignments-grid {
    grid-template-columns: 1fr;
  }

  .stats-cards {
    grid-template-columns: repeat(2, 1fr);
  }

  .assignment-meta {
    flex-direction: column;
    gap: 0.5rem;
  }

  .assignment-actions {
    flex-direction: column;
  }

  .grading-options {
    flex-direction: column;
  }
}
</style>