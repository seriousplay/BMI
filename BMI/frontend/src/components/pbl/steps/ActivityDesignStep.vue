<template>
  <div class="activity-design-step">
    <div class="step-layout">
      <!-- 左侧：项目阶段管理 -->
      <div class="left-panel">
        <div class="section">
          <h4 class="section-title">
            项目阶段规划
            <el-tooltip content="将项目分解为有序的学习阶段" placement="top">
              <el-icon><QuestionFilled /></el-icon>
            </el-tooltip>
          </h4>
          
          <div class="phases-timeline">
            <div 
              v-for="(phase, index) in projectPhases" 
              :key="phase.id"
              class="phase-item"
              :class="{ active: activePhaseIndex === index }"
            >
              <!-- 阶段头部 -->
              <div class="phase-header" @click="setActivePhase(index)">
                <div class="phase-number">{{ index + 1 }}</div>
                <div class="phase-info">
                  <el-input 
                    v-if="editingPhase === index"
                    v-model="phase.name"
                    @blur="editingPhase = -1"
                    @keyup.enter="editingPhase = -1"
                    size="small"
                    @click.stop
                  />
                  <div v-else class="phase-name" @dblclick="editingPhase = index">
                    {{ phase.name || `阶段 ${index + 1}` }}
                  </div>
                  <div class="phase-meta">
                    <span class="phase-duration">{{ phase.duration }}天</span>
                    <span class="phase-activities">{{ phase.activities.length }}个活动</span>
                  </div>
                </div>
                <div class="phase-actions">
                  <el-button @click.stop="removePhase(index)" type="danger" link size="small">
                    <el-icon><Delete /></el-icon>
                  </el-button>
                </div>
              </div>
              
              <!-- 阶段描述 -->
              <div v-if="activePhaseIndex === index" class="phase-details">
                <el-input 
                  v-model="phase.description"
                  type="textarea"
                  :rows="2"
                  placeholder="描述这个阶段的主要目标和内容..."
                />
                
                <div class="phase-config">
                  <div class="config-item">
                    <label>持续天数:</label>
                    <el-input-number 
                      v-model="phase.duration"
                      :min="1"
                      :max="30"
                      size="small"
                      controls-position="right"
                      style="width: 100px"
                    />
                  </div>
                  
                  <div class="config-item">
                    <label>学习目标:</label>
                    <el-select 
                      v-model="phase.learningGoals"
                      multiple
                      filterable
                      allow-create
                      placeholder="添加学习目标"
                      style="width: 200px"
                    >
                      <el-option 
                        v-for="goal in commonLearningGoals"
                        :key="goal"
                        :label="goal"
                        :value="goal"
                      />
                    </el-select>
                  </div>
                </div>
              </div>
              
              <!-- 时间线连接线 -->
              <div v-if="index < projectPhases.length - 1" class="timeline-connector"></div>
            </div>
            
            <!-- 添加阶段按钮 -->
            <el-button 
              @click="addPhase"
              type="primary" 
              :icon="Plus"
              class="add-phase-btn"
              block
              dashed
            >
              添加项目阶段
            </el-button>
          </div>
        </div>

        <!-- 时间分配预览 -->
        <div class="section">
          <h4 class="section-title">时间分配预览</h4>
          <div class="timeline-preview">
            <div class="total-duration">
              <span class="duration-label">项目总时长:</span>
              <span class="duration-value">{{ totalDuration }}天</span>
            </div>
            
            <div class="duration-chart">
              <div 
                v-for="(phase, index) in projectPhases"
                :key="phase.id"
                class="duration-bar"
                :style="{ 
                  width: `${(phase.duration / totalDuration) * 100}%`,
                  backgroundColor: getPhaseColor(index)
                }"
                :title="`${phase.name}: ${phase.duration}天`"
              ></div>
            </div>
            
            <div class="duration-labels">
              <div 
                v-for="(phase, index) in projectPhases"
                :key="`label-${phase.id}`"
                class="duration-label-item"
                :style="{ width: `${(phase.duration / totalDuration) * 100}%` }"
              >
                <div class="label-color" :style="{ backgroundColor: getPhaseColor(index) }"></div>
                <span class="label-text">{{ phase.name }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：活动详细设计 -->
      <div class="right-panel">
        <div class="section">
          <h4 class="section-title">
            活动详细设计
            <span v-if="currentPhase" class="current-phase-indicator">
              - {{ currentPhase.name }}
            </span>
          </h4>
          
          <div v-if="currentPhase" class="activities-list">
            <div 
              v-for="(activity, activityIndex) in currentPhase.activities" 
              :key="activity.id"
              class="activity-card"
            >
              <div class="activity-header">
                <div class="activity-type-badge">
                  <el-tag :type="getActivityTypeColor(activity.type)" size="small">
                    {{ getActivityTypeLabel(activity.type) }}
                  </el-tag>
                  <el-tag :type="getActivityFormatColor(activity.format)" size="small" effect="plain">
                    {{ getActivityFormatLabel(activity.format) }}
                  </el-tag>
                </div>
                <el-button 
                  @click="removeActivity(activityIndex)"
                  type="danger"
                  link
                  size="small"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
              </div>
              
              <div class="activity-content">
                <el-input 
                  v-model="activity.title"
                  placeholder="活动标题"
                  class="activity-title"
                />
                
                <el-input 
                  v-model="activity.description"
                  type="textarea"
                  :rows="3"
                  placeholder="详细描述活动的内容、目标和过程..."
                />
                
                <div class="activity-config-grid">
                  <div class="config-group">
                    <label>活动类型:</label>
                    <el-select v-model="activity.type" size="small">
                      <el-option label="研究探索" value="research" />
                      <el-option label="实验验证" value="experiment" />
                      <el-option label="讨论交流" value="discussion" />
                      <el-option label="创作制作" value="creation" />
                      <el-option label="展示汇报" value="presentation" />
                      <el-option label="反思总结" value="reflection" />
                    </el-select>
                  </div>
                  
                  <div class="config-group">
                    <label>组织形式:</label>
                    <el-select v-model="activity.format" size="small">
                      <el-option label="个人独立" value="individual" />
                      <el-option label="小组合作" value="group" />
                      <el-option label="全班讨论" value="class" />
                      <el-option label="混合形式" value="mixed" />
                    </el-select>
                  </div>
                  
                  <div class="config-group">
                    <label>预计时长:</label>
                    <el-input-number 
                      v-model="activity.duration"
                      :min="15"
                      :max="180"
                      :step="15"
                      size="small"
                      controls-position="right"
                      style="width: 100px"
                    />
                    <span>分钟</span>
                  </div>
                </div>
                
                <!-- 活动指导 -->
                <div class="activity-instructions">
                  <label>活动指导:</label>
                  <div class="instructions-list">
                    <div 
                      v-for="(instruction, instrIndex) in activity.instructions"
                      :key="instrIndex"
                      class="instruction-item"
                    >
                      <el-input 
                        v-model="activity.instructions[instrIndex]"
                        size="small"
                        placeholder="输入指导步骤..."
                      />
                      <el-button 
                        @click="activity.instructions.splice(instrIndex, 1)"
                        type="danger"
                        link
                        size="small"
                      >
                        <el-icon><Close /></el-icon>
                      </el-button>
                    </div>
                    <el-button 
                      @click="activity.instructions.push('')"
                      type="primary"
                      link
                      size="small"
                    >
                      <el-icon><Plus /></el-icon>
                      添加指导步骤
                    </el-button>
                  </div>
                </div>
                
                <!-- 预期成果 -->
                <div class="activity-deliverables">
                  <label>预期成果:</label>
                  <el-select 
                    v-model="activity.deliverables"
                    multiple
                    filterable
                    allow-create
                    placeholder="添加预期成果"
                    style="width: 100%"
                  >
                    <el-option 
                      v-for="deliverable in commonDeliverables"
                      :key="deliverable"
                      :label="deliverable"
                      :value="deliverable"
                    />
                  </el-select>
                </div>
                
                <!-- 所需资源 -->
                <div class="activity-resources">
                  <label>所需资源:</label>
                  <div class="resources-grid">
                    <el-checkbox-group v-model="activity.resourceTypes">
                      <el-checkbox label="digital">数字工具</el-checkbox>
                      <el-checkbox label="physical">实体材料</el-checkbox>
                      <el-checkbox label="human">人力资源</el-checkbox>
                      <el-checkbox label="location">场地设施</el-checkbox>
                    </el-checkbox-group>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 添加活动按钮 -->
            <el-button 
              @click="addActivity"
              type="primary" 
              :icon="Plus"
              class="add-activity-btn"
              block
              dashed
            >
              添加学习活动
            </el-button>
          </div>
          
          <!-- 无选中阶段提示 -->
          <div v-else class="no-phase-selected">
            <el-empty 
              description="请先选择一个项目阶段来设计活动"
              :image-size="120"
            />
          </div>
        </div>

        <!-- AI智能建议 -->
        <div class="section">
          <h4 class="section-title">
            AI智能建议
            <el-button 
              @click="generateActivitySuggestions"
              type="primary"
              size="small"
              :loading="generatingSuggestions"
            >
              <el-icon><MagicStick /></el-icon>
              生成建议
            </el-button>
          </h4>
          
          <div v-if="activitySuggestions.length > 0" class="suggestions-list">
            <div 
              v-for="suggestion in activitySuggestions"
              :key="suggestion.id"
              class="suggestion-card"
            >
              <div class="suggestion-header">
                <div class="suggestion-type">
                  <el-tag size="small" type="info">{{ suggestion.category }}</el-tag>
                </div>
                <el-button 
                  @click="applySuggestion(suggestion)"
                  type="primary"
                  link
                  size="small"
                >
                  应用
                </el-button>
              </div>
              
              <div class="suggestion-content">
                <div class="suggestion-title">{{ suggestion.title }}</div>
                <div class="suggestion-desc">{{ suggestion.description }}</div>
              </div>
              
              <div class="suggestion-meta">
                <span class="confidence">推荐度: {{ Math.round(suggestion.confidence * 100) }}%</span>
              </div>
            </div>
          </div>
          
          <div v-else class="no-suggestions">
            <p>点击"生成建议"获取AI智能活动推荐</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch } from 'vue'
