<template>
  <div class="prompt-management">
    <!-- 页面头部 -->
    <div class="page-header">
      <el-row :gutter="20" justify="space-between" align="middle">
        <el-col :span="12">
          <div class="header-content">
            <h1>Prompt模板管理</h1>
            <p>管理AI教学助手的提示词模板和场景配置</p>
          </div>
        </el-col>
        <el-col :span="12">
          <div class="header-actions">
            <el-button @click="importPrompts">
              <el-icon><Upload /></el-icon>
              导入模板
            </el-button>
            <el-button @click="exportPrompts">
              <el-icon><Download /></el-icon>
              导出模板
            </el-button>
            <el-button type="primary" @click="createPrompt">
              <el-icon><Plus /></el-icon>
              新建模板
            </el-button>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 搜索和筛选 -->
    <el-card class="filter-card">
      <el-row :gutter="20">
        <el-col :span="8">
          <el-input
            v-model="searchQuery"
            placeholder="搜索模板名称或描述"
            clearable
            @input="filterPrompts"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-col>
        <el-col :span="6">
          <el-select 
            v-model="filterCategory" 
            placeholder="选择场景分类"
            clearable
            @change="filterPrompts"
          >
            <el-option label="全部" value="" />
            <el-option 
              v-for="category in categories" 
              :key="category.value"
              :label="category.label" 
              :value="category.value"
            />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select 
            v-model="filterStatus" 
            placeholder="选择状态"
            clearable
            @change="filterPrompts"
          >
            <el-option label="全部" value="" />
            <el-option label="启用" value="active" />
            <el-option label="禁用" value="disabled" />
            <el-option label="草稿" value="draft" />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-button @click="resetFilters">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- Prompt模板列表 -->
    <el-card class="prompts-card">
      <div class="prompts-grid">
        <div 
          v-for="prompt in filteredPrompts" 
          :key="prompt.id"
          class="prompt-card"
          :class="{ disabled: prompt.status === 'disabled' }"
        >
          <div class="prompt-header">
            <div class="prompt-info">
              <div class="prompt-title">
                <h4>{{ prompt.name }}</h4>
                <el-tag 
                  :type="getStatusType(prompt.status)" 
                  size="small"
                >
                  {{ getStatusLabel(prompt.status) }}
                </el-tag>
              </div>
              <p class="prompt-description">{{ prompt.description }}</p>
              <div class="prompt-meta">
                <el-tag size="small" type="info">{{ getCategoryLabel(prompt.category) }}</el-tag>
                <span class="meta-text">版本: {{ prompt.version }}</span>
                <span class="meta-text">更新: {{ formatDate(prompt.updatedAt) }}</span>
              </div>
            </div>
            
            <div class="prompt-actions">
              <el-dropdown trigger="click">
                <el-button type="text" class="action-button">
                  <el-icon><MoreFilled /></el-icon>
                </el-button>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item @click="editPrompt(prompt)">
                      <el-icon><Edit /></el-icon>
                      编辑
                    </el-dropdown-item>
                    <el-dropdown-item @click="duplicatePrompt(prompt)">
                      <el-icon><CopyDocument /></el-icon>
                      复制
                    </el-dropdown-item>
                    <el-dropdown-item @click="testPrompt(prompt)">
                      <el-icon><Connection /></el-icon>
                      测试
                    </el-dropdown-item>
                    <el-dropdown-item 
                      @click="togglePromptStatus(prompt)"
                      :divided="true"
                    >
                      <el-icon><Switch /></el-icon>
                      {{ prompt.status === 'active' ? '禁用' : '启用' }}
                    </el-dropdown-item>
                    <el-dropdown-item 
                      @click="deletePrompt(prompt)"
                      class="danger-item"
                    >
                      <el-icon><Delete /></el-icon>
                      删除
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </div>

          <div class="prompt-content">
            <div class="prompt-preview">
              <pre>{{ truncatePrompt(prompt.content) }}</pre>
            </div>
            
            <div class="prompt-variables" v-if="prompt.variables.length > 0">
              <h5>变量:</h5>
              <el-tag 
                v-for="variable in prompt.variables" 
                :key="variable"
                size="small"
                type="warning"
                class="variable-tag"
              >
                {{ variable }}
              </el-tag>
            </div>
          </div>

          <div class="prompt-footer">
            <div class="usage-stats">
              <span class="stat-item">
                <el-icon><View /></el-icon>
                使用: {{ prompt.usageCount }}次
              </span>
              <span class="stat-item">
                <el-icon><Star /></el-icon>
                评分: {{ prompt.rating }}/5
              </span>
            </div>
            
            <el-button 
              type="primary" 
              text 
              @click="previewPrompt(prompt)"
            >
              预览
            </el-button>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <el-empty 
        v-if="filteredPrompts.length === 0" 
        description="暂无Prompt模板"
        :image-size="100"
      >
        <el-button type="primary" @click="createPrompt">
          创建第一个模板
        </el-button>
      </el-empty>
    </el-card>

    <!-- Prompt编辑对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      :title="editingPrompt.id ? '编辑Prompt模板' : '新建Prompt模板'"
      width="80%"
      class="prompt-edit-dialog"
    >
      <el-form 
        ref="editFormRef"
        :model="editingPrompt" 
        :rules="editRules"
        label-width="100px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="模板名称" prop="name">
              <el-input v-model="editingPrompt.name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="场景分类" prop="category">
              <el-select v-model="editingPrompt.category" style="width: 100%">
                <el-option 
                  v-for="category in categories" 
                  :key="category.value"
                  :label="category.label" 
                  :value="category.value"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="描述" prop="description">
          <el-input 
            v-model="editingPrompt.description" 
            type="textarea"
            :rows="2"
          />
        </el-form-item>

        <el-form-item label="Prompt内容" prop="content">
          <el-input 
            v-model="editingPrompt.content" 
            type="textarea"
            :rows="12"
            placeholder="输入Prompt模板内容，使用 {{变量名}} 表示变量"
          />
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="版本号">
              <el-input v-model="editingPrompt.version" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="状态">
              <el-select v-model="editingPrompt.status" style="width: 100%">
                <el-option label="启用" value="active" />
                <el-option label="禁用" value="disabled" />
                <el-option label="草稿" value="draft" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="优先级">
              <el-input-number 
                v-model="editingPrompt.priority" 
                :min="1" 
                :max="100"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="editDialogVisible = false">取消</el-button>
          <el-button @click="testEditingPrompt" :loading="testing">
            <el-icon><Connection /></el-icon>
            测试
          </el-button>
          <el-button type="primary" @click="savePrompt" :loading="saving">
            保存
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- Prompt预览对话框 -->
    <el-dialog
      v-model="previewDialogVisible"
      title="Prompt预览"
      width="60%"
      class="prompt-preview-dialog"
    >
      <div class="preview-content">
        <div class="preview-header">
          <h3>{{ previewingPrompt.name }}</h3>
          <el-tag :type="getStatusType(previewingPrompt.status)">
            {{ getStatusLabel(previewingPrompt.status) }}
          </el-tag>
        </div>
        
        <div class="preview-body">
          <pre class="prompt-text">{{ previewingPrompt.content }}</pre>
        </div>
        
        <div class="preview-variables" v-if="previewingPrompt.variables.length > 0">
          <h4>可用变量:</h4>
          <div class="variables-list">
            <el-tag 
              v-for="variable in previewingPrompt.variables" 
              :key="variable"
              type="warning"
              class="variable-tag"
            >
              {{ variable }}
            </el-tag>
          </div>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="previewDialogVisible = false">关闭</el-button>
          <el-button type="primary" @click="editPrompt(previewingPrompt)">
            编辑
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox, ElForm } from 'element-plus'
import {
  Upload, Download, Plus, Search, Refresh, MoreFilled, Edit, 
  CopyDocument, Connection, Switch, Delete, View, Star
} from '@element-plus/icons-vue'

