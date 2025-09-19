<template>
  <div class="students-view">
    <!-- 页面标题和操作 -->
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">
          <el-icon><User /></el-icon>
          学生管理
        </h1>
        <p class="page-subtitle">查看和管理所有学生信息</p>
      </div>
      <div class="header-actions">
        <el-button @click="refreshData">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
        <el-button type="primary" @click="showAddStudentDialog = true">
          <el-icon><Plus /></el-icon>
          添加学生
        </el-button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-cards">
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon">
            <el-icon><User /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ students.length }}</div>
            <div class="stat-label">学生总数</div>
          </div>
        </div>
      </el-card>
      
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon active">
            <el-icon><SuccessFilled /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ activeStudents }}</div>
            <div class="stat-label">活跃学生</div>
          </div>
        </div>
      </el-card>
      
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon progress">
            <el-icon><DataAnalysis /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ Math.round(averageProgress) }}%</div>
            <div class="stat-label">平均进度</div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 筛选和搜索 -->
    <el-card class="filter-card">
      <div class="filter-content">
        <div class="filter-left">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索学生姓名或学号..."
            class="search-input"
            clearable
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          
          <el-select v-model="selectedClass" placeholder="选择班级" clearable class="class-filter">
            <el-option label="全部班级" value="" />
            <el-option
              v-for="cls in classList"
              :key="cls.id"
              :label="cls.name"
              :value="cls.id"
            />
          </el-select>
          
          <el-select v-model="performanceFilter" placeholder="学习表现" clearable class="performance-filter">
            <el-option label="全部表现" value="" />
            <el-option label="优秀 (90%+)" value="excellent" />
            <el-option label="良好 (70-89%)" value="good" />
            <el-option label="一般 (50-69%)" value="average" />
            <el-option label="待提升 (<50%)" value="poor" />
          </el-select>
        </div>
        
        <div class="filter-right">
          <el-button-group>
            <el-button :type="viewMode === 'grid' ? 'primary' : ''" @click="viewMode = 'grid'">
              <el-icon><Grid /></el-icon>
            </el-button>
            <el-button :type="viewMode === 'table' ? 'primary' : ''" @click="viewMode = 'table'">
              <el-icon><List /></el-icon>
            </el-button>
          </el-button-group>
        </div>
      </div>
    </el-card>

    <!-- 学生列表 - 网格视图 -->
    <div v-if="viewMode === 'grid'" class="students-grid">
      <div
        v-for="student in filteredStudents"
        :key="student.id"
        class="student-card"
        @click="viewStudentDetail(student.id)"
      >
        <div class="student-avatar">
          <img v-if="student.avatar" :src="student.avatar" :alt="student.name" />
          <div v-else class="avatar-placeholder">
            {{ student.name.charAt(0) }}
          </div>
          <div class="status-indicator" :class="student.status"></div>
        </div>
        
        <div class="student-info">
          <h3 class="student-name">{{ student.name }}</h3>
          <p class="student-class">{{ getClassName(student.classId) }}</p>
          <p class="student-id">学号: {{ student.studentId }}</p>
        </div>
        
        <div class="student-stats">
          <div class="stat-item">
            <span class="stat-label">学习进度</span>
            <div class="progress-bar">
              <div 
                class="progress-fill" 
                :style="{ width: student.progress + '%' }"
                :class="getProgressClass(student.progress)"
              ></div>
              <span class="progress-text">{{ student.progress }}%</span>
            </div>
          </div>
          
          <div class="stat-item">
            <span class="stat-label">最后活跃</span>
            <span class="stat-value">{{ formatLastActive(student.lastActive) }}</span>
          </div>
        </div>
        
        <div class="student-actions">
          <el-button size="small" type="text" @click.stop="sendMessage(student.id)">
            <el-icon><Message /></el-icon>
          </el-button>
          <el-button size="small" type="text" @click.stop="viewProgress(student.id)">
            <el-icon><DataAnalysis /></el-icon>
          </el-button>
          <el-dropdown @click.stop>
            <el-button size="small" type="text">
              <el-icon><MoreFilled /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="editStudent(student)">
                  <el-icon><Edit /></el-icon>
                  编辑信息
                </el-dropdown-item>
                <el-dropdown-item @click="viewAssignments(student.id)">
                  <el-icon><Document /></el-icon>
                  查看作业
                </el-dropdown-item>
                <el-dropdown-item divided @click="removeStudent(student.id)">
                  <el-icon><Delete /></el-icon>
                  移除学生
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="filteredStudents.length === 0" class="empty-state">
        <el-icon><UserFilled /></el-icon>
        <h3>没有找到学生</h3>
        <p>尝试调整筛选条件或添加新学生</p>
        <el-button type="primary" @click="showAddStudentDialog = true">
          添加学生
        </el-button>
      </div>
    </div>

    <!-- 学生列表 - 表格视图 -->
    <el-card v-else class="table-card">
      <el-table :data="filteredStudents" style="width: 100%">
        <el-table-column prop="name" label="姓名" width="120">
          <template #default="{ row }">
            <div class="table-student-info">
              <div class="table-avatar">
                <img v-if="row.avatar" :src="row.avatar" :alt="row.name" />
                <div v-else class="avatar-placeholder small">
                  {{ row.name.charAt(0) }}
                </div>
                <div class="status-indicator small" :class="row.status"></div>
              </div>
              <div class="info">
                <div class="name">{{ row.name }}</div>
                <div class="student-id">{{ row.studentId }}</div>
              </div>
            </div>
          </template>
        </el-table-column>
        
        <el-table-column prop="classId" label="班级" width="150">
          <template #default="{ row }">
            {{ getClassName(row.classId) }}
          </template>
        </el-table-column>
        
        <el-table-column prop="progress" label="学习进度" width="120">
          <template #default="{ row }">
            <div class="table-progress">
              <el-progress :percentage="row.progress" :show-text="false" />
              <span class="progress-text">{{ row.progress }}%</span>
            </div>
          </template>
        </el-table-column>
        
        <el-table-column prop="assignmentsCompleted" label="作业完成" width="100">
          <template #default="{ row }">
            {{ row.assignmentsCompleted }}/{{ row.totalAssignments }}
          </template>
        </el-table-column>
        
        <el-table-column prop="lastActive" label="最后活跃" width="120">
          <template #default="{ row }">
            {{ formatLastActive(row.lastActive) }}
          </template>
        </el-table-column>
        
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="sendMessage(row.id)">
              <el-icon><Message /></el-icon>
              消息
            </el-button>
            <el-button size="small" @click="viewProgress(row.id)">
              <el-icon><DataAnalysis /></el-icon>
              进度
            </el-button>
            <el-dropdown>
              <el-button size="small">
                更多
                <el-icon><ArrowDown /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item @click="editStudent(row)">
                    <el-icon><Edit /></el-icon>
                    编辑信息
                  </el-dropdown-item>
                  <el-dropdown-item @click="viewAssignments(row.id)">
                    <el-icon><Document /></el-icon>
                    查看作业
                  </el-dropdown-item>
                  <el-dropdown-item divided @click="removeStudent(row.id)">
                    <el-icon><Delete /></el-icon>
                    移除学生
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 添加学生对话框 -->
    <el-dialog
      v-model="showAddStudentDialog"
      title="添加新学生"
      width="500px"
      @close="resetAddForm"
    >
      <el-form :model="addForm" :rules="addRules" ref="addFormRef" label-width="80px">
        <el-form-item label="学生姓名" prop="name">
          <el-input v-model="addForm.name" placeholder="请输入学生姓名" />
        </el-form-item>
        
        <el-form-item label="学号" prop="studentId">
          <el-input v-model="addForm.studentId" placeholder="请输入学号" />
        </el-form-item>
        
        <el-form-item label="所属班级" prop="classId">
          <el-select v-model="addForm.classId" placeholder="选择班级">
            <el-option
              v-for="cls in classList"
              :key="cls.id"
              :label="cls.name"
              :value="cls.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="addForm.email" placeholder="请输入邮箱地址" />
        </el-form-item>
        
        <el-form-item label="联系电话" prop="phone">
          <el-input v-model="addForm.phone" placeholder="请输入联系电话" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showAddStudentDialog = false">取消</el-button>
          <el-button type="primary" @click="addStudent">确认添加</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  User, Plus, Search, Grid, List, MoreFilled, Message, DataAnalysis,
  Edit, Delete, Document, UserFilled, SuccessFilled, Refresh, ArrowDown
} from '@element-plus/icons-vue'