import { QuestionFilled, Delete, Plus, Close, MagicStick } from '@element-plus/icons-vue'
import type { ProjectPhase, Activity } from '@/types'

// Props和Emits
const modelValue = defineModel<ProjectPhase[]>()
const props = defineProps<{
  integration?: any
}>()

const emit = defineEmits<{
  validate: [valid: boolean]
}>()

// 响应式数据
const projectPhases = ref<ProjectPhase[]>([])
const activePhaseIndex = ref(0)
const editingPhase = ref(-1)
const generatingSuggestions = ref(false)
const activitySuggestions = ref<any[]>([])

// 常见学习目标
const commonLearningGoals = [
  '理解核心概念', '培养实践技能', '发展批判思维', '增强团队协作',
  '提升创新能力', '加强沟通表达', '建立知识连接', '形成问题意识'
]

// 常见交付成果
const commonDeliverables = [
  '研究报告', '展示演讲', '创意作品', '实验记录', '调研数据',
  '模型制作', '方案设计', '反思日志', '同伴评价', '学习档案'
]

// 计算属性
const currentPhase = computed(() => {
  return projectPhases.value[activePhaseIndex.value] || null
})

const totalDuration = computed(() => {
  return projectPhases.value.reduce((sum, phase) => sum + phase.duration, 0)
})

