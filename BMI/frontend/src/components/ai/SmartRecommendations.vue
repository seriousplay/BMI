<template>
  <div class="smart-recommendations">
    <!-- 推荐标题 -->
    <div class="recommendations-header">
      <div class="header-content">
        <h3 class="header-title">
          <el-icon><Cpu /></el-icon>
          AI智能推荐
        </h3>
        <p class="header-subtitle">
          基于数据分析为您提供个性化的教学建议
        </p>
      </div>
      <div class="header-actions">
        <el-button
          type="text"
          :loading="isLoading"
          @click="refreshRecommendations"
        >
          <el-icon><Refresh /></el-icon>
          {{ isLoading ? '分析中...' : '刷新分析' }}
        </el-button>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="isLoading" class="loading-container">
      <LoadingSpinner
        :size="isMobile ? 'medium' : 'large'"
        variant="primary"
        :text="loadingText || 'AI正在分析您的教学数据，请稍候...'"
        :show-progress="false"
        centered
      />
    </div>

    <!-- 错误状态 -->
    <div v-else-if="currentError" class="error-container">
      <el-alert
        :title="currentError.message"
        type="error"
        show-icon
        :closable="true"
        @close="clearError"
      >
        <template #default>
          <div class="error-actions">
            <el-button type="primary" size="small" @click="refreshRecommendations">
              重试
            </el-button>
          </div>
        </template>
      </el-alert>
    </div>

    <!-- 推荐内容 -->
    <div v-else-if="!currentError" class="recommendations-content">
      <!-- 高优先级警报 -->
      <div v-if="highPriorityAlerts.length > 0" class="priority-alerts">
        <h4 class="section-title">
          <el-icon><Warning /></el-icon>
          需要立即关注
        </h4>
        <el-alert
          v-for="alert in highPriorityAlerts"
          :key="alert.id"
          :title="alert.title"
          :description="alert.description"
          type="warning"
          :closable="false"
          show-icon
          class="alert-item"
        >
          <template #default>
            <div class="alert-content">
              <p class="alert-description">{{ alert.description }}</p>
              <div class="alert-actions">
                <el-button
                  type="primary"
                  size="small"
                  @click="handleRecommendationAction(alert)"
                >
                  立即处理
                </el-button>
                <el-button
                  type="text"
                  size="small"
                  @click="viewAlertDetails(alert)"
                >
                  查看详情
                </el-button>
              </div>
            </div>
          </template>
        </el-alert>
      </div>

      <!-- 推荐卡片列表 -->
      <div class="recommendations-grid">
        <div
          v-for="recommendation in recommendations"
          :key="recommendation.id"
          class="recommendation-card"
          :class="[`priority-${recommendation.priority}`, { active: selectedRec === recommendation.id }]"
          @click="selectRecommendation(recommendation)"
        >
          <!-- 卡片头部 -->
          <div class="card-header">
            <div class="rec-type-icon" :class="`type-${recommendation.type}`">
              <el-icon>
                <component :is="getTypeIcon(recommendation.type)" />
              </el-icon>
            </div>
            <div class="rec-meta">
              <div class="rec-title">{{ recommendation.title }}</div>
              <div class="rec-tags">
                <el-tag
                  :type="getPriorityType(recommendation.priority)"
                  size="small"
                >
                  {{ getPriorityText(recommendation.priority) }}优先级
                </el-tag>
                <el-tag size="small" class="confidence-tag">
                  置信度 {{ Math.round(recommendation.confidence * 100) }}%
                </el-tag>
              </div>
            </div>
            <div class="card-actions">
              <el-button
                type="text"
                size="small"
                @click.stop="toggleRecommendationFavorite(recommendation)"
              >
                <el-icon :class="{ favorited: recommendation.favorited }">
                  <component :is="recommendation.favorited ? 'StarFilled' : 'Star'" />
                </el-icon>
              </el-button>
            </div>
          </div>

          <!-- 卡片内容 -->
          <div class="card-content">
            <p class="rec-description">{{ recommendation.description }}</p>
            
            <div class="rec-impact">
              <el-icon><TrendCharts /></el-icon>
              <span>{{ recommendation.impact }}</span>
            </div>

            <!-- 行动建议 -->
            <div v-if="recommendation.actionItems?.length" class="action-items">
              <h5 class="action-title">建议行动</h5>
              <ul class="action-list">
                <li
                  v-for="(item, index) in recommendation.actionItems.slice(0, 3)"
                  :key="index"
                  class="action-item"
                >
                  {{ item }}
                </li>
              </ul>
              <el-button
                v-if="recommendation.actionItems.length > 3"
                type="text"
                size="small"
                @click.stop="showAllActions(recommendation)"
              >
                查看更多 ({{ recommendation.actionItems.length - 3 }}+)
              </el-button>
            </div>

            <!-- 目标学生 -->
            <div v-if="recommendation.targetStudents?.length" class="target-students">
              <span class="label">适用学生：</span>
              <div class="students-tags">
                <el-tag
                  v-for="student in recommendation.targetStudents.slice(0, 3)"
                  :key="student"
                  size="small"
                  type="info"
                >
                  {{ student }}
                </el-tag>
                <el-tag
                  v-if="recommendation.targetStudents.length > 3"
                  size="small"
                  type="info"
                >
                  +{{ recommendation.targetStudents.length - 3 }}
                </el-tag>
              </div>
            </div>

            <!-- 学生数量 -->
            <div v-if="recommendation.studentsCount" class="students-count">
              <el-icon><User /></el-icon>
              <span>影响 {{ recommendation.studentsCount }} 名学生</span>
            </div>
          </div>

          <!-- 卡片底部操作 -->
          <div class="card-footer">
            <el-button
              type="primary"
              size="small"
              @click.stop="implementRecommendation(recommendation)"
            >
              <el-icon><Check /></el-icon>
              应用建议
            </el-button>
            <el-button
              type="text"
              size="small"
              @click.stop="dismissRecommendation(recommendation)"
            >
              忽略
            </el-button>
            <el-button
              type="text"
              size="small"
              @click.stop="viewRecommendationDetails(recommendation)"
            >
              详情
            </el-button>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="recommendations.length === 0" class="empty-state">
        <el-empty description="暂无AI推荐">
          <template #image>
            <el-icon size="64px" color="#c0c4cc">
              <Cpu />
            </el-icon>
          </template>
          <el-button type="primary" @click="refreshRecommendations">
            获取智能推荐
          </el-button>
        </el-empty>
      </div>
    </div>

    <!-- 推荐详情对话框 -->
    <el-dialog
      v-model="showDetailDialog"
      title="推荐详情"
      width="600px"
      :before-close="handleDetailDialogClose"
    >
      <div v-if="selectedRecommendation" class="recommendation-detail">
        <!-- 详情头部 -->
        <div class="detail-header">
          <h3>{{ selectedRecommendation.title }}</h3>
          <div class="detail-meta">
            <el-tag :type="getPriorityType(selectedRecommendation.priority)">
              {{ getPriorityText(selectedRecommendation.priority) }}优先级
            </el-tag>
            <span class="confidence">置信度: {{ Math.round(selectedRecommendation.confidence * 100) }}%</span>
          </div>
        </div>

        <!-- 详情内容 -->
        <div class="detail-content">
          <div class="detail-section">
            <h4>问题描述</h4>
            <p>{{ selectedRecommendation.description }}</p>
          </div>

          <div class="detail-section">
            <h4>预期效果</h4>
            <p>{{ selectedRecommendation.impact }}</p>
          </div>

          <div v-if="selectedRecommendation.actionItems?.length" class="detail-section">
            <h4>具体行动步骤</h4>
            <ol class="action-steps">
              <li
                v-for="(item, index) in selectedRecommendation.actionItems"
                :key="index"
                class="step-item"
              >
                {{ item }}
              </li>
            </ol>
          </div>

          <div v-if="selectedRecommendation.targetStudents?.length" class="detail-section">
            <h4>目标学生</h4>
            <div class="target-student-list">
              <el-tag
                v-for="student in selectedRecommendation.targetStudents"
                :key="student"
                class="student-tag"
              >
                {{ student }}
              </el-tag>
            </div>
          </div>

          <!-- 实施计划 -->
          <div class="detail-section">
            <h4>实施计划建议</h4>
            <el-timeline>
              <el-timeline-item timestamp="第1-2天" placement="top">
                <div>准备阶段：收集相关材料和制定具体计划</div>
              </el-timeline-item>
              <el-timeline-item timestamp="第3-7天" placement="top">
                <div>实施阶段：按照行动步骤逐步执行</div>
              </el-timeline-item>
              <el-timeline-item timestamp="第8-10天" placement="top">
                <div>评估阶段：观察效果并进行必要调整</div>
              </el-timeline-item>
            </el-timeline>
          </div>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showDetailDialog = false">关闭</el-button>
          <el-button
            type="primary"
            @click="implementRecommendationFromDialog"
          >
            应用此建议
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Cpu,
  Refresh,
  Loading,
  Warning,
  Star,
  StarFilled,
  TrendCharts,
  Check,
  User,
  Reading,
  Document,
  UserFilled
} from '@element-plus/icons-vue'
import { aiService, type AIRecommendation } from '@/services/aiService'
import { useLoading } from '@/composables/useLoading'
import { useError } from '@/composables/useError'
import { useResponsive } from '@/composables/useResponsive'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'

