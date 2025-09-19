<template>
  <div class="assessment-setup-step">
    <div class="step-layout">
      <!-- 左侧：评估类型配置 -->
      <div class="left-panel">
        <div class="section">
          <h4 class="section-title">
            评估类型配置
            <el-tooltip content="设计多样化的评估方式" placement="top">
              <el-icon><QuestionFilled /></el-icon>
            </el-tooltip>
          </h4>
          
          <div class="assessment-types">
            <div 
              v-for="(type, typeKey) in assessmentTypes" 
              :key="typeKey"
              class="assessment-type-card"
              :class="{ active: selectedTypes.includes(typeKey) }"
              @click="toggleAssessmentType(typeKey)"
            >
              <div class="type-header">
                <div class="type-icon">{{ type.icon }}</div>
                <div class="type-info">
                  <div class="type-name">{{ type.name }}</div>
                  <div class="type-desc">{{ type.description }}</div>
                </div>
                <div v-if="selectedTypes.includes(typeKey)" class="type-check">
                  <el-icon color="var(--el-color-primary)"><Check /></el-icon>
                </div>
              </div>
              
              <div v-if="selectedTypes.includes(typeKey)" class="type-config">
                <div class="config-item">
                  <label>权重比例:</label>
                  <el-slider 
                    v-model="type.weight"
                    :min="10"
                    :max="50"
                    :step="5"
                    show-tooltip
                    style="width: 120px"
                    @change="handleWeightChange"
                  />
                  <span class="weight-value">{{ type.weight }}%</span>
                </div>
                
                <div class="config-item">
                  <label>评估频次:</label>
                  <el-select 
                    v-model="type.frequency" 
                    @change="updateFrequency(typeKey, $event)"
                    size="small" 
                    style="width: 120px"
                  >
                    <el-option label="每阶段" value="phase" />
                    <el-option label="每周" value="weekly" />
                    <el-option label="每活动" value="activity" />
                    <el-option label="最终" value="final" />
                  </el-select>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 权重分配检查 -->
        <div class="section">
          <h4 class="section-title">权重分配检查</h4>
          <div class="weight-distribution">
            <div class="weight-chart">
              <div 
                v-for="(type, key) in selectedAssessmentTypes"
                :key="key"
                class="weight-segment"
                :style="{ 
                  width: `${type.weight}%`,
                  backgroundColor: getTypeColor(key)
                }"
                :title="`${type.name}: ${type.weight}%`"
              ></div>
            </div>
            
            <div class="weight-summary">
              <div class="total-weight">
                <span>总权重: {{ totalWeight }}%</span>
                <span v-if="totalWeight !== 100" class="weight-warning">
                  {{ totalWeight > 100 ? '超出' : '不足' }} {{ Math.abs(100 - totalWeight) }}%
                </span>
              </div>
              
              <div class="weight-details">
                <div 
                  v-for="(type, key) in selectedAssessmentTypes"
                  :key="`detail-${key}`"
                  class="weight-detail"
                >
                  <div class="detail-color" :style="{ backgroundColor: getTypeColor(key) }"></div>
                  <span class="detail-name">{{ type.name }}</span>
                  <span class="detail-weight">{{ type.weight }}%</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：具体评估方案 -->
      <div class="right-panel">
        <!-- 评估标准设计 -->
        <div class="section">
          <h4 class="section-title">
            评估标准设计
            <el-button 
              @click="showRubricDialog = true"
              type="primary"
              size="small"
            >
              <el-icon><Plus /></el-icon>
              创建量规
            </el-button>
          </h4>
          
          <div class="rubrics-list">
            <div 
              v-for="(rubric, index) in rubrics" 
              :key="rubric.id"
              class="rubric-card"
            >
              <div class="rubric-header">
                <div class="rubric-info">
                  <div class="rubric-title">{{ rubric.title }}</div>
                  <div class="rubric-meta">
                    <el-tag size="small" type="info">{{ rubric.criteria.length }}项标准</el-tag>
                    <el-tag size="small" effect="plain">{{ rubric.scaleLevels }}级评分</el-tag>
                  </div>
                </div>
                <el-button 
                  @click="removeRubric(index)"
                  type="danger"
                  link
                  size="small"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
              </div>
              
              <div class="rubric-preview">
                <div class="criteria-preview">
                  <div 
                    v-for="criterion in rubric.criteria.slice(0, 3)"
                    :key="criterion.id"
                    class="criterion-item"
                  >
                    <span class="criterion-name">{{ criterion.name }}</span>
                    <div class="criterion-levels">
                      <div 
                        v-for="level in criterion.levels"
                        :key="level.level"
                        class="level-dot"
                        :style="{ backgroundColor: getLevelColor(level.level, rubric.scaleLevels) }"
                      ></div>
                    </div>
                  </div>
                  <div v-if="rubric.criteria.length > 3" class="more-criteria">
                    +{{ rubric.criteria.length - 3 }}项...
                  </div>
                </div>
              </div>
              
              <div class="rubric-actions">
                <el-button @click="editRubric(index)" type="primary" link size="small">
                  编辑详情
                </el-button>
                <el-button @click="previewRubric(rubric)" type="info" link size="small">
                  预览量规
                </el-button>
              </div>
            </div>
            
            <div v-if="rubrics.length === 0" class="no-rubrics">
              <el-empty 
                description="暂无评估量规，点击上方按钮创建"
                :image-size="100"
              />
            </div>
          </div>
        </div>

        <!-- 评估时间安排 -->
        <div class="section">
          <h4 class="section-title">评估时间安排</h4>
          <div class="assessment-timeline">
            <div 
              v-for="(assessment, index) in assessmentSchedule"
              :key="assessment.id"
              class="timeline-item"
            >
              <div class="timeline-dot" :style="{ backgroundColor: getTypeColor(assessment.type) }"></div>
              <div class="timeline-content">
                <div class="timeline-header">
                  <span class="assessment-name">{{ assessment.title }}</span>
                  <el-tag :type="getTypeTagColor(assessment.type)" size="small">
                    {{ assessmentTypes[assessment.type]?.name }}
                  </el-tag>
                </div>
                <div class="timeline-meta">
                  <span class="assessment-phase">{{ assessment.phase }}</span>
                  <span class="assessment-date">{{ formatDate(assessment.dueDate) }}</span>
                </div>
                <div class="timeline-desc">{{ assessment.description }}</div>
              </div>
              <el-button 
                @click="removeAssessment(index)"
                type="danger"
                link
                size="small"
              >
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            
            <el-button 
              @click="showAssessmentDialog = true"
              type="primary" 
              :icon="Plus"
              class="add-assessment-btn"
              block
              dashed
            >
              添加评估安排
            </el-button>
          </div>
        </div>

        <!-- AI智能建议 -->
        <div class="section">
          <h4 class="section-title">
            AI智能建议
            <el-button 
              @click="generateAssessmentSuggestions"
              type="primary"
              size="small"
              :loading="generatingSuggestions"
            >
              <el-icon><MagicStick /></el-icon>
              智能推荐
            </el-button>
          </h4>
          
          <div v-if="assessmentSuggestions.length > 0" class="suggestions-list">
            <div 
              v-for="suggestion in assessmentSuggestions"
              :key="suggestion.id"
              class="suggestion-card"
            >
              <div class="suggestion-header">
                <el-tag size="small" :type="suggestion.priority === 'high' ? 'danger' : 'info'">
                  {{ suggestion.category }}
                </el-tag>
                <el-button 
                  @click="applySuggestion(suggestion)"
                  type="primary"
                  link
                  size="small"
                >
                  采纳建议
                </el-button>
              </div>
              <div class="suggestion-content">
                <div class="suggestion-title">{{ suggestion.title }}</div>
                <div class="suggestion-desc">{{ suggestion.description }}</div>
              </div>
            </div>
          </div>
          
          <div v-else class="no-suggestions">
            <p>点击"智能推荐"获取AI评估建议</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 创建量规对话框 -->
    <el-dialog 
      v-model="showRubricDialog"
      title="创建评估量规"
      width="800px"
      :before-close="handleRubricDialogClose"
    >
      <el-form :model="newRubric" label-width="120px">
        <el-form-item label="量规标题" required>
          <el-input v-model="newRubric.title" placeholder="输入量规名称..." />
        </el-form-item>
        
        <el-form-item label="量规描述">
          <el-input 
            v-model="newRubric.description"
            type="textarea"
            :rows="2"
            placeholder="描述量规的用途和适用场景..."
          />
        </el-form-item>
        
        <el-form-item label="评分等级数">
          <el-select v-model="newRubric.scaleLevels" @change="updateScaleLevels">
            <el-option label="3级评分" :value="3" />
            <el-option label="4级评分" :value="4" />
            <el-option label="5级评分" :value="5" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="等级标签">
          <div class="scale-labels">
            <el-input 
              v-for="(label, index) in newRubric.scaleLabels"
              :key="index"
              v-model="newRubric.scaleLabels[index]"
              :placeholder="`等级${index + 1}`"
              size="small"
              style="width: 120px; margin-right: 8px"
            />
          </div>
        </el-form-item>
        
        <el-form-item label="评估标准">
          <div class="criteria-editor">
            <div 
              v-for="(criterion, cIndex) in newRubric.criteria"
              :key="criterion.tempId"
              class="criterion-editor"
            >
              <div class="criterion-header">
                <el-input 
                  v-model="criterion.name"
                  placeholder="标准名称"
                  style="flex: 1; margin-right: 8px"
                />
                <el-button 
                  @click="removeCriterion(cIndex)"
                  type="danger"
                  link
                  size="small"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
              </div>
              
              <el-input 
                v-model="criterion.description"
                type="textarea"
                :rows="1"
                placeholder="标准描述"
                class="criterion-desc"
              />
              
              <div class="levels-editor">
                <div 
                  v-for="(level, lIndex) in criterion.levels"
                  :key="lIndex"
                  class="level-editor"
                >
                  <div class="level-header">
                    <span class="level-label">{{ newRubric.scaleLabels[lIndex] }}</span>
                    <span class="level-score">{{ level.score }}分</span>
                  </div>
                  <el-input 
                    v-model="level.description"
                    type="textarea"
                    :rows="1"
                    :placeholder="`描述${newRubric.scaleLabels[lIndex]}水平的表现...`"
                  />
                </div>
              </div>
            </div>
            
            <el-button 
              @click="addCriterion"
              type="primary"
              :icon="Plus"
              class="add-criterion-btn"
              block
              dashed
            >
              添加评估标准
            </el-button>
          </div>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showRubricDialog = false">取消</el-button>
        <el-button type="primary" @click="createRubric">创建量规</el-button>
      </template>
    </el-dialog>

    <!-- 添加评估安排对话框 -->
    <el-dialog 
      v-model="showAssessmentDialog"
      title="添加评估安排"
      width="600px"
    >
      <el-form :model="newAssessment" label-width="120px">
        <el-form-item label="评估名称" required>
          <el-input v-model="newAssessment.title" placeholder="输入评估名称..." />
        </el-form-item>
        
        <el-form-item label="评估类型" required>
          <el-select v-model="newAssessment.type" style="width: 100%">
            <el-option 
              v-for="(type, key) in selectedAssessmentTypes"
              :key="key"
              :label="type.name"
              :value="key"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="所属阶段">
          <el-select v-model="newAssessment.phase" style="width: 100%">
            <el-option 
              v-for="(phase, index) in (phases || [])"
              :key="phase.id"
              :label="phase.name || `阶段${index + 1}`"
              :value="phase.name || `阶段${index + 1}`"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="截止时间">
          <el-date-picker 
            v-model="newAssessment.dueDate"
            type="datetime"
            placeholder="选择截止时间"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="评估描述">
          <el-input 
            v-model="newAssessment.description"
            type="textarea"
            :rows="3"
            placeholder="描述评估的具体要求和内容..."
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showAssessmentDialog = false">取消</el-button>
        <el-button type="primary" @click="addAssessment">添加评估</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch } from 'vue'
