<template>
  <div class="project-preview-step">
    <div class="preview-layout">
      <!-- 左侧：项目概览卡片 -->
      <div class="left-panel">
        <div class="section">
          <h4 class="section-title">项目概览</h4>
          
          <div class="project-overview-card">
            <div class="project-header">
              <div class="project-title">{{ projectData.title || '未命名项目' }}</div>
              <div class="project-meta">
                <el-tag v-if="projectData.context" size="small" type="primary">
                  {{ projectData.context.title }}
                </el-tag>
                <el-tag 
                  v-for="grade in projectData.targetGrades || []"
                  :key="grade"
                  size="small"
                  type="info"
                >
                  {{ getGradeLabel(grade) }}
                </el-tag>
              </div>
            </div>
            
            <div class="driving-question">
              <h6>驱动性问题</h6>
              <p>{{ projectData.drivingQuestion || '暂未设定' }}</p>
            </div>
            
            <div class="project-description">
              <h6>项目描述</h6>
              <p>{{ projectData.description || '暂无描述' }}</p>
            </div>
            
            <div class="project-stats">
              <div class="stat-item">
                <div class="stat-value">{{ (projectData.learningObjectives || []).length }}</div>
                <div class="stat-label">学习目标</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ getSubjectCount() }}</div>
                <div class="stat-label">涉及学科</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ getPhaseCount() }}</div>
                <div class="stat-label">项目阶段</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ getTotalDuration() }}</div>
                <div class="stat-label">总时长(天)</div>
              </div>
            </div>
          </div>
        </div>

        <!-- 项目健康度评估 -->
        <div class="section">
          <h4 class="section-title">
            项目质量评估
            <el-button 
              @click="analyzeProjectQuality"
              type="primary"
              size="small"
              :loading="analyzing"
            >
              <el-icon><MagicStick /></el-icon>
              AI评估
            </el-button>
          </h4>
          
          <div v-if="qualityAnalysis" class="quality-assessment">
            <div class="overall-score">
              <el-progress 
                type="dashboard"
                :percentage="qualityAnalysis.overallScore"
                :color="getScoreColor(qualityAnalysis.overallScore)"
                :width="120"
              />
              <div class="score-label">综合质量评分</div>
            </div>
            
            <div class="quality-dimensions">
              <div 
                v-for="dimension in qualityAnalysis.dimensions"
                :key="dimension.name"
                class="dimension-item"
              >
                <div class="dimension-header">
                  <span class="dimension-name">{{ dimension.name }}</span>
                  <span class="dimension-score">{{ dimension.score }}/100</span>
                </div>
                <el-progress 
                  :percentage="dimension.score"
                  :color="getScoreColor(dimension.score)"
                  :stroke-width="6"
                />
                <div class="dimension-feedback">{{ dimension.feedback }}</div>
              </div>
            </div>
          </div>
          
          <div v-else class="no-analysis">
            <p>点击"AI评估"获取项目质量分析</p>
          </div>
        </div>
      </div>

      <!-- 右侧：详细信息展示 -->
      <div class="right-panel">
        <!-- 学科整合预览 -->
        <div class="section">
          <h4 class="section-title">学科整合情况</h4>
          
          <div class="integration-preview">
            <div v-if="hasSubjectIntegration()" class="integration-network">
              <div class="subjects-involved">
                <div 
                  v-for="subject in getInvolvedSubjects()"
                  :key="subject.id"
                  class="subject-node"
                  :class="{ primary: subject.role === 'primary' }"
                >
                  <div class="subject-icon">{{ subject.icon || '📚' }}</div>
                  <div class="subject-name">{{ subject.name }}</div>
                  <el-tag :type="getRoleColor(subject.role)" size="small">
                    {{ getRoleLabel(subject.role) }}
                  </el-tag>
                </div>
              </div>
              
              <div class="integration-metrics">
                <div class="metric-item">
                  <span class="metric-label">整合程度:</span>
                  <el-tag :type="getIntegrationLevelColor()">
                    {{ getIntegrationLevelLabel() }}
                  </el-tag>
                </div>
                <div class="metric-item">
                  <span class="metric-label">知识连接:</span>
                  <span class="metric-value">{{ getConnectionCount() }}个</span>
                </div>
                <div class="metric-item">
                  <span class="metric-label">协作活动:</span>
                  <span class="metric-value">{{ getCollaborativeActivityCount() }}个</span>
                </div>
              </div>
            </div>
            
            <div v-else class="no-integration">
              <el-empty description="暂未配置学科整合" :image-size="80" />
            </div>
          </div>
        </div>

        <!-- 时间线预览 -->
        <div class="section">
          <h4 class="section-title">项目时间线</h4>
          
          <div class="timeline-preview">
            <div v-if="hasPhases()" class="phases-timeline">
              <div 
                v-for="(phase, index) in projectData.phases || []"
                :key="phase.id"
                class="timeline-phase"
              >
                <div class="phase-marker">{{ index + 1 }}</div>
                <div class="phase-content">
                  <div class="phase-header">
                    <span class="phase-name">{{ phase.name }}</span>
                    <span class="phase-duration">{{ phase.duration }}天</span>
                  </div>
                  <div class="phase-description">{{ phase.description || '暂无描述' }}</div>
                  <div class="phase-activities">
                    <el-tag 
                      v-for="activity in phase.activities.slice(0, 3)"
                      :key="activity.id"
                      size="small"
                      type="info"
                      effect="plain"
                    >
                      {{ activity.title || '未命名活动' }}
                    </el-tag>
                    <span v-if="phase.activities.length > 3" class="more-activities">
                      +{{ phase.activities.length - 3 }}个活动...
                    </span>
                  </div>
                </div>
              </div>
            </div>
            
            <div v-else class="no-timeline">
              <el-empty description="暂未规划项目阶段" :image-size="80" />
            </div>
          </div>
        </div>

        <!-- 评估方案预览 -->
        <div class="section">
          <h4 class="section-title">评估方案概览</h4>
          
          <div class="assessment-preview">
            <div v-if="hasAssessmentPlan()" class="assessment-summary">
              <div class="assessment-types">
                <div 
                  v-for="(type, key) in getAssessmentTypes()"
                  :key="key"
                  class="assessment-type"
                >
                  <div class="type-header">
                    <span class="type-name">{{ type.name }}</span>
                    <span class="type-weight">{{ type.weight }}%</span>
                  </div>
                  <div class="type-count">{{ type.count }}个评估</div>
                </div>
              </div>
              
              <div class="rubrics-summary">
                <div class="summary-item">
                  <span class="summary-label">评估量规:</span>
                  <span class="summary-value">{{ getRubricsCount() }}个</span>
                </div>
                <div class="summary-item">
                  <span class="summary-label">评估标准:</span>
                  <span class="summary-value">{{ getCriteriaCount() }}项</span>
                </div>
              </div>
            </div>
            
            <div v-else class="no-assessment">
              <el-empty description="暂未配置评估方案" :image-size="80" />
            </div>
          </div>
        </div>

        <!-- 预期成果展示 -->
        <div class="section">
          <h4 class="section-title">预期学习成果</h4>
          
          <div class="learning-outcomes">
            <div v-if="hasLearningObjectives()" class="objectives-preview">
              <div 
                v-for="(objective, index) in (projectData.learningObjectives || []).slice(0, 5)"
                :key="objective.id"
                class="objective-item"
              >
                <div class="objective-marker">{{ index + 1 }}</div>
                <div class="objective-content">
                  <div class="objective-type">
                    <el-tag :type="getObjectiveTypeColor(objective.type)" size="small">
                      {{ getObjectiveTypeLabel(objective.type) }}
                    </el-tag>
                  </div>
                  <div class="objective-description">{{ objective.description }}</div>
                  <div class="objective-weight">权重: {{ objective.weight }}%</div>
                </div>
              </div>
              
              <div v-if="(projectData.learningObjectives || []).length > 5" class="more-objectives">
                <span>+{{ (projectData.learningObjectives || []).length - 5 }}个目标...</span>
              </div>
            </div>
            
            <div v-else class="no-objectives">
              <el-empty description="暂未设定学习目标" :image-size="80" />
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 创建确认 -->
    <div class="creation-confirmation">
      <div class="confirmation-card">
        <div class="confirmation-header">
          <h5>项目创建确认</h5>
          <p>请仔细检查以上项目设计，确认无误后点击创建按钮</p>
        </div>
        
        <div class="confirmation-checklist">
          <el-checkbox v-model="confirmations.design" size="large">
            确认项目设计内容完整且符合预期
          </el-checkbox>
          <el-checkbox v-model="confirmations.timeline" size="large">
            确认时间安排合理可行
          </el-checkbox>
          <el-checkbox v-model="confirmations.assessment" size="large">
            确认评估方案科学有效
          </el-checkbox>
          <el-checkbox v-model="confirmations.resources" size="large">
            确认所需资源可以获得
          </el-checkbox>
        </div>
        
        <div class="confirmation-actions">
          <el-button size="large" @click="goBack">
            <el-icon><ArrowLeft /></el-icon>
            返回修改
          </el-button>
          
          <el-button 
            type="primary"
            size="large"
            :disabled="!allConfirmed"
            @click="confirmCreation"
          >
            <el-icon><Check /></el-icon>
            确认创建项目
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ArrowLeft, Check, MagicStick } from '@element-plus/icons-vue'
import type { PBLProject } from '@/types'