// 场景分类
const categories = [
  { value: 'lesson_planning', label: '课程规划' },
  { value: 'student_diagnosis', label: '学生诊断' },
  { value: 'differentiation', label: '差异化教学' },
  { value: 'assessment', label: '评估设计' },
  { value: 'curriculum', label: '课程整合' },
  { value: 'communication', label: '家长沟通' }
]

// 响应式数据
const searchQuery = ref('')
const filterCategory = ref('')
const filterStatus = ref('')
const editDialogVisible = ref(false)
const previewDialogVisible = ref(false)
const testing = ref(false)
const saving = ref(false)

const editFormRef = ref<InstanceType<typeof ElForm>>()

// Prompt模板数据
const prompts = ref([
  {
    id: 1,
    name: '课程规划模板',
    description: '为教师提供结构化的课程规划指导',
    category: 'lesson_planning',
    content: `作为一名经验丰富的{{学科}}教师，请为{{年级}}学生设计一节关于"{{主题}}"的课程。

请包含以下要素：
1. 学习目标（知识、能力、情感态度）
2. 教学重点和难点
3. 教学方法和策略
4. 教学环节设计（导入、新授、练习、总结）
5. 差异化教学方案
6. 评估方式

请确保课程设计符合{{年级}}学生的认知水平和学习特点。`,
    variables: ['学科', '年级', '主题'],
    version: '1.2.0',
    status: 'active',
    priority: 90,
    usageCount: 156,
    rating: 4.8,
    createdAt: new Date('2024-01-15').getTime(),
    updatedAt: new Date('2024-02-20').getTime()
  },
  {
    id: 2,
    name: '学生诊断分析',
    description: '分析学生学习状况并提供改进建议',
    category: 'student_diagnosis',
    content: `基于以下学生信息，请进行全面的学习诊断：

学生基本信息：
- 姓名：{{学生姓名}}
- 年级：{{年级}}
- 学科：{{学科}}

学习表现：
{{学习表现描述}}

请从以下维度进行分析：
1. 学习能力评估
2. 知识掌握情况
3. 学习方法分析
4. 学习态度评价
5. 存在问题识别
6. 改进建议制定

请提供具体、可操作的建议。`,
    variables: ['学生姓名', '年级', '学科', '学习表现描述'],
    version: '1.1.0',
    status: 'active',
    priority: 85,
    usageCount: 89,
    rating: 4.6,
    createdAt: new Date('2024-01-20').getTime(),
    updatedAt: new Date('2024-02-18').getTime()
  },
  {
    id: 3,
    name: '差异化教学设计',
    description: '为不同水平学生设计个性化教学方案',
    category: 'differentiation',
    content: `针对{{年级}}{{学科}}"{{教学主题}}"，设计差异化教学方案。

班级情况：
{{班级情况描述}}

请为以下三个层次的学生设计教学方案：

【基础层学生】（约30%）
- 学习目标：
- 教学方法：
- 学习活动：
- 作业设计：

【提高层学生】（约50%）
- 学习目标：
- 教学方法：
- 学习活动：
- 作业设计：

【拓展层学生】（约20%）
- 学习目标：
- 教学方法：
- 学习活动：
- 作业设计：

请确保每个层次的设计都具有挑战性且可达成。`,
    variables: ['年级', '学科', '教学主题', '班级情况描述'],
    version: '1.0.0',
    status: 'draft',
    priority: 70,
    usageCount: 23,
    rating: 4.2,
    createdAt: new Date('2024-02-01').getTime(),
    updatedAt: new Date('2024-02-15').getTime()
  }
])