import { QuestionFilled, Delete, Plus, Check, MagicStick } from '@element-plus/icons-vue'
import type { AssessmentPlan, Assessment, Rubric, ProjectPhase } from '@/types'

// Props和Emits
const modelValue = defineModel<AssessmentPlan>()
const props = defineProps<{
  phases?: ProjectPhase[]
  objectives?: any[]
}>()

const emit = defineEmits<{
  validate: [valid: boolean]
}>()

// 响应式数据
const selectedTypes = ref<string[]>(['formative', 'summative'])
const rubrics = ref<Rubric[]>([])
const assessmentSchedule = ref<(Assessment & { phase: string })[]>([])
const showRubricDialog = ref(false)
const showAssessmentDialog = ref(false)
const generatingSuggestions = ref(false)
const assessmentSuggestions = ref<any[]>([])

// 评估类型定义
const assessmentTypes = reactive({
  formative: {
    name: '过程性评估',
    description: '持续跟踪学习进度',
    icon: '📊',
    weight: 30,
    frequency: 'activity'
  },
  summative: {
    name: '终结性评估',
    description: '阶段性成果评价',
    icon: '🎯',
    weight: 40,
    frequency: 'phase'
  },
  peer: {
    name: '同伴评估',
    description: '学生相互评价',
    icon: '👥',
    weight: 15,
    frequency: 'weekly'
  },
  self: {
    name: '自我评估',
    description: '学生自我反思',
    icon: '🔄',
    weight: 15,
    frequency: 'phase'
  }
})

