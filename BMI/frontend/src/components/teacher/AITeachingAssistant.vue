<template>
  <div class="ai-teaching-assistant">
    <!-- 助手头部 -->
    <div class="assistant-header">
      <div class="header-left">
        <div class="assistant-avatar">
          <svg-icon name="robot" class="avatar-icon" />
        </div>
        <div class="assistant-info">
          <h2 class="assistant-title">AI教学助手</h2>
          <p class="assistant-subtitle">基于教育AI的智能教学支持系统</p>
        </div>
      </div>
      
      <div class="header-right">
        <div class="scenario-selector">
          <el-select v-model="selectedScenario" placeholder="选择场景" @change="handleScenarioChange">
            <el-option
              v-for="scenario in scenarios"
              :key="scenario.value"
              :label="scenario.label"
              :value="scenario.value"
            >
              <div class="scenario-option">
                <el-icon><component :is="scenario.icon" /></el-icon>
                <span>{{ scenario.label }}</span>
              </div>
            </el-option>
          </el-select>
        </div>
        
        <el-button type="primary" @click="showHistory">历史记录</el-button>
      </div>
    </div>

    <!-- 场景卡片导航 -->
    <div class="scenario-cards" v-if="!selectedScenario">
      <div 
        v-for="scenario in scenarios" 
        :key="scenario.value"
        class="scenario-card"
        @click="selectScenario(scenario.value)"
      >
        <div class="card-icon">
          <el-icon><component :is="scenario.icon" /></el-icon>
        </div>
        <div class="card-content">
          <h3 class="card-title">{{ scenario.label }}</h3>
          <p class="card-description">{{ scenario.description }}</p>
          <div class="card-features">
            <span 
              v-for="feature in scenario.features" 
              :key="feature"
              class="feature-tag"
            >
              {{ feature }}
            </span>
          </div>
        </div>
        <div class="card-arrow">
          <el-icon><ArrowRight /></el-icon>
        </div>
      </div>
    </div>

    <!-- 具体场景界面 -->
    <div v-if="selectedScenario" class="scenario-interface">
      <!-- 课程规划场景 -->
      <LessonPlanningInterface 
        v-if="selectedScenario === 'lesson_planning'"
        :teacher-id="teacherId"
        @back="backToScenarios"
        @recommendation="handleRecommendation"
      />

      <!-- 学生诊断场景 -->
      <StudentDiagnosisInterface 
        v-if="selectedScenario === 'student_diagnosis'"
        :teacher-id="teacherId"
        @back="backToScenarios"
        @diagnosis="handleDiagnosis"
      />

      <!-- 差异化教学场景 -->
      <DifferentiationInterface 
        v-if="selectedScenario === 'differentiation'"
        :teacher-id="teacherId"
        @back="backToScenarios"
        @strategies="handleStrategies"
      />

      <!-- 个性化学习路径场景 -->
      <PersonalizedLearningPath
        v-if="selectedScenario === 'learning_path'"
        :teacher-id="teacherId"
        @back="backToScenarios"
      />

      <!-- 评估设计场景 -->
      <AssessmentDesignInterface 
        v-if="selectedScenario === 'assessment_design'"
        :teacher-id="teacherId"
        @back="backToScenarios"
        @assessment="handleAssessment"
      />

      <!-- 行为管理场景 -->
      <BehaviorManagementInterface 
        v-if="selectedScenario === 'behavior_management'"
        :teacher-id="teacherId"
        @back="backToScenarios"
        @strategies="handleBehaviorStrategies"
      />

      <!-- 家长沟通场景 -->
      <ParentCommunicationInterface 
        v-if="selectedScenario === 'parent_communication'"
        :teacher-id="teacherId"
        @back="backToScenarios"
        @communication="handleCommunication"
      />

      <!-- 项目协作场景 -->
      <ProjectCollaborationInterface 
        v-if="selectedScenario === 'project_collaboration'"
        :teacher-id="teacherId"
        @back="backToScenarios"
        @collaboration="handleCollaboration"
      />

      <!-- 专业发展场景 -->
      <ProfessionalDevelopmentInterface 
        v-if="selectedScenario === 'professional_development'"
        :teacher-id="teacherId"
        @back="backToScenarios"
        @development="handleDevelopment"
      />

      <!-- 课程对齐场景 -->
      <CurriculumAlignmentInterface 
        v-if="selectedScenario === 'curriculum_alignment'"
        :teacher-id="teacherId"
        @back="backToScenarios"
        @alignment="handleAlignment"
      />

      <!-- 技术整合场景 -->
      <TechnologyIntegrationInterface 
        v-if="selectedScenario === 'technology_integration'"
        :teacher-id="teacherId"
        @back="backToScenarios"
        @integration="handleIntegration"
      />

      <!-- 增强AI对话界面 -->
      <EnhancedAIChatInterface 
        v-if="selectedScenario === 'enhanced_ai_chat'"
        :teacher-id="teacherId"
        @back="backToScenarios"
        @response="handleEnhancedChatResponse"
      />
    </div>

    <!-- AI响应显示 -->
    <div v-if="currentResponse" class="ai-response-panel">
      <div class="response-header">
        <div class="response-meta">
          <h3>AI分析结果</h3>
          <div class="confidence-score">
            <span>置信度：</span>
            <el-progress 
              :percentage="currentResponse.confidence_score * 100" 
              :show-text="false" 
              :stroke-width="8"
              color="#67c23a"
            />
            <span class="score-text">{{ (currentResponse.confidence_score * 100).toFixed(1) }}%</span>
          </div>
        </div>
        <div class="response-actions">
          <el-button size="small" @click="exportResponse">导出</el-button>
          <el-button size="small" @click="shareResponse">分享</el-button>
          <el-button size="small" type="primary" @click="implementRecommendations">
            实施建议
          </el-button>
        </div>
      </div>

      <!-- 核心内容 -->
      <div class="response-content">
        <el-tabs v-model="activeResponseTab" type="card">
          <!-- 建议列表 -->
          <el-tab-pane label="智能建议" name="recommendations">
            <div class="recommendations-list">
              <div 
                v-for="(rec, index) in currentResponse.recommendations" 
                :key="index"
                class="recommendation-card"
              >
                <div class="recommendation-header">
                  <div class="rec-title">
                    <h4>{{ rec.title }}</h4>
                    <div class="rec-meta">
                      <el-tag :type="getDifficultyType(rec.difficulty_level)" size="small">
                        难度: {{ rec.difficulty_level }}/5
                      </el-tag>
                      <span class="time-investment">{{ rec.time_investment }}</span>
                    </div>
                  </div>
                  <el-switch 
                    v-model="rec.selected" 
                    @change="toggleRecommendation(rec)"
                  />
                </div>
                
                <div class="recommendation-body">
                  <p class="rec-description">{{ rec.description }}</p>
                  <p class="rec-rationale"><strong>理论依据：</strong>{{ rec.rationale }}</p>
                  
                  <div class="rec-details">
                    <div class="implementation-steps" v-if="rec.implementation_steps?.length">
                      <h5>实施步骤：</h5>
                      <ol>
                        <li v-for="step in rec.implementation_steps" :key="step">{{ step }}</li>
                      </ol>
                    </div>
                    
                    <div class="expected-outcomes" v-if="rec.expected_outcomes?.length">
                      <h5>预期效果：</h5>
                      <ul>
                        <li v-for="outcome in rec.expected_outcomes" :key="outcome">{{ outcome }}</li>
                      </ul>
                    </div>
                    
                    <div class="resources-needed" v-if="rec.resources_needed?.length">
                      <h5>所需资源：</h5>
                      <div class="resource-tags">
                        <el-tag 
                          v-for="resource in rec.resources_needed" 
                          :key="resource"
                          size="small"
                          class="resource-tag"
                        >
                          {{ resource }}
                        </el-tag>
                      </div>
                    </div>
                  </div>
                  
                  <div class="rec-footer">
                    <div class="success-indicators" v-if="rec.success_indicators?.length">
                      <span class="indicators-label">成功指标：</span>
                      <span class="indicators-text">{{ rec.success_indicators.join(', ') }}</span>
                    </div>
                    
                    <div class="rec-actions">
                      <el-button size="mini" @click="viewRecDetails(rec)">详情</el-button>
                      <el-button size="mini" type="primary" @click="adoptRecommendation(rec)">
                        采用
                      </el-button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>

          <!-- 行动项 -->
          <el-tab-pane label="行动计划" name="actions">
            <div class="action-items">
              <div 
                v-for="(action, index) in currentResponse.action_items" 
                :key="index"
                class="action-item"
                :class="`priority-${action.priority}`"
              >
                <div class="action-header">
                  <el-checkbox 
                    v-model="action.completed" 
                    @change="updateActionStatus(action)"
                  >
                    {{ action.action }}
                  </el-checkbox>
                  <div class="action-meta">
                    <el-tag :type="getPriorityType(action.priority)" size="mini">
                      {{ action.priority }}
                    </el-tag>
                    <span class="action-timeline">{{ action.timeline }}</span>
                  </div>
                </div>
                
                <div class="action-progress" v-if="action.subtasks">
                  <div class="subtask" v-for="subtask in action.subtasks" :key="subtask.id">
                    <el-checkbox v-model="subtask.completed">{{ subtask.task }}</el-checkbox>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>

          <!-- 详细分析 -->
          <el-tab-pane label="详细分析" name="analysis">
            <div class="detailed-analysis">
              <div class="analysis-section" v-if="currentResponse.content">
                <h4>分析内容</h4>
                <div class="analysis-content" v-html="formatAnalysisContent(currentResponse.content)"></div>
              </div>
              
              <div class="follow-up-section" v-if="currentResponse.follow_up_suggestions?.length">
                <h4>后续建议</h4>
                <ul class="follow-up-list">
                  <li v-for="suggestion in currentResponse.follow_up_suggestions" :key="suggestion">
                    {{ suggestion }}
                  </li>
                </ul>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>

    <!-- 历史记录弹窗 -->
    <el-drawer
      v-model="historyVisible"
      title="AI助手使用历史"
      size="500px"
      direction="rtl"
    >
      <AIAssistantHistory 
        :teacher-id="teacherId"
        @select="loadHistoryItem"
      />
    </el-drawer>

    <!-- 建议详情弹窗 -->
    <el-dialog
      v-model="recommendationDetailVisible"
      :title="selectedRecommendation?.title"
      width="600px"
    >
      <RecommendationDetail 
        v-if="selectedRecommendation"
        :recommendation="selectedRecommendation"
        @adopt="adoptRecommendation"
        @close="recommendationDetailVisible = false"
      />
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElNotification, ElMessageBox } from 'element-plus'
import { 
  Document, FirstAidKit, Operation, Edit, Warning, 
  ChatDotSquare, Connection, DataAnalysis, Grid, Monitor,
  ArrowRight, User
} from '@element-plus/icons-vue'