const router = useRouter()

// 响应式数据
const searchKeyword = ref('')
const selectedClass = ref('')
const performanceFilter = ref('')
const viewMode = ref('grid')
const showAddStudentDialog = ref(false)
const addFormRef = ref()

// 模拟数据
const classList = ref([
  { id: '1', name: '高二(1)班数学' },
  { id: '2', name: '高一(3)班英语' },
  { id: '3', name: '高三(2)班物理' }
])

const students = ref([
  {
    id: '1',
    name: '张小明',
    studentId: 'S20240001',
    classId: '1',
    progress: 85,
    status: 'online',
    lastActive: new Date(Date.now() - 1000 * 60 * 30), // 30分钟前
    assignmentsCompleted: 8,
    totalAssignments: 10,
    avatar: '',
    email: 'zhang@example.com',
    phone: '138****1234'
  },
  {
    id: '2',
    name: '李小红',
    studentId: 'S20240002',
    classId: '1',
    progress: 92,
    status: 'offline',
    lastActive: new Date(Date.now() - 1000 * 60 * 60 * 2), // 2小时前
    assignmentsCompleted: 10,
    totalAssignments: 10,
    avatar: '',
    email: 'li@example.com',
    phone: '139****5678'
  },
  {
    id: '3',
    name: '王小刚',
    studentId: 'S20240003',
    classId: '2',
    progress: 67,
    status: 'online',
    lastActive: new Date(Date.now() - 1000 * 60 * 10), // 10分钟前
    assignmentsCompleted: 6,
    totalAssignments: 9,
    avatar: '',
    email: 'wang@example.com',
    phone: '137****9012'
  },
  {
    id: '4',
    name: '刘小丽',
    studentId: 'S20240004',
    classId: '3',
    progress: 78,
    status: 'away',
    lastActive: new Date(Date.now() - 1000 * 60 * 60 * 24), // 1天前
    assignmentsCompleted: 7,
    totalAssignments: 8,
    avatar: '',
    email: 'liu@example.com',
    phone: '136****3456'
  }
])