// 新量规表单
const newRubric = reactive({
  title: '',
  description: '',
  scaleLevels: 4,
  scaleLabels: ['优秀', '良好', '合格', '待改进'],
  criteria: [] as any[]
})

// 新评估表单
const newAssessment = reactive({
  title: '',
  type: 'formative',
  phase: '',
  dueDate: null,
  description: ''
})

// 计算属性
const selectedAssessmentTypes = computed(() => {
  const result: Record<string, any> = {}
  selectedTypes.value.forEach(type => {
    result[type] = assessmentTypes[type as keyof typeof assessmentTypes]
  })
  return result
})

const totalWeight = computed(() => {
  return selectedTypes.value.reduce((sum, type) => {
    return sum + assessmentTypes[type as keyof typeof assessmentTypes].weight
  }, 0)
})

const isValid = computed(() => {
  return selectedTypes.value.length > 0 &&
         totalWeight.value === 100 &&
         rubrics.value.length > 0 &&
         assessmentSchedule.value.length > 0
})

// 方法
const toggleAssessmentType = (typeKey: string) => {
  const index = selectedTypes.value.indexOf(typeKey)
  if (index > -1) {
    if (selectedTypes.value.length > 1) {
      selectedTypes.value.splice(index, 1)
    }
  } else {
    selectedTypes.value.push(typeKey)
  }
  updateWeights()
  validateStep()
}