// 组件导入
import SvgIcon from '@/components/common/SvgIcon.vue'
import EnhancedAIChatInterface from '@/components/ai/EnhancedAIChatInterface.vue'
import PersonalizedLearningPath from '@/components/ai/PersonalizedLearningPath.vue'
// import LessonPlanningScenario from './ai-scenarios/LessonPlanningScenario.vue'
// import StudentDiagnosisScenario from './ai-scenarios/StudentDiagnosisScenario.vue'
// import DifferentiationScenario from './ai-scenarios/DifferentiationScenario.vue'
// import AssessmentDesignScenario from './ai-scenarios/AssessmentDesignScenario.vue'
// import BehaviorManagementInterface from './ai-scenarios/BehaviorManagementInterface.vue'
// import ParentCommunicationInterface from './ai-scenarios/ParentCommunicationInterface.vue'
// import ProjectCollaborationInterface from './ai-scenarios/ProjectCollaborationInterface.vue'
// import ProfessionalDevelopmentInterface from './ai-scenarios/ProfessionalDevelopmentInterface.vue'
// import CurriculumAlignmentInterface from './ai-scenarios/CurriculumAlignmentInterface.vue'
// import TechnologyIntegrationInterface from './ai-scenarios/TechnologyIntegrationInterface.vue'
// import AIAssistantHistory from './AIAssistantHistory.vue'
// import RecommendationDetail from './RecommendationDetail.vue'

