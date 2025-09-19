<template>
  <div class="objective-mapping-step">
    <div class="step-layout">
      <!-- 左侧：学习目标定义 -->
      <div class="left-panel">
        <div class="section">
          <h4 class="section-title">
            学习目标定义
            <el-tooltip content="设定清晰可衡量的学习目标" placement="top">
              <el-icon><QuestionFilled /></el-icon>
            </el-tooltip>
          </h4>
          
          <div class="objectives-list">
            <div 
              v-for="(objective, index) in learningObjectives" 
              :key="objective.id"
              class="objective-card"
            >
              <div class="objective-header">
                <el-tag :type="getObjectiveTypeColor(objective.type)" size="small">
                  {{ getObjectiveTypeLabel(objective.type) }}
                </el-tag>
                <el-button 
                  @click="removeObjective(index)"
                  type="danger"
                  link
                  size="small"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
              </div>
              
              <div class="objective-content">
                <el-input 
                  v-model="objective.description"
                  type="textarea"
                  :rows="2"
                  placeholder="描述具体的学习目标..."
                  @input="validateObjective(objective)"
                />
                
                <div class="objective-meta">
                  <div class="meta-row">
                    <label>权重:</label>
                    <el-slider 
                      v-model="objective.weight"
                      :min="10"
                      :max="50"
                      :step="5"
                      show-tooltip
                      style="width: 120px"
                      @change="updateWeights"
                    />
                    <span class="weight-value">{{ objective.weight }}%</span>
                  </div>
                  
                  <div class="meta-flags">
                    <el-checkbox v-model="objective.measurable" size="small">
                      可衡量
                    </el-checkbox>
                    <el-checkbox v-model="objective.timeBound" size="small">
                      有时限
                    </el-checkbox>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 添加新目标按钮 -->
            <el-button 
              @click="showObjectiveDialog = true"
              type="primary" 
              :icon="Plus"
              class="add-objective-btn"
              block
              dashed
            >
              添加学习目标
            </el-button>
          </div>
        </div>

        <!-- 权重分配检查 -->
        <div class="section">
          <h4 class="section-title">权重分配检查</h4>
          <div class="weight-summary">
            <el-progress 
              :percentage="totalWeight" 
              :color="getWeightColor(totalWeight)"
              :stroke-width="8"
            />
            <div class="weight-info">
              <span>总权重: {{ totalWeight }}%</span>
              <span v-if="totalWeight !== 100" class="weight-warning">
                {{ totalWeight > 100 ? '超出' : '不足' }} {{ Math.abs(100 - totalWeight) }}%
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：标准映射和能力框架 -->
      <div class="right-panel">
        <div class="section">
          <h4 class="section-title">课程标准映射</h4>
          <div class="standards-mapping">
            <div class="subject-standards">
              <div v-for="subject in availableSubjects" :key="subject.code" class="subject-group">
                <h5 class="subject-title">{{ subject.name }}</h5>
                <div class="standards-list">
                  <el-checkbox-group v-model="selectedStandards[subject.code]">
                    <el-checkbox 
                      v-for="standard in subject.standards" 
                      :key="standard.id"
                      :label="standard.id"
                      class="standard-item"
                    >
                      <div class="standard-content">
                        <div class="standard-code">{{ standard.code }}</div>
                        <div class="standard-desc">{{ standard.description }}</div>
                      </div>
                    </el-checkbox>
                  </el-checkbox-group>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="section">
          <h4 class="section-title">核心素养框架</h4>
          <div class="competency-framework">
            <div class="competency-categories">
              <div 
                v-for="category in coreCompetencies" 
                :key="category.id"
                class="competency-category"
              >
                <div class="category-header">
                  <div class="category-icon">{{ category.icon }}</div>
                  <div class="category-title">{{ category.name }}</div>
                </div>
                
                <div class="competency-items">
                  <el-tag 
                    v-for="competency in category.competencies"
                    :key="competency.id"
                    :class="{ active: selectedCompetencies.includes(competency.id) }"
                    @click="toggleCompetency(competency.id)"
                    class="competency-tag"
                    size="small"
                  >
                    {{ competency.name }}
                  </el-tag>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- AI智能分析 -->
        <div class="section">
          <h4 class="section-title">
            AI智能分析
            <el-button 
              @click="analyzeObjectives"
              type="primary"
              size="small"
              :loading="analyzing"
            >
              <el-icon><MagicStick /></el-icon>
              分析目标
            </el-button>
          </h4>
          
          <div v-if="analysisResult" class="analysis-result">
            <div class="analysis-score">
              <div class="score-header">
                <span>目标质量评分</span>
                <el-progress 
                  type="circle" 
                  :percentage="analysisResult.score"
                  :width="60"
                  :color="getScoreColor(analysisResult.score)"
                />
              </div>
            </div>
            
            <div class="analysis-details">
              <div class="analysis-item">
                <h6>优势</h6>
                <ul>
                  <li v-for="strength in analysisResult.strengths" :key="strength">
                    {{ strength }}
                  </li>
                </ul>
              </div>
              
              <div class="analysis-item">
                <h6>改进建议</h6>
                <ul>
                  <li v-for="suggestion in analysisResult.suggestions" :key="suggestion">
                    {{ suggestion }}
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 添加目标对话框 -->
    <el-dialog 
      v-model="showObjectiveDialog"
      title="添加学习目标"
      width="600px"
      :before-close="handleDialogClose"
    >
      <el-form :model="newObjective" label-width="100px">
        <el-form-item label="目标类型" required>
          <el-select v-model="newObjective.type" placeholder="选择目标类型" style="width: 100%">
            <el-option label="知识掌握" value="knowledge" />
            <el-option label="技能发展" value="skill" />
            <el-option label="核心素养" value="competency" />
            <el-option label="态度培养" value="attitude" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="目标描述" required>
          <el-input 
            v-model="newObjective.description"
            type="textarea"
            :rows="3"
            placeholder="详细描述学习目标的具体内容..."
          />
        </el-form-item>
        
        <el-form-item label="权重比例">
          <el-slider 
            v-model="newObjective.weight"
            :min="10"
            :max="50"
            :step="5"
            show-tooltip
          />
        </el-form-item>
        
        <el-form-item>
          <el-checkbox v-model="newObjective.measurable">可衡量的</el-checkbox>
          <el-checkbox v-model="newObjective.timeBound">有明确时限</el-checkbox>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showObjectiveDialog = false">取消</el-button>
        <el-button type="primary" @click="addObjective">确定添加</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch } from 'vue'