const updateWeights = () => {
  // 确保权重总和为100%
  const total = totalWeight.value
  if (total !== 100 && selectedTypes.value.length > 0) {
    const adjustment = (100 - total) / selectedTypes.value.length
    selectedTypes.value.forEach(type => {
      const typeObj = assessmentTypes[type as keyof typeof assessmentTypes]
      typeObj.weight = Math.max(5, Math.min(60, typeObj.weight + adjustment))
    })
  }
}

const updateFrequency = (typeKey: string, frequency: string) => {
  const typeObj = assessmentTypes[typeKey as keyof typeof assessmentTypes]
  if (typeObj) {
    typeObj.frequency = frequency
    console.log(`更新 ${typeKey} 的评估频次为: ${frequency}`)
    validateStep()
  }
}

const handleWeightChange = () => {
  // 权重变化时触发验证
  validateStep()
}

const getTypeColor = (typeKey: string) => {
  const colors = {
    formative: '#1890ff',
    summative: '#52c41a',
    peer: '#fa8c16', 
    self: '#722ed1'
  }
  return colors[typeKey as keyof typeof colors] || '#666'
}

const getTypeTagColor = (typeKey: string) => {
  const colors = {
    formative: '',
    summative: 'success',
    peer: 'warning',
    self: 'info'
  }
  return colors[typeKey as keyof typeof colors] || ''
}

const getLevelColor = (level: number, maxLevel: number) => {
  const ratio = level / maxLevel
  const hue = ratio * 120 // 从红色(0)到绿色(120)
  return `hsl(${hue}, 70%, 50%)`
}

const updateScaleLevels = () => {
  const levels = newRubric.scaleLevels
  const defaultLabels = {
    3: ['优秀', '合格', '待改进'],
    4: ['优秀', '良好', '合格', '待改进'],
    5: ['卓越', '优秀', '良好', '合格', '待改进']
  }
  
  newRubric.scaleLabels = defaultLabels[levels as keyof typeof defaultLabels] || []
  
  // 更新所有标准的等级
  newRubric.criteria.forEach(criterion => {
    criterion.levels = Array.from({ length: levels }, (_, index) => ({
      level: index + 1,
      name: newRubric.scaleLabels[index],
      description: '',
      indicators: [],
      score: (levels - index) * 20 // 根据等级计算分数
    }))
  })
}

