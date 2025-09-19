<template>
  <div class="context-design-step">
    <div class="step-layout">
      <!-- 左侧：项目基础信息 -->
      <div class="left-panel">
        <div class="section">
          <h4 class="section-title">项目基础信息</h4>
          
          <el-form :model="formData" label-width="100px" @input="validateStep">
            <el-form-item label="项目名称" required>
              <el-input 
                v-model="formData.title"
                placeholder="为您的项目起一个吸引人的名称"
                @input="updateTitle"
              />
            </el-form-item>
            
            <el-form-item label="适用年级" required>
              <el-select 
                v-model="formData.targetGrades" 
                multiple 
                placeholder="选择适用年级"
                @change="updateGrades"
              >
                <el-option label="小学一年级" :value="1" />
                <el-option label="小学二年级" :value="2" />
                <el-option label="小学三年级" :value="3" />
                <el-option label="小学四年级" :value="4" />
                <el-option label="小学五年级" :value="5" />
                <el-option label="小学六年级" :value="6" />
                <el-option label="初中一年级" :value="7" />
                <el-option label="初中二年级" :value="8" />
                <el-option label="初中三年级" :value="9" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="项目描述">
              <el-input 
                v-model="formData.description"
                type="textarea"
                :rows="3"
                placeholder="简要描述项目的核心内容和预期成果"
                @input="updateDescription"
              />
            </el-form-item>
          </el-form>
        </div>

        <div class="section">
          <h4 class="section-title">情境选择</h4>
          <div class="context-grid">
            <div 
              v-for="context in availableContexts" 
              :key="context.id"
              class="context-card"
              :class="{ active: selectedContext?.id === context.id }"
              @click="selectContext(context)"
            >
              <div class="context-icon">{{ context.icon }}</div>
              <div class="context-title">{{ context.title }}</div>
              <div class="context-desc">{{ context.description }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：驱动问题设计 -->
      <div class="right-panel">
        <div class="section">
          <h4 class="section-title">
            驱动性问题设计
            <el-tooltip content="一个好的驱动性问题能激发学生的探究欲望" placement="top">
              <el-icon><QuestionFilled /></el-icon>
            </el-tooltip>
          </h4>
          
          <div class="question-editor">
            <div class="editor-header">
              <el-button 
                type="primary" 
                size="small" 
                @click="generateAIDrivingQuestion"
                :loading="generatingQuestion"
                :disabled="!selectedContext || !formData.title"
              >
                <el-icon><MagicStick /></el-icon>
                {{ generatingQuestion ? 'AI生成中...' : 'AI智能生成驱动性问题' }}
              </el-button>
              <el-text type="info" size="small">
                基于项目主题和情境，AI将为您生成多个驱动性问题供选择
              </el-text>
            </div>
            
            <el-input 
              v-model="drivingQuestionText"
              type="textarea"
              :rows="4"
              placeholder="设计一个开放性的、能激发学生思考的问题，或点击上方按钮使用AI生成..."
              @input="updateDrivingQuestion"
            />
            
            <!-- AI生成的问题选项 -->
            <div v-if="aiGeneratedQuestions.length > 0" class="ai-suggestions">
              <h5>🤖 AI推荐的驱动性问题：</h5>
              <div class="question-options">
                <div 
                  v-for="(question, index) in aiGeneratedQuestions" 
                  :key="index"
                  class="question-option"
                  @click="selectAIQuestion(question)"
                >
                  <el-icon><Select /></el-icon>
                  <span>{{ question }}</span>
                </div>
              </div>
            </div>
            
            <!-- 问题质量评估 -->
            <div v-if="questionQuality" class="question-quality">
              <div class="quality-header">
                <span>问题质量评分</span>
                <el-progress 
                  :percentage="questionQuality.score" 
                  :color="getQualityColor(questionQuality.score)"
                />
              </div>
              
              <div class="quality-feedback">
                <div class="characteristics">
                  <div 
                    v-for="char in questionQuality.characteristics" 
                    :key="char.name"
                    class="char-item"
                    :class="{ present: char.present }"
                  >
                    <el-icon v-if="char.present"><Check /></el-icon>
                    <el-icon v-else><Close /></el-icon>
                    <span>{{ char.name }}</span>
                  </div>
                </div>
                
                <div v-if="questionQuality.suggestions.length > 0" class="suggestions">
                  <h5>改进建议：</h5>
                  <ul>
                    <li v-for="suggestion in questionQuality.suggestions" :key="suggestion">
                      {{ suggestion }}
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 学生视角预览 -->
        <div class="section">
          <h4 class="section-title">学生视角预览</h4>
          <div class="student-preview">
            <div class="preview-card">
              <div class="preview-header">
                <el-avatar size="small">学</el-avatar>
                <span>学生看到的项目介绍</span>
              </div>
              <div class="preview-content">
                <h5>{{ formData.title || '项目名称' }}</h5>
                <p class="preview-question">{{ drivingQuestionText || '驱动性问题将在这里显示...' }}</p>
                <p class="preview-desc">{{ formData.description || '项目描述...' }}</p>
                <div class="preview-meta">
                  <el-tag v-if="selectedContext" size="small">{{ selectedContext.title }}</el-tag>
                  <el-tag v-for="grade in formData.targetGrades" :key="grade" size="small" type="info">
                    {{ getGradeLabel(grade) }}
                  </el-tag>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch } from 'vue'