// Props和Emits
const props = defineProps<{
  projectData: Partial<PBLProject>
}>()

const emit = defineEmits<{
  validate: [valid: boolean]
  back: []
  confirm: []
}>()

// 响应式数据
const analyzing = ref(false)
const qualityAnalysis = ref<any>(null)
const confirmations = reactive({
  design: false,
  timeline: false,
  assessment: false,
  resources: false
})

// 计算属性
const allConfirmed = computed(() => {
  return Object.values(confirmations).every(Boolean)
})

// 方法
const getGradeLabel = (grade: number) => {
  if (grade <= 6) return `小${grade}`
  return `初${grade - 6}`
}

const getSubjectCount = () => {
  const integrations = props.projectData.subjectIntegration || []
  const subjects = new Set<string>()
  integrations.forEach(integration => {
    integration.subjects.forEach(subject => {
      subjects.add(subject.id)
    })
  })
  return subjects.size
}

const getPhaseCount = () => {
  return (props.projectData.phases || []).length
}

const getTotalDuration = () => {
  return (props.projectData.phases || []).reduce((sum, phase) => sum + phase.duration, 0)
}

const hasSubjectIntegration = () => {
  return (props.projectData.subjectIntegration || []).length > 0
}

const getInvolvedSubjects = () => {
  const integrations = props.projectData.subjectIntegration || []
  const subjects: any[] = []
  integrations.forEach(integration => {
    subjects.push(...integration.subjects)
  })
  return subjects
}