// Props
interface Props {
  teacherId: string
  scenario?: string
}

const props = withDefaults(defineProps<Props>(), {
  scenario: ''
})

// 响应式数据
const selectedScenario = ref(props.scenario)
const currentResponse = ref(null)
const activeResponseTab = ref('recommendations')
const historyVisible = ref(false)
const recommendationDetailVisible = ref(false)
const selectedRecommendation = ref(null)

// 场景配置
const scenarios = ref([
  {
    value: 'lesson_planning',
    label: '课程规划',
    icon: 'Document',
    description: '智能生成个性化课程计划，包含教学活动、评估方式和差异化策略',
    features: ['智能教学设计', '活动推荐', '时间分配', '资源建议']
  },
  {
    value: 'student_diagnosis',
    label: '学生诊断',
    icon: 'FirstAidKit',
    description: '深度分析学生学习困难，提供精准诊断和干预建议',
    features: ['学习分析', '困难识别', '干预策略', '进展监控']
  },
  {
    value: 'differentiation',
    label: '差异化教学',
    icon: 'Operation',
    description: '根据学生特点设计多层次教学策略，满足不同需求',
    features: ['能力分层', '策略匹配', '资源配置', '评估调整']
  },
  {
    value: 'learning_path',
    label: '个性化学习路径',
    icon: 'TrendCharts',
    description: '基于AI分析生成专属学习推荐路径，实现千人千面的个性化教育',
    features: ['智能路径规划', '进度追踪', '个性化推荐', '成果评估']
  },
  {
    value: 'assessment_design',
    label: '评估设计',
    icon: 'Edit',
    description: 'AI辅助设计多维度评估方案，包含形成性和总结性评估',
    features: ['评估方案', '评分标准', '反馈建议', '数据分析']
  },
  {
    value: 'behavior_management',
    label: '行为管理',
    icon: 'Warning',
    description: '分析学生行为模式，提供有效的课堂管理策略',
    features: ['行为分析', '管理策略', '预防措施', '家校合作']
  },
  {
    value: 'parent_communication',
    label: '家长沟通',
    icon: 'ChatDotSquare',
    description: '生成个性化家长沟通内容，增进家校协作效果',
    features: ['沟通模板', '要点提取', '文化适应', '效果跟踪']
  },
  {
    value: 'project_collaboration',
    label: '项目协作',
    icon: 'Connection',
    description: '优化跨学科项目协作，提升团队教学效果',
    features: ['协作优化', '角色分工', '沟通改善', '资源协调']
  },
  {
    value: 'professional_development',
    label: '专业发展',
    icon: 'DataAnalysis',
    description: '基于教学表现分析，提供个性化专业发展建议',
    features: ['能力评估', '发展路径', '资源推荐', '同伴学习']
  },
  {
    value: 'curriculum_alignment',
    label: '课程对齐',
    icon: 'Grid',
    description: '确保教学内容与课程标准和毕业目标对齐',
    features: ['标准映射', '目标分解', '内容审核', '进度监控']
  },
  {
    value: 'technology_integration',
    label: '技术整合',
    icon: 'Monitor',
    description: '指导教学技术的有效整合，提升数字化教学效果',
    features: ['工具选择', '整合策略', '培训支持', '效果评估']
  },
  {
    value: 'enhanced_ai_chat',
    label: '智能对话助手',
    icon: 'ChatDotSquare',
    description: '与AI进行多模态对话，获得个性化教学建议和解决方案',
    features: ['多模态对话', '语音交互', '文件分析', '实时建议']
  }
])