import { QuestionFilled, Check, Close, MagicStick, Select } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import type { ProjectContext, DrivingQuestion } from '@/types'
import { pblAIService } from '@/services/pblAIService'

// Props和Emits
const modelValue = defineModel<ProjectContext>()
const drivingQuestion = defineModel<string>('drivingQuestion')
const projectTitle = defineModel<string>('title')
const projectDescription = defineModel<string>('description')
const targetGrades = defineModel<number[]>('targetGrades')

const emit = defineEmits<{
  validate: [valid: boolean]
}>()

// 响应式数据
const formData = reactive({
  title: '',
  description: '',
  targetGrades: [] as number[]
})

const selectedContext = ref<ProjectContext | null>(null)
const drivingQuestionText = ref('')
const questionQuality = ref<any>(null)

// AI功能相关状态
const generatingQuestion = ref(false)
const aiGeneratedQuestions = ref<string[]>([])

// 可选情境库
const availableContexts: ProjectContext[] = [
  {
    id: 'env-protection',
    title: '环境保护',
    description: '关注本地环境问题，设计解决方案',
    realWorldConnection: '解决真实的环境挑战',
    stakeholders: ['学生', '社区', '环保组织'],
    location: 'local',
    urgency: 'high',
    complexity: 'moderate',
    tags: ['环保', '科学', '社会责任'],
    examples: ['空气质量监测', '垃圾分类推广', '节能减排方案'],
    icon: '🌱'
  },
  {
    id: 'smart-city',
    title: '智慧城市',
    description: '利用科技改善城市生活',
    realWorldConnection: '参与未来城市建设',
    stakeholders: ['市民', '政府', '科技公司'],
    location: 'local',
    urgency: 'medium',
    complexity: 'complex',
    tags: ['科技', '城市规划', '创新'],
    examples: ['智能交通系统', '智慧校园设计', '数字化社区服务'],
    icon: '🏙️'
  },
  {
    id: 'cultural-heritage',
    title: '文化传承',
    description: '保护和传播传统文化',
    realWorldConnection: '维护文化多样性',
    stakeholders: ['文化传承人', '博物馆', '社区'],
    location: 'local',
    urgency: 'medium',
    complexity: 'moderate',
    tags: ['文化', '历史', '传承'],
    examples: ['非遗技艺记录', '历史文物保护', '传统节日庆典'],
    icon: '🏮'
  },
  {
    id: 'health-wellness',
    title: '健康生活',
    description: '促进身心健康的生活方式',
    realWorldConnection: '改善个人和社区健康',
    stakeholders: ['学生', '家庭', '医疗机构'],
    location: 'local',
    urgency: 'medium',
    complexity: 'simple',
    tags: ['健康', '运动', '营养'],
    examples: ['健康饮食推广', '运动习惯养成', '心理健康关怀'],
    icon: '💪'
  }
]

// 计算属性
const isValid = computed(() => {
  return !!(
    formData.title.trim() &&
    formData.targetGrades.length > 0 &&
    selectedContext.value &&
    drivingQuestionText.value.trim() &&
    questionQuality.value?.score >= 60
  )
})