const addCriterion = () => {
  const criterion = {
    tempId: Date.now(),
    name: '',
    description: '',
    levels: Array.from({ length: newRubric.scaleLevels }, (_, index) => ({
      level: index + 1,
      name: newRubric.scaleLabels[index],
      description: '',
      indicators: [],
      score: (newRubric.scaleLevels - index) * 20
    })),
    weight: 100 / (newRubric.criteria.length + 1)
  }
  
  newRubric.criteria.push(criterion)
}

const removeCriterion = (index: number) => {
  newRubric.criteria.splice(index, 1)
}

const createRubric = () => {
  if (!newRubric.title.trim() || newRubric.criteria.length === 0) return
  
  const rubric: Rubric = {
    id: `rubric-${Date.now()}`,
    title: newRubric.title,
    description: newRubric.description,
    criteria: newRubric.criteria.map(c => ({
      id: `criterion-${c.tempId}`,
      name: c.name,
      description: c.description,
      levels: c.levels,
      weight: c.weight
    })),
    scaleLevels: newRubric.scaleLevels,
    scaleLabels: [...newRubric.scaleLabels],
    applicableActivities: [],
    autoGenerated: false
  }
  
  rubrics.value.push(rubric)
  resetRubricForm()
  showRubricDialog.value = false
  validateStep()
}

const resetRubricForm = () => {
  Object.assign(newRubric, {
    title: '',
    description: '',
    scaleLevels: 4,
    scaleLabels: ['优秀', '良好', '合格', '待改进'],
    criteria: []
  })
}

const removeRubric = (index: number) => {
  rubrics.value.splice(index, 1)
  validateStep()
}

const editRubric = (index: number) => {
  // 编辑量规逻辑
  console.log('编辑量规', index)
}

const previewRubric = (rubric: Rubric) => {
  // 预览量规逻辑
  console.log('预览量规', rubric)
}

const addAssessment = () => {
  if (!newAssessment.title.trim() || !newAssessment.type) return
  
  const assessment: Assessment & { phase: string } = {
    id: `assessment-${Date.now()}`,
    title: newAssessment.title,
    type: newAssessment.type as any,
    format: 'rubric',
    description: newAssessment.description,
    criteria: [],
    weight: assessmentTypes[newAssessment.type as keyof typeof assessmentTypes].weight,
    dueDate: newAssessment.dueDate ? new Date(newAssessment.dueDate).toISOString() : undefined,
    instructions: [],
    phase: newAssessment.phase
  }
  
  assessmentSchedule.value.push(assessment)
  resetAssessmentForm()
  showAssessmentDialog.value = false
  validateStep()
}

const resetAssessmentForm = () => {
  Object.assign(newAssessment, {
    title: '',
    type: 'formative',
    phase: '',
    dueDate: null,
    description: ''
  })
}

const removeAssessment = (index: number) => {
  assessmentSchedule.value.splice(index, 1)
  validateStep()
}

const formatDate = (dateString: string | undefined) => {
  if (!dateString) return '待定'
  return new Date(dateString).toLocaleDateString('zh-CN')
}

const generateAssessmentSuggestions = async () => {
  generatingSuggestions.value = true
  
  try {
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    // 根据当前已选择的评估类型动态生成建议
    const suggestions = []
    
    // 如果没有选择同伴评估，建议添加
    if (!selectedTypes.value.includes('peer')) {
      suggestions.push({
        id: 'add-peer',
        title: '增加同伴评估',
        description: '添加同伴互评环节，培养学生批判性思维和评价能力',
        category: '评估类型',
        priority: 'high',
        action: 'add_type',
        typeKey: 'peer'
      })
    }
    
    // 如果没有选择自我评估，建议添加
    if (!selectedTypes.value.includes('self')) {
      suggestions.push({
        id: 'add-self',
        title: '增加自我评估',
        description: '添加学生自我反思评估，提高学习自主性和元认知能力',
        category: '评估类型',
        priority: 'high',
        action: 'add_type',
        typeKey: 'self'
      })
    }
    
    // 频率优化建议
    if (selectedTypes.value.includes('formative')) {
      suggestions.push({
        id: 'optimize-formative',
        title: '优化过程性评估频次',
        description: '建议将过程性评估频次设置为"每活动"，及时掌握学习进度',
        category: '频次优化',
        priority: 'medium',
        action: 'set_frequency',
        typeKey: 'formative',
        frequency: 'activity'
      })
    }
    
    // 权重分配建议
    if (totalWeight.value !== 100) {
      suggestions.push({
        id: 'balance-weights',
        title: '自动平衡权重分配',
        description: '当前权重总和不是100%，点击可自动调整各评估类型权重至平衡状态',
        category: '权重优化',
        priority: 'high',
        action: 'balance_weights'
      })
    }
    
    // 通用建议
    suggestions.push({
      id: 'portfolio',
      title: '创建学习档案评估',
      description: '建议创建学生学习档案，记录整个项目过程中的学习轨迹和成长变化',
      category: '过程记录',
      priority: 'medium',
      action: 'add_portfolio'
    })
    
    assessmentSuggestions.value = suggestions
  } catch (error) {
    console.error('生成建议失败:', error)
  } finally {
    generatingSuggestions.value = false
  }
}

