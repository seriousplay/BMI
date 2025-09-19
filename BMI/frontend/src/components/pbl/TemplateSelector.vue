<template>
  <div class="template-selector">
    <!-- 模板选择头部 -->
    <div class="selector-header">
      <h3>选择项目模板</h3>
      <p>从预设模板开始，或创建全新项目</p>
      
      <!-- 搜索和过滤 -->
      <div class="search-controls">
        <el-input
          v-model="searchQuery"
          placeholder="搜索模板..."
          prefix-icon="Search"
          clearable
          @input="filterTemplates"
        />
        
        <el-select
          v-model="selectedCategory"
          placeholder="选择分类"
          clearable
          @change="filterTemplates"
          style="width: 200px; margin-left: 16px;"
        >
          <el-option
            v-for="category in templateCategories"
            :key="category.id"
            :label="category.name"
            :value="category.id"
          >
            <el-icon style="margin-right: 8px;"><component :is="category.icon" /></el-icon>
            {{ category.name }}
          </el-option>
        </el-select>
      </div>
    </div>

    <!-- 模板卡片网格 -->
    <div class="templates-grid">
      <!-- 空白模板选项 -->
      <div 
        class="template-card blank-template"
        :class="{ selected: selectedTemplate === 'blank' }"
        @click="selectTemplate('blank')"
      >
        <div class="template-icon blank-icon">
          <el-icon size="32"><Plus /></el-icon>
        </div>
        <div class="template-content">
          <h4>空白项目</h4>
          <p>从零开始创建全新的项目制学习方案</p>
          <div class="template-meta">
            <span class="difficulty blank">自定义</span>
          </div>
        </div>
      </div>

      <!-- 预设模板 -->
      <div 
        v-for="template in filteredTemplates"
        :key="template.id"
        class="template-card"
        :class="{ selected: selectedTemplate === template.id }"
        @click="selectTemplate(template.id)"
      >
        <div class="template-actions">
          <el-button 
            type="primary" 
            size="small" 
            text 
            @click.stop="editTemplate(template)"
            style="position: absolute; top: 8px; right: 8px; z-index: 10;"
          >
            编辑
          </el-button>
        </div>
        
        <div class="template-icon">
          <el-icon size="32"><component :is="template.icon" /></el-icon>
        </div>
        <div class="template-content">
          <h4>{{ template.title }}</h4>
          <p>{{ template.description }}</p>
          <div class="template-meta">
            <span class="difficulty" :class="template.difficulty">
              {{ getDifficultyLabel(template.difficulty) }}
            </span>
            <span class="duration">{{ template.duration }}周</span>
            <span class="rating">
              <el-icon><Star /></el-icon>
              {{ template.rating }}
            </span>
          </div>
          <div class="template-tags">
            <el-tag 
              v-for="tag in template.tags.slice(0, 3)" 
              :key="tag"
              size="small"
              type="info"
            >
              {{ tag }}
            </el-tag>
          </div>
        </div>
      </div>
    </div>

    <!-- 模板预览 -->
    <div v-if="selectedTemplateData && selectedTemplate !== 'blank'" class="template-preview">
      <el-card>
        <template #header>
          <div class="preview-header">
            <h4>{{ selectedTemplateData.title }} - 详细预览</h4>
            <el-button 
              type="primary" 
              @click="useTemplate"
              :disabled="!selectedTemplate"
            >
              使用此模板
            </el-button>
          </div>
        </template>
        
        <div class="preview-content">
          <div class="preview-section">
            <h5>学习目标</h5>
            <ul>
              <li v-for="objective in selectedTemplateData.template.learningObjectives?.slice(0, 3)" :key="objective.id">
                {{ objective.description }}
              </li>
            </ul>
          </div>
          
          <div class="preview-section">
            <h5>涉及学科</h5>
            <div class="subjects-list">
              <el-tag 
                v-for="subject in selectedTemplateData.subjects" 
                :key="subject"
                type="success"
              >
                {{ subject }}
              </el-tag>
            </div>
          </div>
          
          <div class="preview-section">
            <h5>项目阶段</h5>
            <div class="phases-list">
              <div 
                v-for="phase in selectedTemplateData.template.phases?.slice(0, 4)" 
                :key="phase.id"
                class="phase-item"
              >
                <strong>{{ phase.name }}</strong>
                <span>{{ phase.duration }}天</span>
              </div>
            </div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 操作按钮 -->
    <div class="selector-actions">
      <el-button @click="$emit('cancel')">取消</el-button>
      <el-button 
        v-if="selectedTemplate === 'blank'"
        type="primary" 
        @click="startFromScratch"
      >
        开始创建
      </el-button>
    </div>

    <!-- 模板编辑器 -->
    <TemplateEditor 
      ref="templateEditorRef"
      @template-updated="handleTemplateUpdated"
    />

  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { Plus, Star, Setting, Reading, Grid, User, Picture, Search } from '@element-plus/icons-vue'