// 方法
const selectContext = (context: ProjectContext) => {
  selectedContext.value = context
  modelValue.value = context
  validateStep()
}

const updateTitle = (value: string) => {
  // 这里可以添加对主组件的通知逻辑
  validateStep()
}

const updateDescription = (value: string) => {
  validateStep()
}

const updateGrades = (grades: number[]) => {
  validateStep()
}

const updateDrivingQuestion = (value: string) => {
  drivingQuestion.value = value
  analyzeQuestionQuality(value)
  validateStep()
}

const analyzeQuestionQuality = (question: string) => {
  if (!question.trim()) {
    questionQuality.value = null
    return
  }

  // 模拟AI质量分析
  const characteristics = [
    { name: '开放性', present: question.includes('如何') || question.includes('怎样'), importance: 0.2 },
    { name: '真实性', present: question.length > 10, importance: 0.2 },
    { name: '复杂性', present: question.includes('和') || question.includes('与'), importance: 0.15 },
    { name: '驱动性', present: question.endsWith('?') || question.includes('问题'), importance: 0.25 },
    { name: '可行性', present: !question.includes('不可能'), importance: 0.2 }
  ]

  const score = Math.round(
    characteristics.reduce((sum, char) => 
      sum + (char.present ? char.importance * 100 : 0), 0
    )
  )

  const suggestions = []
  if (!characteristics[0].present) suggestions.push('尝试使用"如何"、"怎样"等开放性词汇')
  if (!characteristics[3].present) suggestions.push('确保问题以问号结尾')
  if (question.length < 15) suggestions.push('丰富问题的描述，增加具体情境')

  questionQuality.value = {
    score,
    characteristics,
    suggestions
  }
}

const getQualityColor = (score: number) => {
  if (score >= 80) return '#67c23a'
  if (score >= 60) return '#e6a23c'
  return '#f56c6c'
}

const getGradeLabel = (grade: number) => {
  if (grade <= 6) return `小${grade}`
  return `初${grade - 6}`
}

// AI功能方法
const generateAIDrivingQuestion = async () => {
  if (!selectedContext.value || !formData.title) {
    ElMessage.warning('请先填写项目名称并选择情境')
    return
  }

  try {
    generatingQuestion.value = true
    ElMessage.info('🤖 AI正在基于您的项目主题生成驱动性问题...')
    
    // 构建项目设计请求
    const designRequest = {
      theme: formData.title,
      targetGrade: `${Math.min(...formData.targetGrades)}年级`,
      subjects: selectedContext.value.relatedSubjects || ['通用'],
      duration: 4, // 默认4周
      studentCount: 30, // 默认30人
      learningObjectives: [
        `理解${selectedContext.value.title}的核心概念`,
        '培养解决实际问题的能力',
        '提升协作与沟通技能'
      ],
      context: selectedContext.value.description,
      constraints: []
    }

    // 调用AI服务生成项目设计
    const result = await pblAIService.designProject(designRequest)
    
    if (result.success) {
      // 从AI结果中提取驱动性问题和相关建议
      const drivingQuestion = result.projectPlan.drivingQuestion
      
      // 生成多个驱动性问题变体供用户选择
      const questionVariations = [
        drivingQuestion,
        `如何运用${selectedContext.value.title}相关知识解决现实生活中的问题？`,
        `我们能通过什么方式改善${selectedContext.value.title}现状？`,
        `${selectedContext.value.title}对我们的未来会产生什么影响？`
      ]
      
      aiGeneratedQuestions.value = questionVariations
      ElMessage.success(`🎉 AI已生成${questionVariations.length}个驱动性问题供您选择`)
      
    } else {
      ElMessage.error('AI生成失败，请稍后重试')
      // 提供备用问题
      aiGeneratedQuestions.value = [
        `${formData.title}如何影响我们的生活？`,
        `我们可以通过什么方式解决${selectedContext.value.title}中的问题？`,
        `如何让${formData.title}更好地服务社会？`
      ]
    }
    
  } catch (error) {
    console.error('生成AI驱动性问题失败:', error)
    ElMessage.error('AI服务暂时不可用，请手动输入问题或稍后重试')
  } finally {
    generatingQuestion.value = false
  }
}