// Props & Emits
interface Props {
  classId?: string
  timeRange?: string
  autoRefresh?: boolean
  maxRecommendations?: number
}

const props = withDefaults(defineProps<Props>(), {
  timeRange: '30d',
  autoRefresh: false,
  maxRecommendations: 10
})

const emit = defineEmits<{
  recommendationApplied: [recommendation: AIRecommendation]
  recommendationDismissed: [recommendation: AIRecommendation]
  refreshRequested: []
}>()

// 组合式函数
const { withLoading, isLoading, loadingText } = useLoading()
const { handleError, currentError, clearError } = useError({
  showNotification: true,
  autoRetry: false
})
const { isMobile, isTablet } = useResponsive()

// 响应式数据
const recommendations = ref<AIRecommendation[]>([])
const selectedRec = ref<string | null>(null)
const showDetailDialog = ref(false)
const selectedRecommendation = ref<AIRecommendation | null>(null)

// 计算属性
const highPriorityAlerts = computed(() => 
  recommendations.value.filter(rec => 
    rec.priority === 'high' && rec.type === 'intervention'
  )
)

// 方法
const refreshRecommendations = async () => {
  if (isLoading.value) return

  emit('refreshRequested')
  clearError()

  await withLoading(async () => {
    const classId = props.classId || 'default_class'
    const newRecommendations = await aiService.getTeachingRecommendations(
      classId, 
      props.timeRange
    )
    
    recommendations.value = newRecommendations
      .slice(0, props.maxRecommendations)
      .map(rec => ({
        ...rec,
        favorited: false // 初始化收藏状态
      }))

    ElMessage.success('AI推荐已更新')
  }, 'AI正在分析您的教学数据...')
    .catch(error => {
      handleError(error, 'FETCH_RECOMMENDATIONS_FAILED')
    })
}