// 添加表单
const addForm = ref({
  name: '',
  studentId: '',
  classId: '',
  email: '',
  phone: ''
})

const addRules = {
  name: [
    { required: true, message: '请输入学生姓名', trigger: 'blur' }
  ],
  studentId: [
    { required: true, message: '请输入学号', trigger: 'blur' }
  ],
  classId: [
    { required: true, message: '请选择班级', trigger: 'change' }
  ],
  email: [
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ]
}

// 计算属性
const filteredStudents = computed(() => {
  let filtered = students.value

  // 搜索过滤
  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase()
    filtered = filtered.filter(student =>
      student.name.toLowerCase().includes(keyword) ||
      student.studentId.toLowerCase().includes(keyword)
    )
  }

  // 班级过滤
  if (selectedClass.value) {
    filtered = filtered.filter(student => student.classId === selectedClass.value)
  }

  // 表现过滤
  if (performanceFilter.value) {
    filtered = filtered.filter(student => {
      switch (performanceFilter.value) {
        case 'excellent': return student.progress >= 90
        case 'good': return student.progress >= 70 && student.progress < 90
        case 'average': return student.progress >= 50 && student.progress < 70
        case 'poor': return student.progress < 50
        default: return true
      }
    })
  }

  return filtered
})

const activeStudents = computed(() => {
  return students.value.filter(student => student.status === 'online').length
})

const averageProgress = computed(() => {
  if (students.value.length === 0) return 0
  const total = students.value.reduce((sum, student) => sum + student.progress, 0)
  return total / students.value.length
})

// 方法
const getClassName = (classId: string) => {
  const cls = classList.value.find(c => c.id === classId)
  return cls ? cls.name : '未分班'
}

const getProgressClass = (progress: number) => {
  if (progress >= 90) return 'excellent'
  if (progress >= 70) return 'good'
  if (progress >= 50) return 'average'
  return 'poor'
}

const formatLastActive = (date: Date) => {
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const minutes = Math.floor(diff / (1000 * 60))
  const hours = Math.floor(diff / (1000 * 60 * 60))
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))

  if (days > 0) return `${days}天前`
  if (hours > 0) return `${hours}小时前`
  if (minutes > 0) return `${minutes}分钟前`
  return '刚刚'
}

const viewStudentDetail = (studentId: string) => {
  ElMessage.info('学生详情功能开发中...')
}

const sendMessage = (studentId: string) => {
  ElMessage.info('发送消息功能开发中...')
}

const viewProgress = (studentId: string) => {
  ElMessage.info('查看进度功能开发中...')
}

const editStudent = (student: any) => {
  ElMessage.info('编辑学生功能开发中...')
}

const viewAssignments = (studentId: string) => {
  ElMessage.info('查看作业功能开发中...')
}