const isValid = computed(() => {
  return projectPhases.value.length > 0 &&
         projectPhases.value.every(phase => 
           phase.name.trim().length > 0 &&
           phase.activities.length > 0 &&
           phase.activities.every(activity => 
             activity.title.trim().length > 0 &&
             activity.description.trim().length > 0
           )
         )
})

// 方法
const getPhaseColor = (index: number) => {
  const colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe']
  return colors[index % colors.length]
}

const getActivityTypeLabel = (type: string) => {
  const labels = {
    research: '研究探索',
    experiment: '实验验证', 
    discussion: '讨论交流',
    creation: '创作制作',
    presentation: '展示汇报',
    reflection: '反思总结'
  }
  return labels[type as keyof typeof labels] || type
}

const getActivityTypeColor = (type: string) => {
  const colors = {
    research: '',
    experiment: 'success',
    discussion: 'warning',
    creation: 'danger',
    presentation: 'info',
    reflection: ''
  }
  return colors[type as keyof typeof colors] || ''
}

const getActivityFormatLabel = (format: string) => {
  const labels = {
    individual: '个人',
    group: '小组', 
    class: '全班',
    mixed: '混合'
  }
  return labels[format as keyof typeof labels] || format
}

const getActivityFormatColor = (format: string) => {
  const colors = {
    individual: '',
    group: 'success',
    class: 'warning', 
    mixed: 'info'
  }
  return colors[format as keyof typeof colors] || ''
}