import type { ProjectTemplate, TemplateCategory, PBLProject } from '@/types'
import TemplateEditor from './TemplateEditor.vue'

// 组件事件
const emit = defineEmits<{
  'template-selected': [template: ProjectTemplate | null]
  'start-blank': []
  'cancel': []
}>()

// 响应式数据
const searchQuery = ref('')
const selectedCategory = ref<string>()
const selectedTemplate = ref<string>()
const filteredTemplates = ref<ProjectTemplate[]>([])
const templateEditorRef = ref()

// 模板分类定义
const templateCategories: TemplateCategory[] = [
  {
    id: 'stem',
    name: 'STEM项目',
    description: '科学、技术、工程、数学融合项目',
    icon: 'Setting',
    templates: []
  },
  {
    id: 'humanities',
    name: '人文社科',
    description: '语言文学、历史文化类项目',
    icon: 'Reading', 
    templates: []
  },
  {
    id: 'interdisciplinary',
    name: '跨学科融合',
    description: '多学科深度整合项目',
    icon: 'Grid',
    templates: []
  },
  {
    id: 'social-science',
    name: '社会实践',
    description: '关注社会问题的实践项目',
    icon: 'User',
    templates: []
  },
  {
    id: 'arts',
    name: '艺术创作',
    description: '美术、音乐、设计类创作项目',
    icon: 'Picture',
    templates: []
  },
  {
    id: 'environmental',
    name: '环境科学',
    description: '环保、生态、可持续发展项目',
    icon: 'Search',
    templates: []
  }
]

// 导入模板数据
import { projectTemplates as allTemplates, getTemplatesByCategory, getPopularTemplates } from '@/data/projectTemplates'

// 预设项目模板
const projectTemplates = ref<ProjectTemplate[]>([])

// 计算属性
const selectedTemplateData = computed(() => {
  if (!selectedTemplate.value || selectedTemplate.value === 'blank') return null
  return projectTemplates.value.find(t => t.id === selectedTemplate.value)
})

// 方法
const getDifficultyLabel = (difficulty: string) => {
  const labels = {
    beginner: '入门',
    intermediate: '中级', 
    advanced: '高级'
  }
  return labels[difficulty as keyof typeof labels] || difficulty
}

const filterTemplates = () => {
  let filtered = projectTemplates.value

  // 按分类过滤
  if (selectedCategory.value) {
    filtered = filtered.filter(t => t.category === selectedCategory.value)
  }

  // 按搜索词过滤
  if (searchQuery.value.trim()) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(t => 
      t.title.toLowerCase().includes(query) ||
      t.description.toLowerCase().includes(query) ||
      t.tags.some(tag => tag.toLowerCase().includes(query)) ||
      t.subjects.some(subject => subject.toLowerCase().includes(query))
    )
  }

  filteredTemplates.value = filtered
}

const selectTemplate = (templateId: string) => {
  selectedTemplate.value = templateId
}

const useTemplate = () => {
  if (selectedTemplateData.value) {
    emit('template-selected', selectedTemplateData.value)
  }
}