const selectAIQuestion = (question: string) => {
  drivingQuestionText.value = question
  updateDrivingQuestion(question)
  ElMessage.success('已选择AI推荐的驱动性问题')
}

const validateStep = () => {
  emit('validate', isValid.value)
}

// 数据同步：formData -> modelValue
watch(() => formData.title, (newTitle) => {
  if (projectTitle) {
    projectTitle.value = newTitle
  }
}, { immediate: true })

watch(() => formData.description, (newDescription) => {
  if (projectDescription) {
    projectDescription.value = newDescription
  }
}, { immediate: true })

watch(() => formData.targetGrades, (newGrades) => {
  if (targetGrades) {
    targetGrades.value = [...newGrades]
  }
}, { immediate: true })

// 数据同步：modelValue -> formData
watch(projectTitle, (newTitle) => {
  if (newTitle && newTitle !== formData.title) {
    formData.title = newTitle
  }
}, { immediate: true })

watch(projectDescription, (newDescription) => {
  if (newDescription && newDescription !== formData.description) {
    formData.description = newDescription
  }
}, { immediate: true })

watch(targetGrades, (newGrades) => {
  if (newGrades && JSON.stringify(newGrades) !== JSON.stringify(formData.targetGrades)) {
    formData.targetGrades = [...newGrades]
  }
}, { immediate: true })

// 监听变化
watch(isValid, (valid) => {
  emit('validate', valid)
}, { immediate: true })
</script>

<style scoped>
.context-design-step {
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

.context-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.context-card {
  padding: 20px;
  border: 2px solid #e0e0e0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  text-align: center;
}

.context-card:hover {
  border-color: var(--el-color-primary);
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(102, 126, 234, 0.15);
}

.context-card.active {
  border-color: var(--el-color-primary);
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05), rgba(118, 75, 162, 0.05));
}

.context-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.context-title {
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.context-desc {
  color: #666;
  font-size: 14px;
  line-height: 1.4;
}

.question-editor {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 12px;
}

.question-quality {
  margin-top: 16px;
  padding: 16px;
  background: white;
  border-radius: 8px;
  border: 1px solid #e0e0e0;
}

.quality-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.characteristics {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 16px;
}

.char-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 14px;
  padding: 4px 8px;
  border-radius: 6px;
  background: #f5f5f5;
}

.char-item.present {
  background: #e8f5e8;
  color: #52c41a;
}

.char-item:not(.present) {
  color: #999;
}

.suggestions h5 {
  margin: 0 0 8px 0;
  color: #333;
  font-size: 14px;
}

.suggestions ul {
  margin: 0;
  padding-left: 16px;
}

.suggestions li {
  color: #666;
  font-size: 13px;
  line-height: 1.4;
  margin-bottom: 4px;
}

.student-preview {
  background: #f0f7ff;
  padding: 20px;
  border-radius: 12px;
}

.preview-card {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.preview-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
  color: #666;
  font-size: 14px;
}

.preview-content h5 {
  margin: 0 0 12px 0;
  color: #333;
  font-size: 18px;
  font-weight: 600;
}

.preview-question {
  color: var(--el-color-primary);
  font-weight: 500;
  margin-bottom: 12px;
  font-size: 16px;
  line-height: 1.5;
}

.preview-desc {
  color: #666;
  margin-bottom: 16px;
  line-height: 1.5;
}

.preview-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

/* AI功能样式 */
.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
}

.ai-suggestions {
  margin-top: 16px;
  padding: 16px;
  background: #f0f9ff;
  border-radius: 8px;
  border-left: 4px solid var(--el-color-primary);
}

.ai-suggestions h5 {
  margin: 0 0 12px 0;
  color: var(--el-color-primary);
  font-weight: 600;
}

.question-options {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.question-option {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 12px;
  background: white;
  border: 1px solid #e1e7ef;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.question-option:hover {
  border-color: var(--el-color-primary);
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.1);
}

.question-option .el-icon {
  color: var(--el-color-primary);
  margin-top: 2px;
  flex-shrink: 0;
}

.question-option span {
  flex: 1;
  line-height: 1.5;
  color: #333;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .step-layout {
    grid-template-columns: 1fr;
    gap: 24px;
  }
  
  .context-grid {
    grid-template-columns: 1fr;
  }
}
</style>