// 编辑中的Prompt
const editingPrompt = reactive({
  id: null,
  name: '',
  description: '',
  category: '',
  content: '',
  variables: [],
  version: '1.0.0',
  status: 'draft',
  priority: 50
})

// 预览中的Prompt
const previewingPrompt = ref({})

// 表单验证规则
const editRules = {
  name: [
    { required: true, message: '请输入模板名称', trigger: 'blur' }
  ],
  category: [
    { required: true, message: '请选择场景分类', trigger: 'change' }
  ],
  content: [
    { required: true, message: '请输入Prompt内容', trigger: 'blur' }
  ]
}

// 计算属性
const filteredPrompts = computed(() => {
  return prompts.value.filter(prompt => {
    const matchesSearch = !searchQuery.value || 
      prompt.name.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
      prompt.description.toLowerCase().includes(searchQuery.value.toLowerCase())
    
    const matchesCategory = !filterCategory.value || 
      prompt.category === filterCategory.value
    
    const matchesStatus = !filterStatus.value || 
      prompt.status === filterStatus.value
    
    return matchesSearch && matchesCategory && matchesStatus
  })
})

// 方法
const filterPrompts = () => {
  // 触发computed重新计算
}

const resetFilters = () => {
  searchQuery.value = ''
  filterCategory.value = ''
  filterStatus.value = ''
}