const getRoleColor = (role: string) => {
  const colors = {
    primary: 'danger',
    supporting: 'warning',
    extension: 'info'
  }
  return colors[role as keyof typeof colors] || ''
}

const getRoleLabel = (role: string) => {
  const labels = {
    primary: '主学科',
    supporting: '支撑',
    extension: '拓展'
  }
  return labels[role as keyof typeof labels] || role
}

const getIntegrationLevelColor = () => {
  const level = props.projectData.subjectIntegration?.[0]?.integrationLevel
  const colors = {
    surface: 'info',
    moderate: 'warning',
    deep: 'success'
  }
  return colors[level as keyof typeof colors] || 'info'
}

const getIntegrationLevelLabel = () => {
  const level = props.projectData.subjectIntegration?.[0]?.integrationLevel
  const labels = {
    surface: '表层整合',
    moderate: '中度整合',
    deep: '深度整合'
  }
  return labels[level as keyof typeof labels] || '未设定'
}

const getConnectionCount = () => {
  return (props.projectData.subjectIntegration || []).reduce((sum, integration) => {
    return sum + (integration.knowledgeConnections || []).length
  }, 0)
}

const getCollaborativeActivityCount = () => {
  return (props.projectData.subjectIntegration || []).reduce((sum, integration) => {
    return sum + (integration.collaborativeActivities || []).length
  }, 0)
}

const hasPhases = () => {
  return (props.projectData.phases || []).length > 0
}

const hasAssessmentPlan = () => {
  const plan = props.projectData.assessmentPlan
  return plan && (
    plan.formativeAssessments.length > 0 ||
    plan.summativeAssessments.length > 0 ||
    plan.peerAssessments.length > 0 ||
    plan.selfReflections.length > 0
  )
}

