<template>
  <div class="course-design-view">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">
          <el-icon><Document /></el-icon>
          课程设计
        </h1>
        <p class="page-description">AI助力课程设计，提升教学效果</p>
      </div>
      <div class="header-right">
        <el-button type="primary" :icon="Plus" @click="createCourse">
          新建课程
        </el-button>
      </div>
    </div>

    <!-- 快速统计 -->
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-value">{{ courseStats.total }}</div>
        <div class="stat-label">
          <el-icon><Document /></el-icon>
          总课程数
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ courseStats.published }}</div>
        <div class="stat-label">
          <el-icon><Check /></el-icon>
          已发布
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ courseStats.drafts }}</div>
        <div class="stat-label">
          <el-icon><Edit /></el-icon>
          草稿中
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ courseStats.avgRating }}</div>
        <div class="stat-label">
          <el-icon><Star /></el-icon>
          平均评分
        </div>
      </div>
    </div>

    <!-- 课程筛选和搜索 -->
    <div class="filter-section">
      <div class="filter-left">
        <el-input
          v-model="searchQuery"
          placeholder="搜索课程名称..."
          :prefix-icon="Search"
          class="search-input"
          clearable
        />
        <el-select v-model="filterSubject" placeholder="选择学科" clearable>
          <el-option label="全部学科" value="" />
          <el-option label="语文" value="chinese" />
          <el-option label="数学" value="math" />
          <el-option label="英语" value="english" />
          <el-option label="物理" value="physics" />
          <el-option label="化学" value="chemistry" />
        </el-select>
        <el-select v-model="filterStatus" placeholder="选择状态" clearable>
          <el-option label="全部状态" value="" />
          <el-option label="已发布" value="published" />
          <el-option label="草稿中" value="draft" />
          <el-option label="已归档" value="archived" />
        </el-select>
      </div>
      <div class="filter-right">
        <el-button-group>
          <el-button :type="viewMode === 'grid' ? 'primary' : ''" @click="viewMode = 'grid'">
            <el-icon><Grid /></el-icon>
          </el-button>
          <el-button :type="viewMode === 'list' ? 'primary' : ''" @click="viewMode = 'list'">
            <el-icon><List /></el-icon>
          </el-button>
        </el-button-group>
      </div>
    </div>

    <!-- 课程列表 - 网格视图 -->
    <div v-if="viewMode === 'grid'" class="courses-grid">
      <div
        v-for="course in filteredCourses"
        :key="course.id"
        class="course-card"
        @click="editCourse(course)"
      >
        <div class="course-cover">
          <img :src="course.cover" :alt="course.title" />
          <div class="course-status" :class="course.status">
            {{ course.statusText }}
          </div>
        </div>
        <div class="course-content">
          <div class="course-meta">
            <el-tag :type="getSubjectTagType(course.subject)" size="small">
              {{ course.subject }}
            </el-tag>
            <span class="course-grade">{{ course.grade }}</span>
          </div>
          <h3 class="course-title">{{ course.title }}</h3>
          <p class="course-description">{{ course.description }}</p>
          <div class="course-stats">
            <div class="stat-item">
              <el-icon><Clock /></el-icon>
              {{ course.duration }}分钟
            </div>
            <div class="stat-item">
              <el-icon><User /></el-icon>
              {{ course.studentCount }}人
            </div>
            <div class="stat-item">
              <el-icon><Star /></el-icon>
              {{ course.rating }}
            </div>
          </div>
        </div>
        <div class="course-actions">
          <el-button size="small" @click.stop="previewCourse(course)">
            <el-icon><View /></el-icon>
            预览
          </el-button>
          <el-dropdown @command="handleCourseAction">
            <el-button size="small" type="text">
              <el-icon><MoreFilled /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item :command="{ action: 'edit', course }">
                  <el-icon><Edit /></el-icon>编辑
                </el-dropdown-item>
                <el-dropdown-item :command="{ action: 'duplicate', course }">
                  <el-icon><CopyDocument /></el-icon>复制
                </el-dropdown-item>
                <el-dropdown-item :command="{ action: 'share', course }">
                  <el-icon><Share /></el-icon>分享
                </el-dropdown-item>
                <el-dropdown-item :command="{ action: 'delete', course }" divided>
                  <el-icon><Delete /></el-icon>删除
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>

      <!-- 新建课程卡片 -->
      <div class="course-card new-course-card" @click="createCourse">
        <div class="new-course-content">
          <el-icon class="new-course-icon"><Plus /></el-icon>
          <h3>创建新课程</h3>
          <p>使用AI助手快速设计课程内容</p>
        </div>
      </div>
    </div>

    <!-- 课程列表 - 列表视图 -->
    <div v-else class="courses-table">
      <el-table :data="filteredCourses" style="width: 100%">
        <el-table-column prop="title" label="课程名称" min-width="200">
          <template #default="{ row }">
            <div class="course-name-cell">
              <img :src="row.cover" :alt="row.title" class="course-thumbnail" />
              <div>
                <div class="course-title-text">{{ row.title }}</div>
                <div class="course-description-text">{{ row.description }}</div>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="subject" label="学科" width="100">
          <template #default="{ row }">
            <el-tag :type="getSubjectTagType(row.subject)" size="small">
              {{ row.subject }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="grade" label="年级" width="100" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusTagType(row.status)" size="small">
              {{ row.statusText }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="studentCount" label="学生数" width="100" />
        <el-table-column prop="rating" label="评分" width="100">
          <template #default="{ row }">
            <div class="rating-cell">
              <el-icon><Star /></el-icon>
              {{ row.rating }}
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="updatedAt" label="更新时间" width="120" />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="editCourse(row)">编辑</el-button>
            <el-dropdown @command="handleCourseAction">
              <el-button size="small" type="text">
                <el-icon><MoreFilled /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item :command="{ action: 'preview', course: row }">
                    预览
                  </el-dropdown-item>
                  <el-dropdown-item :command="{ action: 'duplicate', course: row }">
                    复制
                  </el-dropdown-item>
                  <el-dropdown-item :command="{ action: 'share', course: row }">
                    分享
                  </el-dropdown-item>
                  <el-dropdown-item :command="{ action: 'delete', course: row }" divided>
                    删除
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- AI课程设计助手 -->
    <div class="ai-assistant-panel">
      <div class="assistant-header">
        <h3>
          <el-icon><MagicStick /></el-icon>
          AI课程设计助手
        </h3>
        <el-button size="small" @click="toggleAssistant">
          {{ showAssistant ? '收起' : '展开' }}
        </el-button>
      </div>
      <div v-show="showAssistant" class="assistant-content">
        <el-tabs v-model="assistantTab">
          <el-tab-pane label="智能推荐" name="recommend">
            <div class="recommend-section">
              <h4>基于您的教学风格，推荐以下课程设计：</h4>
              <div class="recommend-cards">
                <div v-for="rec in recommendations" :key="rec.id" class="recommend-card">
                  <div class="recommend-icon">
                    <el-icon><Sunny /></el-icon>
                  </div>
                  <div class="recommend-content">
                    <h5>{{ rec.title }}</h5>
                    <p>{{ rec.description }}</p>
                    <el-button size="small" type="primary" @click="useRecommendation(rec)">
                      使用模板
                    </el-button>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>
          <el-tab-pane label="内容生成" name="generate">
            <div class="generate-section">
              <el-form :model="generateForm" label-width="100px">
                <el-form-item label="课程主题">
                  <el-input v-model="generateForm.topic" placeholder="输入课程主题，如：三角函数的应用" />
                </el-form-item>
                <el-form-item label="目标年级">
                  <el-select v-model="generateForm.grade" placeholder="选择年级">
                    <el-option label="七年级" value="7" />
                    <el-option label="八年级" value="8" />
                    <el-option label="九年级" value="9" />
                  </el-select>
                </el-form-item>
                <el-form-item label="课程时长">
                  <el-input-number v-model="generateForm.duration" :min="15" :max="90" :step="15" />
                  <span style="margin-left: 8px;">分钟</span>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="generateCourseContent" :loading="generating">
                    <el-icon><MagicStick /></el-icon>
                    智能生成课程大纲
                  </el-button>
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
  Document,
  Plus,
  Check,
  Edit,
  Star,
  Search,
  Grid,
  List,
  Clock,
  User,
  View,
  MoreFilled,
  CopyDocument,
  Share,
  Delete,
  MagicStick,
  Sunny
} from '@element-plus/icons-vue'

// 数据定义
const viewMode = ref<'grid' | 'list'>('grid')
const searchQuery = ref('')
const filterSubject = ref('')
const filterStatus = ref('')
const showAssistant = ref(false)
const assistantTab = ref('recommend')
const generating = ref(false)

// 统计数据
const courseStats = ref({
  total: 24,
  published: 18,
  drafts: 6,
  avgRating: 4.8
})

// 生成表单
const generateForm = ref({
  topic: '',
  grade: '',
  duration: 45
})

// 课程数据
const courses = ref([
  {
    id: 1,
    title: '初中数学函数基础',
    description: '通过生动的例子和互动练习，帮助学生掌握函数概念',
    subject: '数学',
    grade: '八年级',
    status: 'published',
    statusText: '已发布',
    duration: 45,
    studentCount: 156,
    rating: 4.8,
    cover: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjNjY3ZWVhIi8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGZvbnQtZmFtaWx5PSJBcmlhbCIgZm9udC1zaXplPSIyMCIgZmlsbD0iI2ZmZiIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPuaVsOWtpuivvueoi+OAjDwvdGV4dD48L3N2Zz4=',
    updatedAt: '2024-01-15'
  },
  {
    id: 2,
    title: '英语语法专题训练',
    description: '系统性学习英语语法规则，提升语言运用能力',
    subject: '英语',
    grade: '九年级',
    status: 'draft',
    statusText: '草稿中',
    duration: 60,
    studentCount: 89,
    rating: 4.6,
    cover: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjNjY3ZWVhIi8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGZvbnQtZmFtaWx5PSJBcmlhbCIgZm9udC1zaXplPSIyMCIgZmlsbD0iI2ZmZiIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPuiLseivreivvueoi+OAjDwvdGV4dD48L3N2Zz4=',
    updatedAt: '2024-01-14'
  },
  {
    id: 3,
    title: '古诗词鉴赏与写作',
    description: '品味古典文学之美，提升文学素养和写作能力',
    subject: '语文',
    grade: '七年级',
    status: 'published',
    statusText: '已发布',
    duration: 50,
    studentCount: 234,
    rating: 4.9,
    cover: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjNjY3ZWVhIi8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGZvbnQtZmFtaWx5PSJBcmlhbCIgZm9udC1zaXplPSIyMCIgZmlsbD0iI2ZmZiIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPuivrueehOivvueoi+OAjDwvdGV4dD48L3N2Zz4=',
    updatedAt: '2024-01-13'
  },
  {
    id: 4,
    title: '物理力学入门',
    description: '从日常现象出发，理解力学基本概念和定律',
    subject: '物理',
    grade: '八年级',
    status: 'published',
    statusText: '已发布',
    duration: 55,
    studentCount: 178,
    rating: 4.7,
    cover: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjNjY3ZWVhIi8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGZvbnQtZmFtaWx5PSJBcmlhbCIgZm9udC1zaXplPSIyMCIgZmlsbD0iI2ZmZiIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPueJqeeQhuivvueoi+OAjDwvdGV4dD48L3N2Zz4=',
    updatedAt: '2024-01-12'
  }
])

// AI推荐数据
const recommendations = ref([
  {
    id: 1,
    title: '互动式数学课程',
    description: '结合游戏化元素，让数学学习更有趣味性'
  },
  {
    id: 2,
    title: '项目式学习模板',
    description: '通过实际项目培养学生的综合应用能力'
  },
  {
    id: 3,
    title: '分层教学设计',
    description: '根据学生水平差异，提供个性化学习路径'
  }
])

// 计算属性
const filteredCourses = computed(() => {
  let filtered = courses.value

  if (searchQuery.value) {
    filtered = filtered.filter(course => 
      course.title.includes(searchQuery.value) ||
      course.description.includes(searchQuery.value)
    )
  }

  if (filterSubject.value) {
    filtered = filtered.filter(course => course.subject === filterSubject.value)
  }

  if (filterStatus.value) {
    filtered = filtered.filter(course => course.status === filterStatus.value)
  }

  return filtered
})

// 方法定义
const getSubjectTagType = (subject: string) => {
  const types: Record<string, string> = {
    '数学': 'primary',
    '语文': 'success',
    '英语': 'warning',
    '物理': 'info',
    '化学': 'danger'
  }
  return types[subject] || ''
}

const getStatusTagType = (status: string) => {
  const types: Record<string, string> = {
    'published': 'success',
    'draft': 'warning',
    'archived': 'info'
  }
  return types[status] || ''
}

const createCourse = () => {
  ElMessage.success('跳转到课程创建页面')
}

const editCourse = (course: any) => {
  ElMessage.info(`编辑课程: ${course.title}`)
}

const previewCourse = (course: any) => {
  ElMessage.info(`预览课程: ${course.title}`)
}

const handleCourseAction = ({ action, course }: any) => {
  switch (action) {
    case 'edit':
      editCourse(course)
      break
    case 'preview':
      previewCourse(course)
      break
    case 'duplicate':
      ElMessage.success(`课程 "${course.title}" 已复制`)
      break
    case 'share':
      ElMessage.success(`课程 "${course.title}" 分享链接已生成`)
      break
    case 'delete':
      ElMessageBox.confirm(`确定要删除课程 "${course.title}" 吗？`, '确认删除', {
        type: 'warning'
      }).then(() => {
        ElMessage.success('课程已删除')
      }).catch(() => {
        ElMessage.info('已取消删除')
      })
      break
  }
}

const toggleAssistant = () => {
  showAssistant.value = !showAssistant.value
}

const useRecommendation = (rec: any) => {
  ElMessage.success(`已选择模板: ${rec.title}`)
}

const generateCourseContent = () => {
  if (!generateForm.value.topic) {
    ElMessage.warning('请输入课程主题')
    return
  }
  
  generating.value = true
  
  // 模拟AI生成过程
  setTimeout(() => {
    generating.value = false
    ElMessage.success('课程大纲生成完成！')
  }, 2000)
}

onMounted(() => {
  console.log('Course design view mounted')
})
</script>

<style scoped>
.course-design-view {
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

.courses-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.course-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  transition: all 0.2s;
  cursor: pointer;
}

.course-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.course-cover {
  position: relative;
  height: 180px;
  overflow: hidden;
}

.course-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.course-status {
  position: absolute;
  top: 0.75rem;
  right: 0.75rem;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 500;
}

.course-status.published {
  background: #10b981;
  color: white;
}

.course-status.draft {
  background: #f59e0b;
  color: white;
}

.course-content {
  padding: 1.25rem;
}

.course-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
}