const applySuggestion = (suggestion: any) => {
  console.log('应用建议:', suggestion)
  
  // 根据建议类型执行不同的操作
  switch (suggestion.action) {
    case 'add_type':
      // 添加评估类型
      if (suggestion.typeKey && !selectedTypes.value.includes(suggestion.typeKey)) {
        selectedTypes.value.push(suggestion.typeKey)
        updateWeights()
      }
      break
      
    case 'set_frequency':
      // 设置评估频率
      if (suggestion.typeKey && suggestion.frequency) {
        const typeObj = assessmentTypes[suggestion.typeKey as keyof typeof assessmentTypes]
        if (typeObj) {
          typeObj.frequency = suggestion.frequency
        }
      }
      break
      
    case 'balance_weights':
      // 自动平衡权重
      const evenWeight = Math.floor(100 / selectedTypes.value.length)
      const remainder = 100 - (evenWeight * selectedTypes.value.length)
      
      selectedTypes.value.forEach((type, index) => {
        const typeObj = assessmentTypes[type as keyof typeof assessmentTypes]
        typeObj.weight = evenWeight + (index < remainder ? 1 : 0)
      })
      break
      
    case 'add_portfolio':
      // 添加学习档案评估
      const portfolioAssessment = {
        id: `assessment-portfolio-${Date.now()}`,
        title: '学习档案评估',
        type: 'formative',
        format: 'portfolio',
        description: '收集和评估学生整个项目过程中的学习成果和反思材料',
        criteria: [],
        weight: 10,
        dueDate: undefined,
        instructions: [
          '定期更新学习档案',
          '包含反思和自评内容',
          '展示学习过程和成长轨迹'
        ],
        phase: '全程'
      }
      assessmentSchedule.value.push(portfolioAssessment as any)
      break
      
    default:
      console.log('未知的建议操作类型:', suggestion.action)
  }
  
  // 移除已应用的建议
  const index = assessmentSuggestions.value.findIndex(s => s.id === suggestion.id)
  if (index > -1) {
    assessmentSuggestions.value.splice(index, 1)
  }
  
  // 触发验证
  validateStep()
}

const handleRubricDialogClose = (done: () => void) => {
  resetRubricForm()
  done()
}

const validateStep = () => {
  emit('validate', isValid.value)
}

// 监听变化
watch(() => [selectedTypes.value, rubrics.value, assessmentSchedule.value], () => {
  // 更新模型值
  const assessmentPlan: AssessmentPlan = {
    formativeAssessments: assessmentSchedule.value.filter(a => a.type === 'formative'),
    summativeAssessments: assessmentSchedule.value.filter(a => a.type === 'summative'),
    peerAssessments: assessmentSchedule.value.filter(a => a.type === 'peer'),
    selfReflections: assessmentSchedule.value.filter(a => a.type === 'self'),
    portfolioRequirements: [], // 可以后续扩展
    gradingPolicy: {
      weightDistribution: Object.fromEntries(
        selectedTypes.value.map(type => [
          type, 
          assessmentTypes[type as keyof typeof assessmentTypes].weight
        ])
      ),
      passingGrade: 60,
      extraCreditAllowed: true,
      lateSubmissionPolicy: '扣分制',
      revisionPolicy: '允许修订'
    }
  }
  
  modelValue.value = assessmentPlan
  validateStep()
}, { deep: true })

watch(isValid, (valid) => {
  emit('validate', valid)
}, { immediate: true })

// 初始化
if (newRubric.criteria.length === 0) {
  addCriterion() // 默认添加一个标准
}
</script>