import { QuestionFilled, Delete, Plus, MagicStick } from '@element-plus/icons-vue'
import type { LearningObjective } from '@/types'

// Props和Emits
const modelValue = defineModel<LearningObjective[]>()
const props = defineProps<{
  context?: any
}>()

const emit = defineEmits<{
  validate: [valid: boolean]
}>()

// 响应式数据
const learningObjectives = ref<LearningObjective[]>([])
const selectedStandards = ref<Record<string, string[]>>({})
const selectedCompetencies = ref<string[]>([])
const showObjectiveDialog = ref(false)
const analyzing = ref(false)
const analysisResult = ref<any>(null)

// 新目标表单
const newObjective = reactive({
  type: 'knowledge' as const,
  description: '',
  weight: 20,
  measurable: true,
  timeBound: true
})

// 可选学科标准
const availableSubjects = [
  {
    code: 'math',
    name: '数学',
    standards: [
      { id: 'math-01', code: 'M1.1', description: '数与代数基础运算能力' },
      { id: 'math-02', code: 'M1.2', description: '几何图形识别与推理能力' },
      { id: 'math-03', code: 'M1.3', description: '统计与概率基础理解' }
    ]
  },
  {
    code: 'science',
    name: '科学',
    standards: [
      { id: 'sci-01', code: 'S1.1', description: '科学观察与实验能力' },
      { id: 'sci-02', code: 'S1.2', description: '科学假设与推理能力' },
      { id: 'sci-03', code: 'S1.3', description: '科学交流与表达能力' }
    ]
  },
  {
    code: 'language',
    name: '语文',
    standards: [
      { id: 'lang-01', code: 'L1.1', description: '阅读理解与分析能力' },
      { id: 'lang-02', code: 'L1.2', description: '语言表达与写作能力' },
      { id: 'lang-03', code: 'L1.3', description: '文学鉴赏与批判思维' }
    ]
  }
]