const startFromScratch = () => {
  emit('start-blank')
}

// 加载模板数据
const loadTemplates = async () => {
  try {
    // 模拟加载延迟
    await new Promise(resolve => setTimeout(resolve, 300))
    
    // 加载所有模板
    projectTemplates.value = [...allTemplates]
    
    // 初始过滤
    filterTemplates()
    
    console.log('已加载', projectTemplates.value.length, '个项目模板')
  } catch (error) {
    console.error('加载模板失败:', error)
    projectTemplates.value = []
  }
}

onMounted(() => {
  loadTemplates()
})

// 编辑模板
const editTemplate = (template: ProjectTemplate) => {
  console.log('编辑模板:', template.title)
  templateEditorRef.value?.openEditor(template)
}

// 处理模板更新
const handleTemplateUpdated = (updatedTemplate: ProjectTemplate) => {
  console.log('模板已更新:', updatedTemplate.title)
  
  // 在本地模板列表中更新模板
  const index = projectTemplates.value.findIndex(t => t.id === updatedTemplate.id)
  if (index > -1) {
    projectTemplates.value[index] = updatedTemplate
  }
  
  // 重新过滤模板
  filterTemplates()
}

// 暴露方法给父组件
defineExpose({
  getSelectedTemplate: () => selectedTemplateData.value,
  resetSelection: () => {
    selectedTemplate.value = undefined
    searchQuery.value = ''
    selectedCategory.value = undefined
    filterTemplates()
  }
})
</script>

<style scoped>
.template-selector {
  padding: 24px;
  background: #f5f7fa;
  min-height: 600px;
}

.selector-header {
  text-align: center;
  margin-bottom: 32px;
}

.selector-header h3 {
  margin: 0 0 8px 0;
  font-size: 24px;
  font-weight: 600;
  color: #333;
}

.selector-header p {
  margin: 0 0 24px 0;
  color: #666;
  font-size: 16px;
}

.search-controls {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
}

.templates-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
}

.template-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 2px solid transparent;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.template-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
}

.template-card.selected {
  border-color: #409eff;
  background: #f0f9ff;
}

.template-card.blank-template {
  border: 2px dashed #ddd;
  text-align: center;
}

.template-card.blank-template:hover {
  border-color: #409eff;
  background: #f0f9ff;
}

.template-icon {
  text-align: center;
  margin-bottom: 16px;
  color: #409eff;
}

.blank-icon {
  color: #999;
}

.template-content h4 {
  margin: 0 0 8px 0;
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.template-content p {
  margin: 0 0 16px 0;
  color: #666;
  font-size: 14px;
  line-height: 1.5;
}

.template-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
  font-size: 12px;
}

.difficulty {
  padding: 2px 8px;
  border-radius: 12px;
  font-weight: 500;
}

.difficulty.beginner {
  background: #e7f5e7;
  color: #52c41a;
}

.difficulty.intermediate {
  background: #fff7e6;
  color: #fa8c16;
}

.difficulty.advanced {
  background: #fff1f0;
  color: #f5222d;
}

.difficulty.blank {
  background: #f0f0f0;
  color: #666;
}

.duration {
  color: #666;
}

.rating {
  display: flex;
  align-items: center;
  gap: 4px;
  color: #fadb14;
}

.template-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.template-preview {
  margin-bottom: 24px;
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.preview-header h4 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.preview-content {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 24px;
}

.preview-section h5 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.preview-section ul {
  margin: 0;
  padding-left: 20px;
}

.preview-section li {
  margin-bottom: 8px;
  color: #666;
  font-size: 14px;
}

.subjects-list,
.phases-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.phase-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #f8f9fa;
  border-radius: 8px;
  font-size: 14px;
}

.selector-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  padding-top: 24px;
  border-top: 1px solid #e4e7ed;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .templates-grid {
    grid-template-columns: 1fr;
  }
  
  .search-controls {
    flex-direction: column;
    gap: 12px;
  }
  
  .preview-content {
    grid-template-columns: 1fr;
  }
}
</style>