<style scoped>
.assessment-setup-step {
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

.assessment-types {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.assessment-type-card {
  border: 2px solid #f0f0f0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.assessment-type-card:hover {
  border-color: var(--el-color-primary);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.1);
}

.assessment-type-card.active {
  border-color: var(--el-color-primary);
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05), rgba(118, 75, 162, 0.05));
}

.type-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  position: relative;
}

.type-icon {
  font-size: 24px;
}

.type-info {
  flex: 1;
}

.type-name {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.type-desc {
  color: #666;
  font-size: 14px;
}

.type-check {
  position: absolute;
  top: 8px;
  right: 8px;
}

.type-config {
  padding: 16px;
  border-top: 1px solid #f0f0f0;
  background: #fafafa;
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

.weight-value {
  font-size: 14px;
  color: #333;
  font-weight: 600;
  min-width: 35px;
}

.weight-distribution {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.weight-chart {
  display: flex;
  height: 12px;
  border-radius: 6px;
  overflow: hidden;
  margin-bottom: 16px;
  border: 1px solid #e8e8e8;
}

.weight-segment {
  height: 100%;
  transition: all 0.3s ease;
}

.weight-summary {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.total-weight {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
}

.weight-warning {
  color: #f56c6c;
}

.weight-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.weight-detail {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}

.detail-color {
  width: 12px;
  height: 12px;
  border-radius: 50%;
}

.detail-name {
  flex: 1;
  color: #666;
}

.detail-weight {
  font-weight: 600;
  color: #333;
}

.rubrics-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-height: 400px;
  overflow-y: auto;
}

.rubric-card {
  padding: 20px;
  border: 1px solid #e8e8e8;
  border-radius: 12px;
  background: #fafafa;
  transition: all 0.3s ease;
}

.rubric-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.rubric-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.rubric-info {
  flex: 1;
}

.rubric-title {
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.rubric-meta {
  display: flex;
  gap: 8px;
}

.rubric-preview {
  margin-bottom: 16px;
}

.criteria-preview {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.criterion-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: white;
  border-radius: 6px;
  font-size: 14px;
}

.criterion-name {
  color: #333;
}

.criterion-levels {
  display: flex;
  gap: 4px;
}

.level-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.more-criteria {
  text-align: center;
  color: #999;
  font-size: 12px;
  font-style: italic;
}

.rubric-actions {
  display: flex;
  gap: 16px;
}

.no-rubrics {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 200px;
}

.assessment-timeline {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-height: 400px;
  overflow-y: auto;
}

.timeline-item {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  position: relative;
}

.timeline-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
  margin-top: 4px;
}

.timeline-content {
  flex: 1;
}

.timeline-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.assessment-name {
  font-weight: 600;
  color: #333;
}

.timeline-meta {
  display: flex;
  gap: 16px;
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.timeline-desc {
  color: #666;
  font-size: 14px;
  line-height: 1.4;
}

.add-assessment-btn {
  height: 50px;
  border: 2px dashed #d9d9d9;
  background: transparent;
  color: #666;
  font-weight: 500;
}

.add-assessment-btn:hover {
  border-color: var(--el-color-primary);
  color: var(--el-color-primary);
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

.no-suggestions {
  text-align: center;
  color: #666;
  padding: 20px;
}

/* 量规编辑器样式 */
.scale-labels {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.criteria-editor {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.criterion-editor {
  padding: 16px;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  background: #f8f9fa;
}

.criterion-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.criterion-desc {
  margin-bottom: 12px;
}

.levels-editor {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.level-editor {
  padding: 12px;
  background: white;
  border-radius: 6px;
  border: 1px solid #e8e8e8;
}

.level-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.level-label {
  font-weight: 600;
  color: #333;
}

.level-score {
  font-size: 12px;
  color: #666;
}

.add-criterion-btn {
  height: 50px;
  border: 2px dashed #d9d9d9;
  background: transparent;
  color: #666;
  font-weight: 500;
}

.add-criterion-btn:hover {
  border-color: var(--el-color-primary);
  color: var(--el-color-primary);
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .step-layout {
    grid-template-columns: 1fr;
    gap: 24px;
  }
}

@media (max-width: 768px) {
  .levels-editor {
    grid-template-columns: 1fr;
  }
  
  .config-item {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .timeline-meta {
    flex-direction: column;
    gap: 4px;
  }
}
</style>