const setActivePhase = (index: number) => {
  activePhaseIndex.value = index
}

const addPhase = () => {
  const newPhase: ProjectPhase = {
    id: `phase-${Date.now()}`,
    name: `阶段 ${projectPhases.value.length + 1}`,
    description: '',
    order: projectPhases.value.length,
    activities: [],
    duration: 7,
    dependencies: [],
    learningGoals: [],
    milestones: [],
    status: 'not_started'
  }
  
  projectPhases.value.push(newPhase)
  activePhaseIndex.value = projectPhases.value.length - 1
  validateStep()
}

const removePhase = (index: number) => {
  if (projectPhases.value.length <= 1) return
  
  projectPhases.value.splice(index, 1)
  
  // 调整活跃索引
  if (activePhaseIndex.value >= index) {
    activePhaseIndex.value = Math.max(0, activePhaseIndex.value - 1)
  }
  
  // 更新阶段序号
  projectPhases.value.forEach((phase, idx) => {
    phase.order = idx
  })
  
  validateStep()
}

const addActivity = () => {
  if (!currentPhase.value) return
  
  const newActivity: Activity & { resourceTypes: string[] } = {
    id: `activity-${Date.now()}`,
    title: '',
    description: '',
    type: 'research',
    format: 'group',
    duration: 45,
    resources: [],
    instructions: [''],
    deliverables: [],
    assessmentPoints: [],
    resourceTypes: []
  }
  
  currentPhase.value.activities.push(newActivity)
  validateStep()
}

const removeActivity = (index: number) => {
  if (!currentPhase.value) return
  
  currentPhase.value.activities.splice(index, 1)
  validateStep()
}

const generateActivitySuggestions = async () => {
  generatingSuggestions.value = true
  
  try {
    // 模拟AI生成建议
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    activitySuggestions.value = [
      {
        id: 'sug1',
        title: '实地调研活动',
        description: '组织学生到社区进行环境问题实地调查，收集第一手资料',
        category: '实践体验',
        confidence: 0.92,
        suggestedPhase: activePhaseIndex.value,
        activityType: 'research',
        estimatedDuration: 90
      },
      {
        id: 'sug2', 
        title: '跨学科数据分析',
        description: '运用数学统计方法分析调研数据，制作可视化图表',
        category: '技能整合',
        confidence: 0.88,
        suggestedPhase: activePhaseIndex.value,
        activityType: 'creation',
        estimatedDuration: 60
      },
      {
        id: 'sug3',
        title: '成果展示会',
        description: '举办项目成果展示会，邀请专家和家长参与评价',
        category: '展示交流',
        confidence: 0.85,
        suggestedPhase: Math.min(activePhaseIndex.value + 1, projectPhases.value.length - 1),
        activityType: 'presentation',
        estimatedDuration: 120
      }
    ]
  } catch (error) {
    console.error('生成建议失败:', error)
  } finally {
    generatingSuggestions.value = false
  }
}

const applySuggestion = (suggestion: any) => {
  const targetPhase = projectPhases.value[suggestion.suggestedPhase]
  if (!targetPhase) return
  
  const newActivity: Activity & { resourceTypes: string[] } = {
    id: `activity-${Date.now()}`,
    title: suggestion.title,
    description: suggestion.description,
    type: suggestion.activityType,
    format: 'group',
    duration: suggestion.estimatedDuration,
    resources: [],
    instructions: ['根据建议进行具体实施'],
    deliverables: [],
    assessmentPoints: [],
    resourceTypes: []
  }
  
  targetPhase.activities.push(newActivity)
  
  // 移除已应用的建议
  const index = activitySuggestions.value.findIndex(s => s.id === suggestion.id)
  if (index > -1) {
    activitySuggestions.value.splice(index, 1)
  }
  
  validateStep()
}

const validateStep = () => {
  emit('validate', isValid.value)
}

// 监听变化
watch(projectPhases, (newValue) => {
  modelValue.value = newValue
}, { deep: true })

watch(isValid, (valid) => {
  emit('validate', valid)
}, { immediate: true })

// 初始化
if (!modelValue.value || modelValue.value.length === 0) {
  addPhase() // 默认添加一个阶段
} else {
  projectPhases.value = modelValue.value
}
</script>

<style scoped>
.activity-design-step {
  padding: 24px;
}