// 核心素养框架
const coreCompetencies = [
  {
    id: 'thinking',
    name: '思维能力',
    icon: '🧠',
    competencies: [
      { id: 'critical-thinking', name: '批判性思维' },
      { id: 'creative-thinking', name: '创新思维' },
      { id: 'logical-thinking', name: '逻辑思维' }
    ]
  },
  {
    id: 'communication',
    name: '交流合作',
    icon: '🤝',
    competencies: [
      { id: 'communication', name: '有效沟通' },
      { id: 'collaboration', name: '团队合作' },
      { id: 'leadership', name: '领导力' }
    ]
  },
  {
    id: 'learning',
    name: '学习能力',
    icon: '📚',
    competencies: [
      { id: 'self-learning', name: '自主学习' },
      { id: 'problem-solving', name: '问题解决' },
      { id: 'information-literacy', name: '信息素养' }
    ]
  }
]

// 计算属性
const totalWeight = computed(() => {
  return learningObjectives.value.reduce((sum, obj) => sum + obj.weight, 0)
})

const isValid = computed(() => {
  return learningObjectives.value.length >= 1 &&
         learningObjectives.value.every(obj => 
           obj.description.trim().length >= 10
         )
})

// 方法
const getObjectiveTypeLabel = (type: string) => {
  const labels = {
    knowledge: '知识',
    skill: '技能',
    competency: '素养',
    attitude: '态度'
  }
  return labels[type as keyof typeof labels] || type
}

const getObjectiveTypeColor = (type: string) => {
  const colors = {
    knowledge: '',
    skill: 'success',
    competency: 'warning',
    attitude: 'info'
  }
  return colors[type as keyof typeof colors] || ''
}

const getWeightColor = (weight: number) => {
  if (weight < 90) return '#f56c6c'
  if (weight > 110) return '#f56c6c'
  if (weight === 100) return '#67c23a'
  return '#e6a23c'
}

const getScoreColor = (score: number) => {
  if (score >= 80) return '#67c23a'
  if (score >= 60) return '#e6a23c'
  return '#f56c6c'
}

const addObjective = () => {
  if (!newObjective.description.trim()) return
  
  const objective: LearningObjective = {
    id: `obj-${Date.now()}`,
    type: newObjective.type,
    description: newObjective.description,
    curriculumStandards: [],
    coreCompetencies: [],
    assessmentCriteria: [],
    weight: newObjective.weight,
    measurable: newObjective.measurable,
    timeBound: newObjective.timeBound
  }
  
  learningObjectives.value.push(objective)
  resetNewObjective()
  showObjectiveDialog.value = false
  
  // 自动平衡所有目标的权重
  const evenWeight = Math.round(100 / learningObjectives.value.length)
  learningObjectives.value.forEach((obj, index) => {
    obj.weight = index === learningObjectives.value.length - 1 
      ? 100 - (evenWeight * (learningObjectives.value.length - 1))
      : evenWeight
  })
  
  validateStep()
}

const removeObjective = (index: number) => {
  learningObjectives.value.splice(index, 1)
  updateWeights()
  validateStep()
}

const resetNewObjective = () => {
  Object.assign(newObjective, {
    type: 'knowledge' as const,
    description: '',
    weight: 20,
    measurable: true,
    timeBound: true
  })
}

const updateWeights = () => {
  // 自动调整权重以确保总和为100%
  const total = totalWeight.value
  if (Math.abs(total - 100) > 5 && learningObjectives.value.length > 0) {
    const adjustment = (100 - total) / learningObjectives.value.length
    learningObjectives.value.forEach(obj => {
      obj.weight = Math.max(5, Math.min(50, Math.round(obj.weight + adjustment)))
    })
  }
  validateStep()
}

const validateObjective = (objective: LearningObjective) => {
  // 验证单个学习目标
  const isValid = objective.description.trim().length >= 10
  validateStep()
}

const toggleCompetency = (competencyId: string) => {
  const index = selectedCompetencies.value.indexOf(competencyId)
  if (index > -1) {
    selectedCompetencies.value.splice(index, 1)
  } else {
    selectedCompetencies.value.push(competencyId)
  }
}