// 计算属性
const selectedScenarioConfig = computed(() => {
  return scenarios.value.find(s => s.value === selectedScenario.value)
})

// 方法
const selectScenario = (scenario: string) => {
  selectedScenario.value = scenario
}

const backToScenarios = () => {
  selectedScenario.value = ''
  currentResponse.value = null
}

const handleScenarioChange = (scenario: string) => {
  selectedScenario.value = scenario
}

const showHistory = () => {
  historyVisible.value = true
}

// 场景处理方法
const handleRecommendation = (response: any) => {
  currentResponse.value = {
    ...response,
    recommendations: response.recommendations.map(rec => ({
      ...rec,
      selected: false
    }))
  }
  activeResponseTab.value = 'recommendations'
}

const handleDiagnosis = (response: any) => {
  currentResponse.value = response
  activeResponseTab.value = 'analysis'
}

const handleStrategies = (response: any) => {
  currentResponse.value = response
  activeResponseTab.value = 'recommendations'
}

const handleAssessment = (response: any) => {
  currentResponse.value = response
  activeResponseTab.value = 'recommendations'
}

const handleBehaviorStrategies = (response: any) => {
  currentResponse.value = response
  activeResponseTab.value = 'recommendations'
}

const handleCommunication = (response: any) => {
  currentResponse.value = response
  activeResponseTab.value = 'analysis'
}