.step-layout {
  display: grid;
  grid-template-columns: 400px 1fr;
  gap: 32px;
  min-height: 600px;
}

.section {
  margin-bottom: 32px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.current-phase-indicator {
  color: var(--el-color-primary);
  font-weight: 500;
}

.phases-timeline {
  display: flex;
  flex-direction: column;
  gap: 16px;
  position: relative;
}

.phase-item {
  position: relative;
}

.phase-item.active .phase-header {
  border-color: var(--el-color-primary);
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05), rgba(118, 75, 162, 0.05));
}

.phase-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  border: 2px solid #f0f0f0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.phase-header:hover {
  border-color: var(--el-color-primary);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.1);
}

.phase-number {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--el-color-primary);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  flex-shrink: 0;
}

.phase-info {
  flex: 1;
}

.phase-name {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.phase-meta {
  display: flex;
  gap: 16px;
  font-size: 13px;
  color: #666;
}

.phase-details {
  margin-top: 16px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.phase-config {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.config-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.config-item label {
  font-size: 14px;
  color: #666;
  min-width: 70px;
}

.timeline-connector {
  position: absolute;
  left: 27px;
  top: 72px;
  width: 2px;
  height: 24px;
  background: linear-gradient(to bottom, var(--el-color-primary), rgba(102, 126, 234, 0.3));
}

.add-phase-btn {
  height: 50px;
  border: 2px dashed #d9d9d9;
  background: transparent;
  color: #666;
  font-weight: 500;
}

.add-phase-btn:hover {
  border-color: var(--el-color-primary);
  color: var(--el-color-primary);
}

.timeline-preview {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.total-duration {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.duration-label {
  font-size: 14px;
  color: #666;
}

.duration-value {
  font-size: 18px;
  font-weight: 600;
  color: var(--el-color-primary);
}

.duration-chart {
  display: flex;
  height: 8px;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 12px;
}

.duration-bar {
  height: 100%;
  transition: all 0.3s ease;
}

.duration-labels {
  display: flex;
}

.duration-label-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #666;
}

.label-color {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.label-text {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.activities-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-height: 500px;
  overflow-y: auto;
  padding-right: 8px;
}

.activity-card {
  padding: 20px;
  border: 1px solid #e8e8e8;
  border-radius: 12px;
  background: #fafafa;
  transition: all 0.3s ease;
}

.activity-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  transform: translateY(-1px);
}

.activity-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.activity-type-badge {
  display: flex;
  gap: 8px;
}

.activity-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.activity-title {
  font-weight: 600;
}

.activity-config-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.config-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.config-group label {
  font-size: 14px;
  color: #666;
}

.activity-instructions {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.activity-instructions label,
.activity-deliverables label,
.activity-resources label {
  font-size: 14px;
  color: #666;
  font-weight: 500;
}

.instructions-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.instruction-item {
  display: flex;
  gap: 8px;
  align-items: center;
}

.activity-deliverables,
.activity-resources {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.resources-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.add-activity-btn {
  height: 50px;
  border: 2px dashed #d9d9d9;
  background: transparent;
  color: #666;
  font-weight: 500;
}

.add-activity-btn:hover {
  border-color: var(--el-color-primary);
  color: var(--el-color-primary);
}

.no-phase-selected {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 300px;
}

.suggestions-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 300px;
  overflow-y: auto;
}

.suggestion-card {
  padding: 16px;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  background: #f8f9fa;
  transition: all 0.3s ease;
}

.suggestion-card:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.suggestion-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.suggestion-content {
  margin-bottom: 8px;
}

.suggestion-title {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.suggestion-desc {
  font-size: 14px;
  color: #666;
  line-height: 1.4;
}

.suggestion-meta {
  display: flex;
  justify-content: flex-end;
}

.confidence {
  font-size: 12px;
  color: #999;
}

.no-suggestions {
  text-align: center;
  color: #666;
  padding: 20px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .step-layout {
    grid-template-columns: 1fr;
    gap: 24px;
  }
}

@media (max-width: 768px) {
  .activity-config-grid {
    grid-template-columns: 1fr;
  }
  
  .phase-meta {
    flex-direction: column;
    gap: 4px;
  }
  
  .duration-labels {
    flex-direction: column;
    gap: 4px;
  }
  
  .resources-grid {
    grid-template-columns: 1fr;
  }
}
</style>