const getAssessmentTypes = () => {
  const plan = props.projectData.assessmentPlan
  if (!plan) return {}
  
  return {
    formative: {
      name: '过程性评估',
      count: plan.formativeAssessments.length,
      weight: plan.gradingPolicy.weightDistribution.formative || 0
    },
    summative: {
      name: '终结性评估', 
      count: plan.summativeAssessments.length,
      weight: plan.gradingPolicy.weightDistribution.summative || 0
    },
    peer: {
      name: '同伴评估',
      count: plan.peerAssessments.length,
      weight: plan.gradingPolicy.weightDistribution.peer || 0
    },
    self: {
      name: '自我评估',
      count: plan.selfReflections.length,
      weight: plan.gradingPolicy.weightDistribution.self || 0
    }
  }
}

const getRubricsCount = () => {
  return (props.projectData.rubrics || []).length
}

const getCriteriaCount = () => {
  return (props.projectData.rubrics || []).reduce((sum, rubric) => {
    return sum + rubric.criteria.length
  }, 0)
}

const hasLearningObjectives = () => {
  return (props.projectData.learningObjectives || []).length > 0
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

const getObjectiveTypeLabel = (type: string) => {
  const labels = {
    knowledge: '知识',
    skill: '技能',
    competency: '素养',
    attitude: '态度'
  }
  return labels[type as keyof typeof labels] || type
}

const getScoreColor = (score: number) => {
  if (score >= 80) return '#67c23a'
  if (score >= 60) return '#e6a23c'
  return '#f56c6c'
}

const analyzeProjectQuality = async () => {
  analyzing.value = true
  
  try {
    // 模拟AI分析
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    qualityAnalysis.value = {
      overallScore: Math.round(Math.random() * 30 + 70), // 70-100分
      dimensions: [
        {
          name: '目标设计',
          score: Math.round(Math.random() * 20 + 75),
          feedback: '学习目标清晰具体，与项目主题匹配度较高'
        },
        {
          name: '学科整合',
          score: Math.round(Math.random() * 25 + 70),
          feedback: '跨学科连接合理，整合程度适中'
        },
        {
          name: '活动设计',
          score: Math.round(Math.random() * 20 + 80),
          feedback: '活动类型多样化，符合PBL理念'
        },
        {
          name: '评估体系',
          score: Math.round(Math.random() * 25 + 65),
          feedback: '评估方式相对完善，建议增加过程性评估'
        },
        {
          name: '时间规划',
          score: Math.round(Math.random() * 20 + 75),
          feedback: '时间分配基本合理，可适当调整阶段安排'
        }
      ]
    }
  } catch (error) {
    console.error('质量分析失败:', error)
  } finally {
    analyzing.value = false
  }
}

const goBack = () => {
  emit('back')
}

const confirmCreation = () => {
  emit('confirm')
}

// 自动验证
emit('validate', true) // 预览步骤总是有效的
</script>

<style scoped>
.project-preview-step {
  padding: 24px;
}

.preview-layout {
  display: grid;
  grid-template-columns: 400px 1fr;
  gap: 32px;
  margin-bottom: 32px;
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

.project-overview-card {
  padding: 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  color: white;
}

.project-header {
  margin-bottom: 20px;
}

.project-title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 12px;
}

.project-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.driving-question,
.project-description {
  margin-bottom: 20px;
}

.driving-question h6,
.project-description h6 {
  margin: 0 0 8px 0;
  font-size: 14px;
  opacity: 0.9;
}

.driving-question p,
.project-description p {
  margin: 0;
  line-height: 1.5;
  opacity: 0.95;
}

.project-stats {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.stat-item {
  text-align: center;
  padding: 12px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 12px;
  opacity: 0.8;
}

.quality-assessment {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.overall-score {
  text-align: center;
}

.score-label {
  margin-top: 12px;
  font-size: 14px;
  color: #666;
}

.quality-dimensions {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.dimension-item {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
}

.dimension-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.dimension-name {
  font-weight: 600;
  color: #333;
}

.dimension-score {
  font-size: 14px;
  color: #666;
}

.dimension-feedback {
  margin-top: 8px;
  font-size: 13px;
  color: #666;
  line-height: 1.4;
}

.no-analysis {
  text-align: center;
  padding: 40px 20px;
  color: #666;
}

.integration-preview {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.integration-network {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.subjects-involved {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.subject-node {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: white;
  border-radius: 8px;
  border: 2px solid transparent;
  transition: all 0.3s ease;
}

.subject-node.primary {
  border-color: var(--el-color-primary);
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05), rgba(118, 75, 162, 0.05));
}

.subject-icon {
  font-size: 20px;
}

.subject-name {
  flex: 1;
  font-weight: 600;
  color: #333;
}

.integration-metrics {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.metric-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.metric-label {
  font-size: 14px;
  color: #666;
}

.metric-value {
  font-weight: 600;
  color: #333;
}

.timeline-preview {
  max-height: 400px;
  overflow-y: auto;
  padding-right: 8px;
}

.phases-timeline {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.timeline-phase {
  display: flex;
  gap: 16px;
  position: relative;
}

.timeline-phase:not(:last-child)::after {
  content: '';
  position: absolute;
  left: 15px;
  top: 40px;
  width: 2px;
  height: calc(100% + 8px);
  background: linear-gradient(to bottom, var(--el-color-primary), rgba(102, 126, 234, 0.3));
}

.phase-marker {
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

.phase-content {
  flex: 1;
  padding: 8px 16px 16px 0;
}

.phase-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.phase-name {
  font-weight: 600;
  color: #333;
}

.phase-duration {
  font-size: 14px;
  color: #666;
}

.phase-description {
  color: #666;
  font-size: 14px;
  line-height: 1.4;
  margin-bottom: 12px;
}

.phase-activities {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.more-activities {
  font-size: 12px;
  color: #999;
  font-style: italic;
}

.assessment-preview {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.assessment-summary {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.assessment-types {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.assessment-type {
  padding: 16px;
  background: white;
  border-radius: 8px;
  text-align: center;
}

.type-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.type-name {
  font-weight: 600;
  color: #333;
}

.type-weight {
  font-size: 14px;
  color: var(--el-color-primary);
  font-weight: 600;
}

.type-count {
  font-size: 14px;
  color: #666;
}

.rubrics-summary {
  display: flex;
  justify-content: space-around;
  padding: 16px;
  background: white;
  border-radius: 8px;
}

.summary-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.summary-label {
  font-size: 14px;
  color: #666;
}

.summary-value {
  font-size: 18px;
  font-weight: 600;
  color: var(--el-color-primary);
}

.learning-outcomes {
  max-height: 400px;
  overflow-y: auto;
}

.objectives-preview {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.objective-item {
  display: flex;
  gap: 16px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
}

.objective-marker {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: var(--el-color-primary);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}

.objective-content {
  flex: 1;
}

.objective-type {
  margin-bottom: 8px;
}

.objective-description {
  color: #333;
  line-height: 1.4;
  margin-bottom: 8px;
}

.objective-weight {
  font-size: 12px;
  color: #666;
}

.more-objectives {
  text-align: center;
  color: #999;
  font-size: 14px;
  font-style: italic;
  padding: 16px;
}

.creation-confirmation {
  margin-top: 40px;
  border-top: 1px solid #f0f0f0;
  padding-top: 40px;
}

.confirmation-card {
  max-width: 600px;
  margin: 0 auto;
  padding: 32px;
  background: white;
  border-radius: 16px;
  border: 2px solid #f0f0f0;
}

.confirmation-header {
  text-align: center;
  margin-bottom: 32px;
}

.confirmation-header h5 {
  margin: 0 0 12px 0;
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.confirmation-header p {
  margin: 0;
  color: #666;
  line-height: 1.5;
}

.confirmation-checklist {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 32px;
}

.confirmation-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
}

.no-integration,
.no-timeline,
.no-assessment,
.no-objectives {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 120px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .preview-layout {
    grid-template-columns: 1fr;
    gap: 24px;
  }
}

@media (max-width: 768px) {
  .project-stats {
    grid-template-columns: 1fr;
  }
  
  .assessment-types {
    grid-template-columns: 1fr;
  }
  
  .confirmation-actions {
    flex-direction: column;
  }
  
  .phase-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
}
</style>