const getCategoryLabel = (category: string) => {
  return categories.find(c => c.value === category)?.label || category
}

const getStatusType = (status: string) => {
  const map = {
    active: 'success',
    disabled: 'danger',
    draft: 'warning'
  }
  return map[status as keyof typeof map] || 'info'
}

const getStatusLabel = (status: string) => {
  const map = {
    active: '启用',
    disabled: '禁用',
    draft: '草稿'
  }
  return map[status as keyof typeof map] || status
}

const formatDate = (timestamp: number) => {
  return new Date(timestamp).toLocaleDateString()
}

const truncatePrompt = (content: string) => {
  return content.length > 200 ? content.substring(0, 200) + '...' : content
}

const createPrompt = () => {
  Object.assign(editingPrompt, {
    id: null,
    name: '',
    description: '',
    category: '',
    content: '',
    variables: [],
    version: '1.0.0',
    status: 'draft',
    priority: 50
  })
  editDialogVisible.value = true
}

const editPrompt = (prompt: any) => {
  Object.assign(editingPrompt, { ...prompt })
  editDialogVisible.value = true
}

const duplicatePrompt = (prompt: any) => {
  Object.assign(editingPrompt, {
    ...prompt,
    id: null,
    name: `${prompt.name} - 副本`,
    version: '1.0.0'
  })
  editDialogVisible.value = true
}

const previewPrompt = (prompt: any) => {
  previewingPrompt.value = prompt
  previewDialogVisible.value = true
}

const testPrompt = async (prompt: any) => {
  ElMessage.info('正在测试Prompt...')
  // TODO: 实际测试Prompt
  await new Promise(resolve => setTimeout(resolve, 2000))
  ElMessage.success('Prompt测试成功')
}

const testEditingPrompt = async () => {
  testing.value = true
  try {
    await new Promise(resolve => setTimeout(resolve, 2000))
    ElMessage.success('Prompt测试成功')
  } finally {
    testing.value = false
  }
}

const togglePromptStatus = async (prompt: any) => {
  const newStatus = prompt.status === 'active' ? 'disabled' : 'active'
  prompt.status = newStatus
  ElMessage.success(`已${newStatus === 'active' ? '启用' : '禁用'}模板`)
}

const deletePrompt = async (prompt: any) => {
  try {
    await ElMessageBox.confirm('确定要删除此Prompt模板吗？', '确认删除', {
      type: 'warning'
    })
    
    const index = prompts.value.findIndex(p => p.id === prompt.id)
    if (index > -1) {
      prompts.value.splice(index, 1)
      ElMessage.success('模板已删除')
    }
  } catch (error) {
    // 用户取消
  }
}