const analyzeObjectives = async () => {
  if (learningObjectives.value.length === 0) return
  
  analyzing.value = true
  
  try {
    // 模拟AI分析
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    analysisResult.value = {
      score: Math.round(Math.random() * 40 + 60), // 60-100分
      strengths: [
        '学习目标描述清晰具体',
        '涵盖了多个认知层次',
        '权重分配相对合理'
      ],
      suggestions: [
        '建议增加更多可衡量的评估标准',
        '考虑加强跨学科连接',
        '适当提高高阶思维能力目标比重'
      ]
    }
  } catch (error) {
    console.error('分析失败:', error)
  } finally {
    analyzing.value = false
  }
}

const handleDialogClose = (done: () => void) => {
  resetNewObjective()
  done()
}

const validateStep = () => {
  emit('validate', isValid.value)
}

// 监听变化
watch(learningObjectives, (newValue) => {
  modelValue.value = newValue
}, { deep: true })

watch(isValid, (valid) => {
  emit('validate', valid)
}, { immediate: true })

// 初始化
learningObjectives.value = modelValue.value || []
</script>

<style scoped>
.objective-mapping-step {
  padding: 24px;
}

.step-layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 32px;
  min-height: 500px;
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

.objectives-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.objective-card {
  padding: 20px;
  border: 2px solid #f0f0f0;
  border-radius: 12px;
  background: #fafafa;
  transition: all 0.3s ease;
}

.objective-card:hover {
  border-color: var(--el-color-primary);
  background: white;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.1);
}

.objective-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.objective-content {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.objective-meta {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.meta-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.meta-row label {
  font-size: 14px;
  color: #666;
  min-width: 40px;
}

.weight-value {
  font-size: 14px;
  color: #333;
  font-weight: 600;
  min-width: 35px;
}

.meta-flags {
  display: flex;
  gap: 16px;
}

.add-objective-btn {
  height: 50px;
  border: 2px dashed #d9d9d9;
  background: transparent;
  color: #666;
  font-weight: 500;
}

.add-objective-btn:hover {
  border-color: var(--el-color-primary);
  color: var(--el-color-primary);
}

.weight-summary {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.weight-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
  font-size: 14px;
}

.weight-warning {
  color: #f56c6c;
  font-weight: 600;
}

.standards-mapping {
  max-height: 400px;
  overflow-y: auto;
  padding-right: 8px;
}

.subject-group {
  margin-bottom: 24px;
}

.subject-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin: 0 0 12px 0;
  padding: 8px 12px;
  background: #e8f4ff;
  border-radius: 6px;
}

.standards-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.standard-item {
  margin: 0;
  padding: 8px;
  border-radius: 6px;
  transition: background-color 0.2s;
}

.standard-item:hover {
  background: #f5f5f5;
}

.standard-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.standard-code {
  font-size: 12px;
  font-weight: 600;
  color: var(--el-color-primary);
}

.standard-desc {
  font-size: 13px;
  color: #666;
  line-height: 1.4;
}

.competency-framework {
  max-height: 400px;
  overflow-y: auto;
}

.competency-categories {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.competency-category {
  border: 1px solid #e8e8e8;
  border-radius: 12px;
  overflow: hidden;
}

.category-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: #f8f9fa;
  border-bottom: 1px solid #e8e8e8;
}

.category-icon {
  font-size: 18px;
}

.category-title {
  font-weight: 600;
  color: #333;
}

.competency-items {
  padding: 16px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.competency-tag {
  cursor: pointer;
  transition: all 0.2s ease;
}

.competency-tag:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

.competency-tag.active {
  background: var(--el-color-primary);
  color: white;
  border-color: var(--el-color-primary);
}

.analysis-result {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
  border: 1px solid #e8e8e8;
}

.analysis-score {
  margin-bottom: 20px;
}

.score-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.analysis-details {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.analysis-item h6 {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.analysis-item ul {
  margin: 0;
  padding-left: 16px;
}

.analysis-item li {
  font-size: 13px;
  color: #666;
  line-height: 1.4;
  margin-bottom: 4px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .step-layout {
    grid-template-columns: 1fr;
    gap: 24px;
  }
  
  .meta-row {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>