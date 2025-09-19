<template>
  <div class="content-management">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h1>内容管理中心</h1>
          <p>管理课程内容、教学资源和学习材料</p>
        </div>
        <div class="header-right">
          <el-button type="primary" icon="Plus" @click="showCreateContentDialog">
            新建内容
          </el-button>
          <el-button icon="Upload" @click="showImportDialog">
            批量导入
          </el-button>
          <el-button icon="Download" @click="exportContent">
            导出内容
          </el-button>
        </div>
      </div>
    </div>

    <!-- 内容概览统计 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <el-icon class="stat-icon total"><Document /></el-icon>
            <div class="stat-info">
              <div class="stat-number">{{ contentStats.total }}</div>
              <div class="stat-label">总内容数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <el-icon class="stat-icon published"><CircleCheck /></el-icon>
            <div class="stat-info">
              <div class="stat-number">{{ contentStats.published }}</div>
              <div class="stat-label">已发布</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <el-icon class="stat-icon draft"><Edit /></el-icon>
            <div class="stat-info">
              <div class="stat-number">{{ contentStats.draft }}</div>
              <div class="stat-label">草稿</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <el-icon class="stat-icon views"><View /></el-icon>
            <div class="stat-info">
              <div class="stat-number">{{ contentStats.totalViews }}</div>
              <div class="stat-label">总浏览量</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 内容筛选和搜索 -->
    <el-card class="filter-card">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-select v-model="filters.type" placeholder="内容类型" clearable>
            <el-option label="全部类型" value="" />
            <el-option label="课程" value="course" />
            <el-option label="课件" value="courseware" />
            <el-option label="视频" value="video" />
            <el-option label="音频" value="audio" />
            <el-option label="文档" value="document" />
            <el-option label="图片" value="image" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-select v-model="filters.status" placeholder="发布状态" clearable>
            <el-option label="全部状态" value="" />
            <el-option label="已发布" value="published" />
            <el-option label="草稿" value="draft" />
            <el-option label="待审核" value="pending" />
            <el-option label="已下架" value="archived" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-select v-model="filters.category" placeholder="分类" clearable>
            <el-option label="全部分类" value="" />
            <el-option label="数学" value="math" />
            <el-option label="语文" value="chinese" />
            <el-option label="英语" value="english" />
            <el-option label="科学" value="science" />
            <el-option label="历史" value="history" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-input
            v-model="filters.keyword"
            placeholder="搜索标题、内容"
            prefix-icon="Search"
            clearable
          />
        </el-col>
        <el-col :span="4">
          <el-button type="primary" icon="Search" @click="searchContent">搜索</el-button>
          <el-button icon="Refresh" @click="resetFilters">重置</el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 内容列表 -->
    <el-card class="content-list-card">
      <template #header>
        <div class="content-header">
          <span>内容列表</span>
          <div class="header-actions">
            <el-radio-group v-model="viewMode" size="small">
              <el-radio-button label="grid">网格视图</el-radio-button>
              <el-radio-button label="list">列表视图</el-radio-button>
            </el-radio-group>
          </div>
        </div>
      </template>

      <!-- 网格视图 -->
      <div v-if="viewMode === 'grid'" class="grid-view">
        <el-row :gutter="20">
          <el-col 
            v-for="content in contentList" 
            :key="content.id" 
            :span="6" 
            class="content-col"
          >
            <div class="content-card" @click="viewContentDetail(content)">
              <div class="content-cover">
                <img v-if="content.cover" :src="content.cover" :alt="content.title" />
                <div v-else class="no-cover">
                  <el-icon><Document /></el-icon>
                </div>
                <div class="content-overlay">
                  <el-tag :type="getStatusTagType(content.status)" size="small">
                    {{ getStatusLabel(content.status) }}
                  </el-tag>
                </div>
              </div>
              <div class="content-info">
                <h4 class="content-title" :title="content.title">{{ content.title }}</h4>
                <p class="content-desc">{{ content.description }}</p>
                <div class="content-meta">
                  <span class="meta-item">
                    <el-icon><View /></el-icon>
                    {{ content.views }}
                  </span>
                  <span class="meta-item">
                    <el-icon><Star /></el-icon>
                    {{ content.rating }}
                  </span>
                  <span class="meta-item">{{ content.updatedAt }}</span>
                </div>
                <div class="content-actions">
                  <el-button type="primary" text size="small" @click.stop="editContent(content)">
                    编辑
                  </el-button>
                  <el-button type="warning" text size="small" @click.stop="toggleContentStatus(content)">
                    {{ content.status === 'published' ? '下架' : '发布' }}
                  </el-button>
                  <el-button type="danger" text size="small" @click.stop="deleteContent(content)">
                    删除
                  </el-button>
                </div>
              </div>
            </div>
          </el-col>
        </el-row>
      </div>

      <!-- 列表视图 -->
      <div v-else class="list-view">
        <el-table :data="contentList" v-loading="loading" row-key="id">
          <el-table-column prop="cover" label="封面" width="80">
            <template #default="scope">
              <div class="table-cover">
                <img v-if="scope.row.cover" :src="scope.row.cover" :alt="scope.row.title" />
                <el-icon v-else><Document /></el-icon>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="title" label="标题" min-width="200">
            <template #default="scope">
              <div class="title-cell">
                <div class="title">{{ scope.row.title }}</div>
                <div class="category">{{ getCategoryLabel(scope.row.category) }}</div>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="type" label="类型" width="100">
            <template #default="scope">
              <el-tag size="small">{{ getTypeLabel(scope.row.type) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="getStatusTagType(scope.row.status)" size="small">
                {{ getStatusLabel(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="views" label="浏览量" width="100" sortable />
          <el-table-column prop="rating" label="评分" width="100" sortable />
          <el-table-column prop="author" label="作者" width="120" />
          <el-table-column prop="updatedAt" label="更新时间" width="180" sortable />
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="scope">
              <el-button type="primary" text size="small" @click="viewContentDetail(scope.row)">
                查看
              </el-button>
              <el-button type="primary" text size="small" @click="editContent(scope.row)">
                编辑
              </el-button>
              <el-button 
                type="warning" 
                text 
                size="small" 
                @click="toggleContentStatus(scope.row)"
              >
                {{ scope.row.status === 'published' ? '下架' : '发布' }}
              </el-button>
              <el-button type="danger" text size="small" @click="deleteContent(scope.row)">
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.currentPage"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[12, 24, 48, 96]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 内容详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      :title="selectedContent?.title"
      width="1000px"
    >
      <div v-if="selectedContent" class="content-detail">
        <el-row :gutter="20">
          <el-col :span="8">
            <div class="detail-cover">
              <img v-if="selectedContent.cover" :src="selectedContent.cover" :alt="selectedContent.title" />
              <div v-else class="no-cover-large">
                <el-icon><Document /></el-icon>
              </div>
            </div>
          </el-col>
          <el-col :span="16">
            <el-descriptions :column="2" border>
              <el-descriptions-item label="标题">{{ selectedContent.title }}</el-descriptions-item>
              <el-descriptions-item label="类型">{{ getTypeLabel(selectedContent.type) }}</el-descriptions-item>
              <el-descriptions-item label="分类">{{ getCategoryLabel(selectedContent.category) }}</el-descriptions-item>
              <el-descriptions-item label="状态">
                <el-tag :type="getStatusTagType(selectedContent.status)">
                  {{ getStatusLabel(selectedContent.status) }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="作者">{{ selectedContent.author }}</el-descriptions-item>
              <el-descriptions-item label="浏览量">{{ selectedContent.views }}</el-descriptions-item>
              <el-descriptions-item label="评分">{{ selectedContent.rating }}/5.0</el-descriptions-item>
              <el-descriptions-item label="文件大小">{{ selectedContent.fileSize || '-' }}</el-descriptions-item>
              <el-descriptions-item label="创建时间">{{ selectedContent.createdAt }}</el-descriptions-item>
              <el-descriptions-item label="更新时间">{{ selectedContent.updatedAt }}</el-descriptions-item>
            </el-descriptions>
            
            <h4 style="margin-top: 20px;">内容描述</h4>
            <p>{{ selectedContent.description }}</p>
            
            <h4 v-if="selectedContent.tags" style="margin-top: 20px;">标签</h4>
            <div v-if="selectedContent.tags" class="content-tags">
              <el-tag v-for="tag in selectedContent.tags" :key="tag" size="small" class="tag-item">
                {{ tag }}
              </el-tag>
            </div>
          </el-col>
        </el-row>
      </div>
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
        <el-button type="primary" @click="editContent(selectedContent)">编辑内容</el-button>
      </template>
    </el-dialog>

    <!-- 创建/编辑内容对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      :title="isEditMode ? '编辑内容' : '创建内容'"
      width="800px"
      @close="resetContentForm"
    >
      <el-form
        ref="contentFormRef"
        :model="contentForm"
        :rules="contentFormRules"
        label-width="100px"
      >
        <el-form-item label="标题" prop="title">
          <el-input v-model="contentForm.title" />
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="contentForm.type" style="width: 100%">
            <el-option label="课程" value="course" />
            <el-option label="课件" value="courseware" />
            <el-option label="视频" value="video" />
            <el-option label="音频" value="audio" />
            <el-option label="文档" value="document" />
            <el-option label="图片" value="image" />
          </el-select>
        </el-form-item>
        <el-form-item label="分类" prop="category">
          <el-select v-model="contentForm.category" style="width: 100%">
            <el-option label="数学" value="math" />
            <el-option label="语文" value="chinese" />
            <el-option label="英语" value="english" />
            <el-option label="科学" value="science" />
            <el-option label="历史" value="history" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input 
            v-model="contentForm.description" 
            type="textarea" 
            :rows="4"
          />
        </el-form-item>
        <el-form-item label="标签">
          <el-tag
            v-for="tag in contentForm.tags"
            :key="tag"
            class="tag-item"
            closable
            @close="removeTag(tag)"
          >
            {{ tag }}
          </el-tag>
          <el-input
            v-if="inputVisible"
            ref="saveTagInput"
            v-model="inputValue"
            class="tag-input"
            size="small"
            @keyup.enter="handleInputConfirm"
            @blur="handleInputConfirm"
          />
          <el-button v-else class="tag-add-button" size="small" @click="showInput">
            + 添加标签
          </el-button>
        </el-form-item>
        <el-form-item label="封面">
          <el-upload
            class="cover-uploader"
            action="#"
            :show-file-list="false"
            :on-success="handleCoverSuccess"
            :before-upload="beforeCoverUpload"
          >
            <img v-if="contentForm.cover" :src="contentForm.cover" class="cover" />
            <el-icon v-else class="cover-uploader-icon"><Plus /></el-icon>
          </el-upload>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="contentForm.status">
            <el-radio label="draft">草稿</el-radio>
            <el-radio label="published">发布</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveContent">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Document, CircleCheck, Edit, View, Star, Plus, Search, Refresh
} from '@element-plus/icons-vue'

// 响应式数据
const loading = ref(false)
const viewMode = ref('grid')
const detailDialogVisible = ref(false)
const editDialogVisible = ref(false)
const isEditMode = ref(false)
const selectedContent = ref(null)
const inputVisible = ref(false)
const inputValue = ref('')

// 内容统计
const contentStats = reactive({
  total: 2847,
  published: 2156,
  draft: 591,
  totalViews: 189432
})

// 筛选条件
const filters = reactive({
  type: '',
  status: '',
  category: '',
  keyword: ''
})

// 分页
const pagination = reactive({
  currentPage: 1,
  pageSize: 12,
  total: 2847
})

// 内容表单
const contentForm = reactive({
  title: '',
  type: '',
  category: '',
  description: '',
  tags: [],
  cover: '',
  status: 'draft'
})

// 表单验证规则
const contentFormRules = {
  title: [
    { required: true, message: '请输入标题', trigger: 'blur' },
    { min: 2, max: 100, message: '标题长度在 2 到 100 个字符', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择内容类型', trigger: 'change' }
  ],
  category: [
    { required: true, message: '请选择分类', trigger: 'change' }
  ],
  description: [
    { required: true, message: '请输入描述', trigger: 'blur' },
    { min: 10, max: 500, message: '描述长度在 10 到 500 个字符', trigger: 'blur' }
  ]
}

// 模拟内容数据
const contentList = ref([
  {
    id: 1,
    title: '小学数学-分数的基本概念',
    description: '详细介绍分数的含义、表示方法和基本运算',
    type: 'courseware',
    category: 'math',
    status: 'published',
    cover: 'https://via.placeholder.com/300x200',
    views: 1234,
    rating: 4.8,
    author: '张老师',
    createdAt: '2024-01-10 09:00:00',
    updatedAt: '2024-01-15 14:30:00',
    fileSize: '2.5MB',
    tags: ['分数', '基础数学', '小学']
  },
  {
    id: 2,
    title: '英语语法-现在完成时',
    description: '全面讲解现在完成时的用法和练习',
    type: 'video',
    category: 'english',
    status: 'published',
    cover: 'https://via.placeholder.com/300x200',
    views: 892,
    rating: 4.6,
    author: '李老师',
    createdAt: '2024-01-08 15:20:00',
    updatedAt: '2024-01-14 10:15:00',
    fileSize: '156MB',
    tags: ['语法', '时态', '英语']
  },
  {
    id: 3,
    title: '科学实验-光的折射',
    description: '通过实验观察和理解光的折射现象',
    type: 'document',
    category: 'science',
    status: 'draft',
    cover: '',
    views: 0,
    rating: 0,
    author: '王老师',
    createdAt: '2024-01-15 11:30:00',
    updatedAt: '2024-01-15 11:30:00',
    fileSize: '1.2MB',
    tags: ['光学', '实验', '物理']
  }
])

// 方法
const getTypeLabel = (type: string) => {
  const labels = {
    course: '课程',
    courseware: '课件',
    video: '视频',
    audio: '音频',
    document: '文档',
    image: '图片'
  }
  return labels[type] || type
}

const getCategoryLabel = (category: string) => {
  const labels = {
    math: '数学',
    chinese: '语文',
    english: '英语',
    science: '科学',
    history: '历史'
  }
  return labels[category] || category
}

const getStatusTagType = (status: string) => {
  const types = {
    published: 'success',
    draft: 'warning',
    pending: 'info',
    archived: 'danger'
  }
  return types[status] || 'info'
}

const getStatusLabel = (status: string) => {
  const labels = {
    published: '已发布',
    draft: '草稿',
    pending: '待审核',
    archived: '已下架'
  }
  return labels[status] || status
}

const searchContent = () => {
  loading.value = true
  setTimeout(() => {
    loading.value = false
    ElMessage.success('搜索完成')
  }, 800)
}

const resetFilters = () => {
  Object.assign(filters, {
    type: '',
    status: '',
    category: '',
    keyword: ''
  })
  searchContent()
}

const viewContentDetail = (content: any) => {
  selectedContent.value = content
  detailDialogVisible.value = true
}

const showCreateContentDialog = () => {
  isEditMode.value = false
  editDialogVisible.value = true
}

const editContent = (content: any) => {
  isEditMode.value = true
  Object.assign(contentForm, content)
  editDialogVisible.value = true
}

const resetContentForm = () => {
  Object.assign(contentForm, {
    title: '',
    type: '',
    category: '',
    description: '',
    tags: [],
    cover: '',
    status: 'draft'
  })
}

const saveContent = () => {
  ElMessage.success(isEditMode.value ? '内容更新成功' : '内容创建成功')
  editDialogVisible.value = false
  searchContent()
}

const toggleContentStatus = (content: any) => {
  const action = content.status === 'published' ? '下架' : '发布'
  ElMessageBox.confirm(`确定要${action}此内容吗？`, `${action}内容`, {
    type: 'warning'
  }).then(() => {
    content.status = content.status === 'published' ? 'archived' : 'published'
    ElMessage.success(`内容${action}成功`)
  })
}

const deleteContent = (content: any) => {
  ElMessageBox.confirm('确定要删除此内容吗？此操作不可恢复！', '删除内容', {
    type: 'error'
  }).then(() => {
    ElMessage.success('内容删除成功')
    searchContent()
  })
}

const showImportDialog = () => {
  ElMessage.info('批量导入功能开发中')
}

const exportContent = () => {
  ElMessage.success('内容导出成功')
}

const handleSizeChange = (size: number) => {
  pagination.pageSize = size
  searchContent()
}

const handleCurrentChange = (page: number) => {
  pagination.currentPage = page
  searchContent()
}

// 标签管理
const removeTag = (tag: string) => {
  contentForm.tags.splice(contentForm.tags.indexOf(tag), 1)
}

const showInput = () => {
  inputVisible.value = true
  nextTick(() => {
    // saveTagInput.value.$refs.input.focus()
  })
}

const handleInputConfirm = () => {
  if (inputValue.value && !contentForm.tags.includes(inputValue.value)) {
    contentForm.tags.push(inputValue.value)
  }
  inputVisible.value = false
  inputValue.value = ''
}

// 封面上传
const handleCoverSuccess = (response: any, file: any) => {
  contentForm.cover = URL.createObjectURL(file.raw)
}

const beforeCoverUpload = (file: any) => {
  const isJPG = file.type === 'image/jpeg' || file.type === 'image/png'
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isJPG) {
    ElMessage.error('封面图片只能是 JPG/PNG 格式!')
  }
  if (!isLt2M) {
    ElMessage.error('封面图片大小不能超过 2MB!')
  }
  return isJPG && isLt2M
}

// 初始化
onMounted(() => {
  searchContent()
})
</script>

<style scoped>
.content-management {
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}

.page-header {
  margin-bottom: 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-left h1 {
  margin: 0 0 5px 0;
  color: #2c3e50;
  font-size: 24px;
}

.header-left p {
  margin: 0;
  color: #7f8c8d;
  font-size: 14px;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  font-size: 32px;
}

.stat-icon.total {
  color: #409EFF;
}

.stat-icon.published {
  color: #67C23A;
}

.stat-icon.draft {
  color: #E6A23C;
}

.stat-icon.views {
  color: #F56C6C;
}

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 24px;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #7f8c8d;
}

.filter-card,
.content-list-card {
  margin-bottom: 20px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.content-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* 网格视图样式 */
.grid-view {
  margin-bottom: 20px;
}

.content-col {
  margin-bottom: 20px;
}

.content-card {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s ease;
  background: white;
}

.content-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px 0 rgba(0, 0, 0, 0.15);
}

.content-cover {
  position: relative;
  height: 160px;
  overflow: hidden;
}

.content-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-cover {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  background: #f5f7fa;
  color: #909399;
  font-size: 32px;
}

.content-overlay {
  position: absolute;
  top: 10px;
  right: 10px;
}

.content-info {
  padding: 15px;
}

.content-title {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #2c3e50;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.content-desc {
  margin: 0 0 12px 0;
  font-size: 13px;
  color: #7f8c8d;
  line-height: 1.4;
  height: 35px;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.content-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
  font-size: 12px;
  color: #909399;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.content-actions {
  display: flex;
  justify-content: space-between;
}

/* 列表视图样式 */
.table-cover {
  width: 50px;
  height: 35px;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border-radius: 4px;
  background: #f5f7fa;
}

.table-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.title-cell .title {
  font-weight: 500;
  color: #2c3e50;
  margin-bottom: 2px;
}

.title-cell .category {
  font-size: 12px;
  color: #7f8c8d;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

/* 内容详情样式 */
.content-detail {
  padding: 10px 0;
}

.detail-cover {
  width: 100%;
  height: 200px;
  border-radius: 8px;
  overflow: hidden;
  background: #f5f7fa;
}

.detail-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-cover-large {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #909399;
  font-size: 48px;
}

.content-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tag-item {
  margin: 0;
}

/* 标签输入样式 */
.tag-input {
  width: 90px;
  margin-left: 10px;
  vertical-align: bottom;
}

.tag-add-button {
  margin-left: 10px;
  height: 32px;
  line-height: 30px;
  padding-top: 0;
  padding-bottom: 0;
}

/* 封面上传样式 */
.cover-uploader .cover {
  width: 178px;
  height: 178px;
  display: block;
}

:deep(.cover-uploader .el-upload) {
  border: 1px dashed var(--el-border-color);
  border-radius: 6px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: var(--el-transition-duration-fast);
}

:deep(.cover-uploader .el-upload:hover) {
  border-color: var(--el-color-primary);
}

.cover-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  width: 178px;
  height: 178px;
  text-align: center;
  line-height: 178px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .content-management {
    padding: 12px;
  }
  
  .header-content {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }
  
  .stats-row .el-col,
  .content-col {
    margin-bottom: 12px;
  }
  
  .grid-view .el-col {
    span: 12;
  }
}
</style>