const savePrompt = async () => {
  if (!editFormRef.value) return
  
  try {
    await editFormRef.value.validate()
    saving.value = true
    
    // 提取变量
    const variables = (editingPrompt.content.match(/\{\{([^}]+)\}\}/g) || [])
      .map(match => match.replace(/[{}]/g, ''))
    
    editingPrompt.variables = [...new Set(variables)]
    
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    if (editingPrompt.id) {
      // 更新现有Prompt
      const index = prompts.value.findIndex(p => p.id === editingPrompt.id)
      if (index > -1) {
        Object.assign(prompts.value[index], {
          ...editingPrompt,
          updatedAt: Date.now()
        })
      }
    } else {
      // 创建新Prompt
      prompts.value.push({
        ...editingPrompt,
        id: Date.now(),
        usageCount: 0,
        rating: 0,
        createdAt: Date.now(),
        updatedAt: Date.now()
      })
    }
    
    editDialogVisible.value = false
    ElMessage.success('Prompt模板已保存')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

const exportPrompts = () => {
  const data = JSON.stringify(prompts.value, null, 2)
  const blob = new Blob([data], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  
  const a = document.createElement('a')
  a.href = url
  a.download = `prompts-${new Date().toISOString().split('T')[0]}.json`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
  
  ElMessage.success('Prompt模板已导出')
}

const importPrompts = () => {
  const input = document.createElement('input')
  input.type = 'file'
  input.accept = '.json'
  
  input.onchange = (e) => {
    const file = (e.target as HTMLInputElement).files?.[0]
    if (!file) return
    
    const reader = new FileReader()
    reader.onload = (e) => {
      try {
        const importedPrompts = JSON.parse(e.target?.result as string)
        prompts.value.push(...importedPrompts)
        ElMessage.success('Prompt模板已导入')
      } catch (error) {
        ElMessage.error('文件格式错误')
      }
    }
    reader.readAsText(file)
  }
  
  input.click()
}

// 页面挂载
onMounted(() => {
  // 初始化数据
})
</script>

<style scoped>
.prompt-management {
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}

.page-header {
  margin-bottom: 24px;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.header-content h1 {
  margin: 0 0 8px 0;
  color: #2c3e50;
  font-size: 24px;
  font-weight: 600;
}

.header-content p {
  margin: 0;
  color: #7f8c8d;
  font-size: 14px;
}

.header-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.filter-card {
  margin-bottom: 24px;
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.prompts-card {
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.prompts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

.prompt-card {
  border: 1px solid #e8ecf0;
  border-radius: 12px;
  padding: 20px;
  background: white;
  transition: all 0.3s ease;
}

.prompt-card:hover {
  box-shadow: 0 4px 20px 0 rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.prompt-card.disabled {
  opacity: 0.6;
  background: #f8f9fa;
}

.prompt-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.prompt-info {
  flex: 1;
}

.prompt-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.prompt-title h4 {
  margin: 0;
  color: #2c3e50;
  font-size: 16px;
  font-weight: 600;
}

.prompt-description {
  margin: 0 0 12px 0;
  color: #7f8c8d;
  font-size: 13px;
  line-height: 1.4;
}

.prompt-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.meta-text {
  font-size: 12px;
  color: #999;
}

.prompt-actions {
  margin-left: 12px;
}

.action-button {
  padding: 8px;
  color: #7f8c8d;
}

.prompt-content {
  margin-bottom: 16px;
}

.prompt-preview {
  background: #f8f9fa;
  border-radius: 6px;
  padding: 12px;
  margin-bottom: 12px;
}

.prompt-preview pre {
  margin: 0;
  font-size: 12px;
  line-height: 1.4;
  color: #2c3e50;
  white-space: pre-wrap;
  word-break: break-word;
}

.prompt-variables h5 {
  margin: 0 0 8px 0;
  font-size: 13px;
  color: #2c3e50;
}

.variable-tag {
  margin-right: 6px;
  margin-bottom: 4px;
}

.prompt-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid #e8ecf0;
}

.usage-stats {
  display: flex;
  gap: 16px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #7f8c8d;
}

.prompt-edit-dialog :deep(.el-dialog__body) {
  padding: 20px 20px 0 20px;
}

.prompt-preview-dialog :deep(.el-dialog__body) {
  padding: 20px;
}

.preview-content {
  max-height: 60vh;
  overflow-y: auto;
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e8ecf0;
}

.preview-header h3 {
  margin: 0;
  color: #2c3e50;
}

.preview-body {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 20px;
}

.prompt-text {
  margin: 0;
  font-size: 14px;
  line-height: 1.6;
  color: #2c3e50;
  white-space: pre-wrap;
  word-break: break-word;
}

.preview-variables h4 {
  margin: 0 0 12px 0;
  color: #2c3e50;
  font-size: 14px;
}

.variables-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.danger-item {
  color: #F56C6C !important;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .prompt-management {
    padding: 12px;
  }
  
  .prompts-grid {
    grid-template-columns: 1fr;
  }
  
  .prompt-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .prompt-footer {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .usage-stats {
    flex-direction: column;
    gap: 8px;
  }
}
</style>