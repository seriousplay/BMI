<template>
  <div class="classes-view">
    <!-- 页面标题和操作 -->
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">
          <el-icon><School /></el-icon>
          班级管理
        </h1>
        <p class="page-subtitle">管理您的班级和学生</p>
      </div>
      <div class="header-actions">
        <el-button type="primary" @click="showCreateClassDialog = true">
          <el-icon><Plus /></el-icon>
          创建班级
        </el-button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-cards">
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon">
            <el-icon><School /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ classes.length }}</div>
            <div class="stat-label">管理班级</div>
          </div>
        </div>
      </el-card>
      
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon">
            <el-icon><User /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ totalStudents }}</div>
            <div class="stat-label">学生总数</div>
          </div>
        </div>
      </el-card>
      
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-icon">
            <el-icon><DataAnalysis /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ Math.round(averageProgress) }}%</div>
            <div class="stat-label">平均进度</div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 班级列表 -->
    <el-card class="classes-card">
      <template #header>
        <div class="card-header">
          <span>我的班级</span>
          <el-input
            v-model="searchKeyword"
            placeholder="搜索班级..."
            class="search-input"
            clearable
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </div>
      </template>

      <div class="classes-grid">
        <div 
          v-for="classItem in filteredClasses" 
          :key="classItem.id"
          class="class-card"
          @click="goToClassDetail(classItem.id)"
        >
          <div class="class-cover">
            <div class="class-subject-tag" :class="getSubjectClass(classItem.subject)">
              {{ classItem.subject }}
            </div>
            <div class="class-actions">
              <el-dropdown>
                <el-button type="text" class="action-btn">
                  <el-icon><MoreFilled /></el-icon>
                </el-button>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item @click.stop="editClass(classItem)">
                      <el-icon><Edit /></el-icon>
                      编辑班级
                    </el-dropdown-item>
                    <el-dropdown-item @click.stop="viewStudents(classItem.id)">
                      <el-icon><User /></el-icon>
                      查看学生
                    </el-dropdown-item>
                    <el-dropdown-item divided @click.stop="deleteClass(classItem.id)">
                      <el-icon><Delete /></el-icon>
                      删除班级
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </div>
          
          <div class="class-info">
            <h3 class="class-name">{{ classItem.name }}</h3>
            <p class="class-description">{{ classItem.description }}</p>
            
            <div class="class-meta">
              <div class="meta-item">
                <el-icon><User /></el-icon>
                <span>{{ classItem.studentCount }} 学生</span>
              </div>
              <div class="meta-item">
                <el-icon><Calendar /></el-icon>
                <span>{{ classItem.schedule }}</span>
              </div>
            </div>
            
            <div class="class-progress">
              <div class="progress-label">
                <span>学习进度</span>
                <span>{{ classItem.progress }}%</span>
              </div>
              <el-progress :percentage="classItem.progress" :show-text="false" />
            </div>
          </div>
        </div>

        <!-- 空状态 -->
        <div v-if="filteredClasses.length === 0" class="empty-state">
          <el-icon><DocumentAdd /></el-icon>
          <h3>还没有班级</h3>
          <p>创建您的第一个班级开始教学吧</p>
          <el-button type="primary" @click="showCreateClassDialog = true">
            创建班级
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 创建班级对话框 -->
    <el-dialog
      v-model="showCreateClassDialog"
      title="创建新班级"
      width="500px"
      @close="resetCreateForm"
    >
      <el-form :model="createForm" :rules="createRules" ref="createFormRef" label-width="80px">
        <el-form-item label="班级名称" prop="name">
          <el-input v-model="createForm.name" placeholder="请输入班级名称" />
        </el-form-item>
        
        <el-form-item label="学科" prop="subject">
          <el-select v-model="createForm.subject" placeholder="选择学科">
            <el-option label="数学" value="数学" />
            <el-option label="语文" value="语文" />
            <el-option label="英语" value="英语" />
            <el-option label="物理" value="物理" />
            <el-option label="化学" value="化学" />
            <el-option label="生物" value="生物" />
            <el-option label="历史" value="历史" />
            <el-option label="地理" value="地理" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="班级描述" prop="description">
          <el-input
            v-model="createForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入班级描述"
          />
        </el-form-item>
        
        <el-form-item label="上课时间" prop="schedule">
          <el-input v-model="createForm.schedule" placeholder="如：周一 14:00-15:30" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showCreateClassDialog = false">取消</el-button>
          <el-button type="primary" @click="createClass">确认创建</el-button>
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
  School, User, DataAnalysis, Plus, Search, MoreFilled,
  Edit, Delete, Calendar, DocumentAdd
} from '@element-plus/icons-vue'

const router = useRouter()

// 响应式数据
const searchKeyword = ref('')
const showCreateClassDialog = ref(false)
const createFormRef = ref()

// 班级数据
const classes = ref([
  {
    id: '1',
    name: '高二(1)班数学',
    subject: '数学',
    description: '高二数学基础班，重点学习函数与方程',
    studentCount: 35,
    schedule: '周一、三、五 14:00-15:30',
    progress: 75,
    createdAt: '2024-09-01'
  },
  {
    id: '2',
    name: '高一(3)班英语',
    subject: '英语',
    description: '高一英语提高班，注重听说读写全面发展',
    studentCount: 32,
    schedule: '周二、四 10:00-11:30',
    progress: 68,
    createdAt: '2024-09-01'
  },
  {
    id: '3',
    name: '高三(2)班物理',
    subject: '物理',
    description: '高考物理冲刺班，重点突破力学和电学',
    studentCount: 28,
    schedule: '周一、三 15:45-17:15',
    progress: 82,
    createdAt: '2024-09-01'
  }
])