const handleCollaboration = (response: any) => {
  currentResponse.value = response
  activeResponseTab.value = 'recommendations'
}

const handleDevelopment = (response: any) => {
  currentResponse.value = response
  activeResponseTab.value = 'recommendations'
}

const handleAlignment = (response: any) => {
  currentResponse.value = response
  activeResponseTab.value = 'analysis'
}

const handleIntegration = (response: any) => {
  currentResponse.value = response
  activeResponseTab.value = 'recommendations'
}

const handleEnhancedChatResponse = (response: any) => {
  currentResponse.value = response
  activeResponseTab.value = 'analysis'
}

// 响应处理方法
const toggleRecommendation = (recommendation: any) => {
  console.log('切换建议选择:', recommendation.title, recommendation.selected)
}

const viewRecDetails = (recommendation: any) => {
  selectedRecommendation.value = recommendation
  recommendationDetailVisible.value = true
}

const adoptRecommendation = async (recommendation: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要采用建议"${recommendation.title}"吗？这将添加到你的教学计划中。`,
      '确认采用建议',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    
    ElNotification.success({
      title: '建议已采用',
      message: `"${recommendation.title}"已添加到你的教学计划中`
    })
    
    recommendationDetailVisible.value = false
    
    // 这里应该调用API保存建议到教学计划
    
  } catch (error) {
    // 用户取消
  }
}

const updateActionStatus = (action: any) => {
  if (action.completed) {
    ElMessage.success(`行动项"${action.action}"已完成`)
  }
  
  // 这里应该调用API更新行动项状态
}

const implementRecommendations = () => {
  const selectedRecs = currentResponse.value?.recommendations?.filter(rec => rec.selected) || []
  
  if (selectedRecs.length === 0) {
    ElMessage.warning('请先选择要实施的建议')
    return
  }
  
  ElNotification.info({
    title: '开始实施建议',
    message: `已选择${selectedRecs.length}个建议进行实施`
  })
  
  // 这里应该调用API开始实施选中的建议
}

const exportResponse = () => {
  // 导出AI响应为PDF或Word
  ElMessage.info('导出功能开发中...')
}

const shareResponse = () => {
  // 分享AI响应给其他教师
  ElMessage.info('分享功能开发中...')
}

const loadHistoryItem = (historyItem: any) => {
  currentResponse.value = historyItem.response
  selectedScenario.value = historyItem.scenario
  historyVisible.value = false
  ElMessage.success('已加载历史记录')
}

// 辅助方法
const getDifficultyType = (level: number) => {
  if (level <= 2) return 'success'
  if (level <= 3) return 'warning'
  return 'danger'
}

const getPriorityType = (priority: string) => {
  const typeMap = {
    'urgent': 'danger',
    'high': 'warning',
    'medium': 'primary',
    'low': 'info'
  }
  return typeMap[priority] || 'info'
}

const formatAnalysisContent = (content: any) => {
  if (typeof content === 'string') {
    return content.replace(/\n/g, '<br>')
  }
  
  if (typeof content === 'object') {
    return Object.entries(content)
      .map(([key, value]) => `<strong>${key}:</strong> ${value}`)
      .join('<br>')
  }
  
  return String(content)
}

// 生命周期
onMounted(() => {
  // 如果有指定场景，直接进入
  if (props.scenario) {
    selectedScenario.value = props.scenario
  }
})
</script>

<style scoped>
.ai-teaching-assistant {
  background: #f5f7fa;
  min-height: 100vh;
  padding: 20px;
}

.assistant-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 24px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.assistant-avatar {
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-icon {
  font-size: 32px;
  color: white;
}

.assistant-title {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 4px;
}

.assistant-subtitle {
  font-size: 14px;
  color: #6b7280;
  margin: 0;
}

.header-right {
  display: flex;
  gap: 16px;
  align-items: center;
}

.scenario-selector {
  width: 200px;
}

.scenario-option {
  display: flex;
  align-items: center;
  gap: 8px;
}

.scenario-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 20px;
  margin-bottom: 32px;
}

.scenario-card {
  display: flex;
  align-items: center;
  padding: 24px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: all 0.3s ease;
  border: 2px solid transparent;
}

.scenario-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
  border-color: #3b82f6;
}

.card-icon {
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: white;
  margin-right: 20px;
  flex-shrink: 0;
}

.card-content {
  flex: 1;
}

.card-title {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px;
}

.card-description {
  font-size: 14px;
  color: #6b7280;
  line-height: 1.5;
  margin: 0 0 12px;
}

.card-features {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.feature-tag {
  padding: 4px 8px;
  background: #eff6ff;
  color: #1d4ed8;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
}

.card-arrow {
  color: #6b7280;
  font-size: 20px;
  margin-left: 12px;
}

.scenario-interface {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  min-height: 600px;
}

.ai-response-panel {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-top: 24px;
}

.response-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px;
  border-bottom: 1px solid #e5e7eb;
}

.response-meta h3 {
  font-size: 20px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 12px;
}

.confidence-score {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
  color: #6b7280;
}

.confidence-score .el-progress {
  width: 120px;
}

.score-text {
  font-weight: 600;
  color: #1f2937;
}

.response-actions {
  display: flex;
  gap: 12px;
}

.response-content {
  padding: 24px;
}

.recommendations-list {
  space-y: 20px;
}

.recommendation-card {
  border: 2px solid #e5e7eb;
  border-radius: 12px;
  padding: 20px;
  transition: all 0.2s ease;
  margin-bottom: 20px;
}

.recommendation-card:hover {
  border-color: #3b82f6;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.1);
}

.recommendation-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.rec-title h4 {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 8px;
}

.rec-meta {
  display: flex;
  gap: 12px;
  align-items: center;
}

.time-investment {
  font-size: 13px;
  color: #6b7280;
  background: #f3f4f6;
  padding: 4px 8px;
  border-radius: 4px;
}

.rec-description,
.rec-rationale {
  font-size: 14px;
  line-height: 1.6;
  margin-bottom: 12px;
}

.rec-description {
  color: #4b5563;
}

.rec-rationale {
  color: #6b7280;
}

.rec-details {
  margin-bottom: 16px;
}

.implementation-steps,
.expected-outcomes,
.resources-needed {
  margin-bottom: 16px;
}

.implementation-steps h5,
.expected-outcomes h5,
.resources-needed h5 {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin: 0 0 8px;
}

.implementation-steps ol {
  margin: 0;
  padding-left: 20px;
}

.implementation-steps li,
.expected-outcomes li {
  font-size: 13px;
  color: #6b7280;
  line-height: 1.5;
  margin-bottom: 4px;
}

.expected-outcomes ul {
  margin: 0;
  padding-left: 16px;
}

.resource-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.resource-tag {
  background: #f0f9ff;
  color: #0369a1;
  border: 1px solid #bae6fd;
}

.rec-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #f3f4f6;
}

.success-indicators {
  flex: 1;
  font-size: 13px;
}

.indicators-label {
  color: #374151;
  font-weight: 500;
}

.indicators-text {
  color: #6b7280;
  margin-left: 8px;
}

.rec-actions {
  display: flex;
  gap: 8px;
}

.action-items {
  space-y: 16px;
}

.action-item {
  padding: 16px;
  border-radius: 8px;
  border-left: 4px solid #e5e7eb;
  background: #f9fafb;
  margin-bottom: 16px;
}

.action-item.priority-urgent {
  border-left-color: #ef4444;
  background: #fef2f2;
}

.action-item.priority-high {
  border-left-color: #f59e0b;
  background: #fffbeb;
}

.action-item.priority-medium {
  border-left-color: #3b82f6;
  background: #eff6ff;
}

.action-item.priority-low {
  border-left-color: #6b7280;
  background: #f9fafb;
}

.action-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.action-meta {
  display: flex;
  gap: 12px;
  align-items: center;
}

.action-timeline {
  font-size: 13px;
  color: #6b7280;
}

.action-progress {
  padding-left: 24px;
}

.subtask {
  margin-bottom: 8px;
}

.detailed-analysis {
  space-y: 24px;
}

.analysis-section,
.follow-up-section {
  margin-bottom: 24px;
}

.analysis-section h4,
.follow-up-section h4 {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin: 0 0 16px;
  padding-bottom: 8px;
  border-bottom: 2px solid #e5e7eb;
}

.analysis-content {
  font-size: 14px;
  line-height: 1.6;
  color: #4b5563;
}

.follow-up-list {
  margin: 0;
  padding-left: 20px;
}

.follow-up-list li {
  font-size: 14px;
  color: #6b7280;
  line-height: 1.6;
  margin-bottom: 8px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .scenario-cards {
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  }
}

@media (max-width: 768px) {
  .ai-teaching-assistant {
    padding: 12px;
  }
  
  .assistant-header {
    flex-direction: column;
    gap: 16px;
    padding: 20px;
  }
  
  .header-right {
    width: 100%;
    justify-content: space-between;
  }
  
  .scenario-cards {
    grid-template-columns: 1fr;
  }
  
  .scenario-card {
    flex-direction: column;
    text-align: center;
    padding: 20px;
  }
  
  .card-icon {
    margin: 0 0 16px 0;
  }
  
  .response-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }
  
  .rec-footer {
    flex-direction: column;
    gap: 12px;
    align-items: flex-start;
  }
}

/* 动画效果 */
@keyframes fadeInScale {
  from {
    opacity: 0;
    transform: scale(0.9);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

.scenario-card,
.recommendation-card,
.action-item {
  animation: fadeInScale 0.3s ease forwards;
}

.scenario-card:nth-child(2) { animation-delay: 0.1s; }
.scenario-card:nth-child(3) { animation-delay: 0.2s; }
.scenario-card:nth-child(4) { animation-delay: 0.3s; }
.scenario-card:nth-child(5) { animation-delay: 0.4s; }
</style>