.course-grade {
  font-size: 0.875rem;
  color: #64748b;
}

.course-title {
  font-size: 1.125rem;
  font-weight: 600;
  color: #1a202c;
  margin: 0 0 0.5rem 0;
  line-height: 1.4;
}

.course-description {
  color: #64748b;
  font-size: 0.875rem;
  line-height: 1.5;
  margin: 0 0 1rem 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.course-stats {
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.875rem;
  color: #64748b;
}

.course-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 1.25rem 1.25rem 1.25rem;
}

.new-course-card {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 320px;
  border: 2px dashed #d1d5db;
  background: #f9fafb;
}

.new-course-card:hover {
  border-color: #4f46e5;
  background: #f0f4ff;
}

.new-course-content {
  text-align: center;
  color: #6b7280;
}

.new-course-icon {
  font-size: 3rem;
  color: #4f46e5;
  margin-bottom: 1rem;
}

.new-course-content h3 {
  margin: 0 0 0.5rem 0;
  font-size: 1.125rem;
  color: #374151;
}

.new-course-content p {
  margin: 0;
  font-size: 0.875rem;
}

.courses-table {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.course-name-cell {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.course-thumbnail {
  width: 40px;
  height: 40px;
  object-fit: cover;
  border-radius: 4px;
}

.course-title-text {
  font-weight: 500;
  color: #1a202c;
}

.course-description-text {
  font-size: 0.875rem;
  color: #64748b;
  margin-top: 0.25rem;
}

.rating-cell {
  display: flex;
  align-items: center;
  gap: 0.25rem;
}

.ai-assistant-panel {
  background: white;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.assistant-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.assistant-header h3 {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0;
  font-size: 1.125rem;
}

.assistant-content {
  padding: 1.5rem;
}

.recommend-section h4 {
  margin: 0 0 1rem 0;
  color: #374151;
}

.recommend-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1rem;
}

.recommend-card {
  display: flex;
  gap: 1rem;
  padding: 1rem;
  background: #f8f9fc;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.recommend-icon {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  background: #4f46e5;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.recommend-content {
  flex: 1;
}

.recommend-content h5 {
  margin: 0 0 0.5rem 0;
  font-size: 1rem;
  color: #374151;
}

.recommend-content p {
  margin: 0 0 1rem 0;
  font-size: 0.875rem;
  color: #6b7280;
  line-height: 1.4;
}

.generate-section {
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

  .courses-grid {
    grid-template-columns: 1fr;
  }

  .stats-cards {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>