const removeStudent = async (studentId: string) => {
  try {
    await ElMessageBox.confirm(
      '确定要移除这个学生吗？移除后无法恢复。',
      '确认移除',
      {
        confirmButtonText: '确定移除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const index = students.value.findIndex(s => s.id === studentId)
    if (index > -1) {
      students.value.splice(index, 1)
      ElMessage.success('学生已移除')
    }
  } catch {
    // 用户取消
  }
}

const addStudent = async () => {
  if (!addFormRef.value) return
  
  try {
    await addFormRef.value.validate()
    
    const newStudent = {
      id: Date.now().toString(),
      name: addForm.value.name,
      studentId: addForm.value.studentId,
      classId: addForm.value.classId,
      progress: 0,
      status: 'offline',
      lastActive: new Date(),
      assignmentsCompleted: 0,
      totalAssignments: 0,
      avatar: '',
      email: addForm.value.email,
      phone: addForm.value.phone
    }
    
    students.value.push(newStudent)
    ElMessage.success('学生添加成功！')
    showAddStudentDialog.value = false
    resetAddForm()
  } catch (error) {
    console.error('添加学生失败:', error)
  }
}

const resetAddForm = () => {
  addForm.value = {
    name: '',
    studentId: '',
    classId: '',
    email: '',
    phone: ''
  }
  addFormRef.value?.resetFields()
}

const refreshData = () => {
  ElMessage.success('数据已刷新')
}

onMounted(() => {
  console.log('Students view mounted')
})
</script>

<style scoped>
.students-view {
  padding: 24px;
  background: #f5f5f5;
  min-height: 100vh;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.header-left .page-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 24px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 8px 0;
}

.page-subtitle {
  color: #666;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  border: none;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 20px;
}

.stat-icon.active {
  background: linear-gradient(135deg, #4caf50 0%, #45a049 100%);
}

.stat-icon.progress {
  background: linear-gradient(135deg, #ff9800 0%, #f57c00 100%);
}

.stat-number {
  font-size: 24px;
  font-weight: 600;
  color: #1a1a1a;
  line-height: 1;
}

.stat-label {
  color: #666;
  font-size: 14px;
  margin-top: 4px;
}

.filter-card {
  margin-bottom: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.filter-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-left {
  display: flex;
  gap: 16px;
  align-items: center;
}

.search-input {
  width: 250px;
}

.class-filter,
.performance-filter {
  width: 150px;
}

.students-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

.student-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
  cursor: pointer;
  position: relative;
}

.student-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.student-avatar {
  position: relative;
  width: 60px;
  height: 60px;
  margin: 0 auto 16px;
}

.student-avatar img {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
}

.avatar-placeholder {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 24px;
  font-weight: 600;
}

.avatar-placeholder.small {
  width: 32px;
  height: 32px;
  font-size: 14px;
}

.status-indicator {
  position: absolute;
  bottom: 2px;
  right: 2px;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  border: 2px solid white;
}

.status-indicator.small {
  width: 10px;
  height: 10px;
  border-width: 1px;
}

.status-indicator.online { background: #4caf50; }
.status-indicator.away { background: #ff9800; }
.status-indicator.offline { background: #9e9e9e; }

.student-info {
  text-align: center;
  margin-bottom: 16px;
}

.student-name {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 4px 0;
}

.student-class {
  color: #666;
  font-size: 14px;
  margin: 0 0 4px 0;
}

.student-id {
  color: #999;
  font-size: 12px;
  margin: 0;
}

.student-stats {
  margin-bottom: 16px;
}

.stat-item {
  margin-bottom: 12px;
}

.stat-item:last-child {
  margin-bottom: 0;
}

.stat-label {
  display: block;
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.progress-bar {
  position: relative;
  height: 6px;
  background: #e0e0e0;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.3s ease;
}

.progress-fill.excellent { background: #4caf50; }
.progress-fill.good { background: #2196f3; }
.progress-fill.average { background: #ff9800; }
.progress-fill.poor { background: #f44336; }

.progress-text {
  position: absolute;
  right: 0;
  top: 8px;
  font-size: 12px;
  color: #666;
}

.stat-value {
  font-size: 14px;
  color: #1a1a1a;
}

.student-actions {
  display: flex;
  justify-content: center;
  gap: 8px;
  padding-top: 12px;
  border-top: 1px solid #eee;
}

.table-student-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.table-avatar {
  position: relative;
  width: 32px;
  height: 32px;
  flex-shrink: 0;
}

.table-avatar img {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
}

.info .name {
  font-weight: 500;
  color: #1a1a1a;
}

.info .student-id {
  font-size: 12px;
  color: #666;
}

.table-progress {
  display: flex;
  align-items: center;
  gap: 8px;
}

.table-progress .el-progress {
  width: 60px;
}

.table-progress .progress-text {
  font-size: 12px;
  color: #666;
}

.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 60px 20px;
  color: #666;
}

.empty-state .el-icon {
  font-size: 48px;
  color: #ddd;
  margin-bottom: 16px;
}

.empty-state h3 {
  margin: 0 0 8px 0;
  font-size: 18px;
}

.empty-state p {
  margin: 0 0 20px 0;
}

@media (max-width: 768px) {
  .students-view {
    padding: 16px;
  }
  
  .page-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .stats-cards {
    grid-template-columns: 1fr;
  }
  
  .filter-content {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .filter-left {
    flex-direction: column;
    gap: 12px;
  }
  
  .search-input,
  .class-filter,
  .performance-filter {
    width: 100%;
  }
  
  .students-grid {
    grid-template-columns: 1fr;
  }
}
</style>