// 创建表单
const createForm = ref({
  name: '',
  subject: '',
  description: '',
  schedule: ''
})

const createRules = {
  name: [
    { required: true, message: '请输入班级名称', trigger: 'blur' }
  ],
  subject: [
    { required: true, message: '请选择学科', trigger: 'change' }
  ]
}

// 计算属性
const filteredClasses = computed(() => {
  if (!searchKeyword.value) return classes.value
  return classes.value.filter(item =>
    item.name.toLowerCase().includes(searchKeyword.value.toLowerCase()) ||
    item.subject.toLowerCase().includes(searchKeyword.value.toLowerCase())
  )
})

const totalStudents = computed(() => {
  return classes.value.reduce((sum, cls) => sum + cls.studentCount, 0)
})

const averageProgress = computed(() => {
  if (classes.value.length === 0) return 0
  const total = classes.value.reduce((sum, cls) => sum + cls.progress, 0)
  return total / classes.value.length
})

// 方法
const getSubjectClass = (subject: string) => {
  const subjectMap: { [key: string]: string } = {
    '数学': 'subject-math',
    '语文': 'subject-chinese',
    '英语': 'subject-english',
    '物理': 'subject-physics',
    '化学': 'subject-chemistry',
    '生物': 'subject-biology',
    '历史': 'subject-history',
    '地理': 'subject-geography'
  }
  return subjectMap[subject] || 'subject-default'
}

const goToClassDetail = (classId: string) => {
  router.push(`/teacher/classes/${classId}`)
}

const editClass = (classItem: any) => {
  ElMessage.info('编辑班级功能开发中...')
}

const viewStudents = (classId: string) => {
  router.push(`/teacher/classes/${classId}`)
}

const deleteClass = async (classId: string) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这个班级吗？删除后无法恢复。',
      '确认删除',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const index = classes.value.findIndex(c => c.id === classId)
    if (index > -1) {
      classes.value.splice(index, 1)
      ElMessage.success('班级已删除')
    }
  } catch {
    // 用户取消删除
  }
}

const createClass = async () => {
  if (!createFormRef.value) return
  
  try {
    await createFormRef.value.validate()
    
    // 创建新班级
    const newClass = {
      id: Date.now().toString(),
      name: createForm.value.name,
      subject: createForm.value.subject,
      description: createForm.value.description,
      schedule: createForm.value.schedule,
      studentCount: 0,
      progress: 0,
      createdAt: new Date().toISOString().split('T')[0]
    }
    
    classes.value.push(newClass)
    ElMessage.success('班级创建成功！')
    showCreateClassDialog.value = false
    resetCreateForm()
  } catch (error) {
    console.error('创建班级失败:', error)
  }
}

const resetCreateForm = () => {
  createForm.value = {
    name: '',
    subject: '',
    description: '',
    schedule: ''
  }
  createFormRef.value?.resetFields()
}

onMounted(() => {
  console.log('Classes view mounted')
})
</script>

<style scoped>
.classes-view {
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

.classes-card {
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
}

.search-input {
  width: 250px;
}

.classes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

.class-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
  cursor: pointer;
}

.class-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.class-cover {
  height: 120px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.class-subject-tag {
  padding: 4px 12px;
  border-radius: 20px;
  color: white;
  font-size: 14px;
  font-weight: 500;
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
}

.class-actions {
  position: absolute;
  top: 12px;
  right: 12px;
}

.action-btn {
  color: white;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border: none;
}

.class-info {
  padding: 20px;
}

.class-name {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 8px 0;
}

.class-description {
  color: #666;
  font-size: 14px;
  margin: 0 0 16px 0;
  line-height: 1.4;
}

.class-meta {
  display: flex;
  gap: 16px;
  margin-bottom: 16px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  color: #666;
  font-size: 13px;
}

.class-progress {
  margin-top: 16px;
}

.progress-label {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-size: 13px;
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

/* 学科标签颜色 */
.subject-math { background: linear-gradient(135deg, #ff6b6b, #ee5a24); }
.subject-chinese { background: linear-gradient(135deg, #a8e6cf, #7fcdcd); }
.subject-english { background: linear-gradient(135deg, #ffd93d, #ff9ff3); }
.subject-physics { background: linear-gradient(135deg, #6c5ce7, #a29bfe); }
.subject-chemistry { background: linear-gradient(135deg, #00b894, #55a3ff); }
.subject-biology { background: linear-gradient(135deg, #00cec9, #6c5ce7); }
.subject-history { background: linear-gradient(135deg, #fd79a8, #fdcb6e); }
.subject-geography { background: linear-gradient(135deg, #e84393, #0984e3); }

@media (max-width: 768px) {
  .classes-view {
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
  
  .card-header {
    flex-direction: column;
    gap: 12px;
    align-items: stretch;
  }
  
  .search-input {
    width: 100%;
  }
  
  .classes-grid {
    grid-template-columns: 1fr;
  }
}
</style>