const selectRecommendation = (recommendation: AIRecommendation) => {
  selectedRec.value = selectedRec.value === recommendation.id ? null : recommendation.id
}

const getTypeIcon = (type: string) => {
  const icons = {
    teaching: Reading,
    content: Document,
    intervention: Warning
  }
  return icons[type as keyof typeof icons] || Reading
}

const getPriorityType = (priority: string) => {
  const types = {
    high: 'danger',
    medium: 'warning',
    low: 'success'
  }
  return types[priority as keyof typeof types] || 'info'
}

const getPriorityText = (priority: string) => {
  const texts = {
    high: '高',
    medium: '中',
    low: '低'
  }
  return texts[priority as keyof typeof texts] || '中'
}

const toggleRecommendationFavorite = (recommendation: AIRecommendation) => {
  recommendation.favorited = !recommendation.favorited
  ElMessage.success(
    recommendation.favorited ? '已添加到收藏' : '已取消收藏'
  )
}

const showAllActions = (recommendation: AIRecommendation) => {
  ElMessageBox.alert(
    recommendation.actionItems?.join('\n') || '',
    '完整行动建议',
    {
      confirmButtonText: '知道了',
      type: 'info'
    }
  )
}

const implementRecommendation = async (recommendation: AIRecommendation) => {
  try {
    await ElMessageBox.confirm(
      `确定要应用建议"${recommendation.title}"吗？此操作将会影响您的教学计划。`,
      '确认应用推荐',
      {
        confirmButtonText: '确定应用',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await withLoading(async () => {
      // 模拟应用推荐的处理
      await new Promise(resolve => setTimeout(resolve, 1500))
      
      ElMessage.success('推荐已应用，相关功能正在为您配置')
      emit('recommendationApplied', recommendation)
      
      // 从列表中移除已应用的推荐
      const index = recommendations.value.findIndex(r => r.id === recommendation.id)
      if (index > -1) {
        recommendations.value.splice(index, 1)
      }
    }, '正在应用推荐...')
      .catch(error => {
        handleError(error, 'APPLY_RECOMMENDATION_FAILED')
      })

  } catch (error) {
    // 用户取消操作
  }
}

const dismissRecommendation = async (recommendation: AIRecommendation) => {
  try {
    await ElMessageBox.confirm(
      '确定要忽略这个推荐吗？',
      '确认忽略',
      {
        confirmButtonText: '确定忽略',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    ElMessage.info('推荐已忽略')
    emit('recommendationDismissed', recommendation)
    
    // 从列表中移除已忽略的推荐
    const index = recommendations.value.findIndex(r => r.id === recommendation.id)
    if (index > -1) {
      recommendations.value.splice(index, 1)
    }

  } catch (error) {
    // 用户取消操作
  }
}

const viewRecommendationDetails = (recommendation: AIRecommendation) => {
  selectedRecommendation.value = recommendation
  showDetailDialog.value = true
}

const handleRecommendationAction = (alert: AIRecommendation) => {
  implementRecommendation(alert)
}

const viewAlertDetails = (alert: AIRecommendation) => {
  viewRecommendationDetails(alert)
}

const handleDetailDialogClose = () => {
  showDetailDialog.value = false
  selectedRecommendation.value = null
}

const implementRecommendationFromDialog = () => {
  if (selectedRecommendation.value) {
    implementRecommendation(selectedRecommendation.value)
    handleDetailDialogClose()
  }
}

// 生命周期
onMounted(async () => {
  await refreshRecommendations()
  
  // 自动刷新
  if (props.autoRefresh) {
    setInterval(refreshRecommendations, 5 * 60 * 1000) // 每5分钟刷新一次
  }
})

// 暴露方法给父组件
defineExpose({
  refreshRecommendations,
  getRecommendations: () => recommendations.value
})
</script>

<style scoped>
.smart-recommendations {
  background: white;
  border-radius: 12px;
  overflow: hidden;
}

.recommendations-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #f0f0f0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.header-content {
  flex: 1;
}

.header-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 4px 0;
  font-size: 18px;
  font-weight: 600;
}

.header-subtitle {
  margin: 0;
  font-size: 14px;
  opacity: 0.9;
}

.header-actions .el-button {
  color: white;
}

.header-actions .el-button:hover {
  color: #409eff;
  background: rgba(255, 255, 255, 0.1);
}

.loading-container {
  padding: 24px;
}

.loading-text {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 16px;
  color: #666;
  font-size: 14px;
}

.spinning {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.recommendations-content {
  padding: 24px;
}

.priority-alerts {
  margin-bottom: 24px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 16px 0;
  color: #f56565;
  font-size: 16px;
  font-weight: 600;
}

.alert-item {
  margin-bottom: 12px;
}

.alert-content {
  padding-top: 8px;
}

.alert-description {
  margin: 0 0 12px 0;
}

.alert-actions {
  display: flex;
  gap: 8px;
}

.recommendations-grid {
  display: grid;
  gap: 16px;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
}

.recommendation-card {
  border: 1px solid #e6e8eb;
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  background: white;
}

.recommendation-card:hover {
  border-color: #409eff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.recommendation-card.active {
  border-color: #409eff;
  box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.2);
}

.recommendation-card.priority-high {
  border-left: 4px solid #f56565;
}

.recommendation-card.priority-medium {
  border-left: 4px solid #ed8936;
}

.recommendation-card.priority-low {
  border-left: 4px solid #48bb78;
}

.card-header {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 16px;
}

.rec-type-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  color: white;
}

.rec-type-icon.type-teaching {
  background: linear-gradient(135deg, #667eea, #764ba2);
}

.rec-type-icon.type-content {
  background: linear-gradient(135deg, #4facfe, #00f2fe);
}

.rec-type-icon.type-intervention {
  background: linear-gradient(135deg, #f093fb, #f5576c);
}

.rec-meta {
  flex: 1;
}

.rec-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.rec-tags {
  display: flex;
  gap: 8px;
}

.confidence-tag {
  background: #f0f9ff;
  color: #0369a1;
  border-color: #bae6fd;
}

.card-actions .favorited {
  color: #fbbf24;
}

.card-content {
  margin-bottom: 16px;
}

.rec-description {
  color: #666;
  line-height: 1.5;
  margin-bottom: 12px;
}

.rec-impact {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #16a34a;
  font-size: 14px;
  margin-bottom: 16px;
}

.action-items {
  margin-bottom: 12px;
}

.action-title {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.action-list {
  margin: 0;
  padding-left: 16px;
  list-style: none;
}

.action-item {
  position: relative;
  margin-bottom: 4px;
  color: #666;
  font-size: 13px;
  line-height: 1.4;
}

.action-item::before {
  content: '•';
  position: absolute;
  left: -12px;
  color: #409eff;
}

.target-students,
.students-count {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #666;
  margin-bottom: 8px;
}

.students-tags {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}

.card-footer {
  display: flex;
  gap: 8px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
}

/* 对话框样式 */
.recommendation-detail {
  max-height: 60vh;
  overflow-y: auto;
}

.detail-header {
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
}

.detail-header h3 {
  margin: 0 0 12px 0;
  color: #333;
}

.detail-meta {
  display: flex;
  align-items: center;
  gap: 12px;
}

.confidence {
  font-size: 14px;
  color: #666;
}

.detail-section {
  margin-bottom: 24px;
}

.detail-section h4 {
  margin: 0 0 12px 0;
  color: #333;
  font-size: 16px;
}

.detail-section p {
  margin: 0 0 8px 0;
  line-height: 1.6;
  color: #666;
}

.action-steps {
  margin: 0;
  padding-left: 20px;
}

.step-item {
  margin-bottom: 8px;
  line-height: 1.5;
  color: #666;
}

.target-student-list {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.student-tag {
  margin-bottom: 4px;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* 错误状态样式 */
.error-container {
  margin: 24px;
}

.error-actions {
  margin-top: 12px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .recommendations-grid {
    grid-template-columns: 1fr;
  }

  .recommendation-card {
    padding: 16px;
  }

  .recommendations-header {
    flex-direction: column;
    gap: 16px;
    text-align: center;
    padding: 16px 20px;
  }

  .header-title {
    font-size: 16px;
  }

  .header-subtitle {
    font-size: 13px;
  }

  .card-footer {
    flex-wrap: wrap;
    gap: 6px;
  }

  .card-footer .el-button {
    flex: 1;
    min-width: auto;
  }

  .rec-tags {
    flex-wrap: wrap;
    gap: 4px;
  }

  .students-tags {
    gap: 2px;
  }
}

@media (max-width: 480px) {
  .recommendations-content,
  .loading-container,
  .error-container {
    padding: 16px;
  }

  .recommendation-card {
    padding: 12px;
  }

  .card-header {
    gap: 8px;
  }

  .rec-type-icon {
    width: 32px;
    height: 32px;
    font-size: 16px;
  }

  .rec-title {
    font-size: 14px;
  }

  .card-footer {
    gap: 4px;
  }

  .dialog-footer {
    flex-direction: column;
    gap: 8px;
  }

  .dialog-footer .el-button {
    width: 100%;
  }
}
</style>