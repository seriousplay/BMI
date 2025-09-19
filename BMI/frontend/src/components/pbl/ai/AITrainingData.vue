<template>
  <div class="ai-training-data">
    <div class="training-overview">
      <div class="overview-stats">
        <div class="stat-item">
          <div class="stat-value">{{ trainingProgress.current }}%</div>
          <div class="stat-label">训练进度</div>
          <el-progress 
            :percentage="trainingProgress.current" 
            :show-text="false"
            :color="getProgressColor(trainingProgress.current)"
          />
        </div>
        
        <div class="stat-item">
          <div class="stat-value">{{ modelPerformance.accuracy }}%</div>
          <div class="stat-label">模型准确率</div>
          <el-progress 
            :percentage="modelPerformance.accuracy" 
            :show-text="false"
            color="#67c23a"
          />
        </div>
        
        <div class="stat-item">
          <div class="stat-value">{{ getTotalFeedback() }}</div>
          <div class="stat-label">反馈数量</div>
        </div>
      </div>
    </div>

    <div class="feedback-distribution">
      <h5>用户反馈分布</h5>
      <div class="feedback-chart">
        <div class="chart-bar">
          <div class="bar-segment positive" :style="{ width: `${feedbackStats.positive}%` }">
            <span>{{ feedbackStats.positive }}%</span>
          </div>
          <div class="bar-segment neutral" :style="{ width: `${feedbackStats.neutral}%` }">
            <span>{{ feedbackStats.neutral }}%</span>
          </div>
          <div class="bar-segment negative" :style="{ width: `${feedbackStats.negative}%` }">
            <span>{{ feedbackStats.negative }}%</span>
          </div>
        </div>
        <div class="chart-legend">
          <div class="legend-item">
            <div class="legend-color positive"></div>
            <span>积极反馈</span>
          </div>
          <div class="legend-item">
            <div class="legend-color neutral"></div>
            <span>中性反馈</span>
          </div>
          <div class="legend-item">
            <div class="legend-color negative"></div>
            <span>消极反馈</span>
          </div>
        </div>
      </div>
    </div>

    <div class="contribution-section">
      <h5>贡献训练数据</h5>
      <p class="contribution-description">
        您的使用数据将帮助AI系统变得更加智能和准确。我们严格保护您的隐私，仅使用匿名化数据用于模型训练。
      </p>
      
      <div class="contribution-options">
        <el-checkbox 
          v-model="contributionSettings.anonymous_usage"
          @change="updateContributionSettings"
        >
          允许匿名使用数据分析
        </el-checkbox>
        <el-checkbox 
          v-model="contributionSettings.feedback_data"
          @change="updateContributionSettings"
        >
          贡献反馈和评分数据
        </el-checkbox>
        <el-checkbox 
          v-model="contributionSettings.interaction_patterns"
          @change="updateContributionSettings"
        >
          分享交互模式数据
        </el-checkbox>
      </div>
    </div>

    <div class="model-updates">
      <h5>模型更新历史</h5>
      <div class="update-timeline">
        <div 
          v-for="update in modelUpdates"
          :key="update.id"
          class="update-item"
        >
          <div class="update-date">{{ formatDate(update.date) }}</div>
          <div class="update-content">
            <h6>{{ update.title }}</h6>
            <p>{{ update.description }}</p>
            <div class="update-improvements">
              <el-tag 
                v-for="improvement in update.improvements"
                :key="improvement"
                size="small"
                type="success"
              >
                {{ improvement }}
              </el-tag>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="privacy-notice">
      <el-alert
        title="隐私保护说明"
        type="info"
        :closable="false"
      >
        <template #default>
          <ul>
            <li>所有训练数据都经过严格的匿名化处理</li>
            <li>不会收集或存储任何个人敏感信息</li>
            <li>您可以随时修改数据贡献设置</li>
            <li>训练数据仅用于改善AI系统性能</li>
          </ul>
        </template>
      </el-alert>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'

// Props
const props = defineProps<{
  trainingProgress: any
  modelPerformance: any
  feedbackStats: any
}>()

// Emits
const emit = defineEmits<{
  'contribute-data': [data: any]
}>()

// 响应式数据
const contributionSettings = ref({
  anonymous_usage: true,
  feedback_data: true,
  interaction_patterns: false
})

const modelUpdates = ref([
  {
    id: '1',
    date: '2024-01-15',
    title: '推荐算法优化',
    description: '基于用户反馈优化了学习路径推荐算法，提高了匹配准确性',
    improvements: ['准确率提升8%', '响应速度优化', '个性化增强']
  },
  {
    id: '2', 
    date: '2024-01-08',
    title: '资源推荐改进',
    description: '增强了资源推荐的多样性和相关性',
    improvements: ['多样性提升', '相关性优化', '用户满意度提高']
  }
])

// 计算属性
const getTotalFeedback = (): number => {
  return props.feedbackStats.positive + props.feedbackStats.neutral + props.feedbackStats.negative
}

// 方法
const getProgressColor = (progress: number): string => {
  if (progress >= 90) return '#67c23a'
  if (progress >= 70) return '#e6a23c'
  return '#f56c6c'
}

const formatDate = (date: string): string => {
  return new Intl.DateTimeFormat('zh-CN', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  }).format(new Date(date))
}

const updateContributionSettings = () => {
  emit('contribute-data', contributionSettings.value)
  ElMessage.success('数据贡献设置已更新')
}
</script>

<style scoped>
.ai-training-data {
  padding: 16px;
}

.training-overview {
  margin-bottom: 32px;
}

.overview-stats {
  display: flex;
  gap: 32px;
}

.stat-item {
  flex: 1;
  text-align: center;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #409eff;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 12px;
}

.feedback-distribution,
.contribution-section,
.model-updates {
  margin-bottom: 32px;
}

.feedback-distribution h5,
.contribution-section h5,
.model-updates h5 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.feedback-chart {
  margin-top: 16px;
}

.chart-bar {
  display: flex;
  height: 40px;
  border-radius: 20px;
  overflow: hidden;
  background: #f0f0f0;
  margin-bottom: 16px;
}

.bar-segment {
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 12px;
  font-weight: 600;
  transition: width 0.3s ease;
}

.bar-segment.positive {
  background: #67c23a;
}

.bar-segment.neutral {
  background: #e6a23c;
}

.bar-segment.negative {
  background: #f56c6c;
}

.chart-legend {
  display: flex;
  gap: 24px;
  justify-content: center;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 2px;
}

.legend-color.positive {
  background: #67c23a;
}

.legend-color.neutral {
  background: #e6a23c;
}

.legend-color.negative {
  background: #f56c6c;
}

.contribution-description {
  color: #666;
  line-height: 1.6;
  margin-bottom: 16px;
}

.contribution-options {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.update-timeline {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.update-item {
  display: flex;
  gap: 16px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}

.update-date {
  font-size: 12px;
  color: #666;
  white-space: nowrap;
  min-width: 80px;
}

.update-content {
  flex: 1;
}

.update-content h6 {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
}

.update-content p {
  margin: 0 0 12px 0;
  font-size: 13px;
  color: #666;
  line-height: 1.5;
}

.update-improvements {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.privacy-notice {
  margin-top: 24px;
}

.privacy-notice ul {
  margin: 0;
  padding-left: 20px;
  line-height: 1.6;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .overview-stats {
    flex-direction: column;
    gap: 20px;
  }
  
  .chart-legend {
    flex-direction: column;
    gap: 12px;
  }
  
  .update-item {
    flex-direction: column;
    gap: 8px;
  }
  
  .update-date {
    min-width: auto;
  }
}
</style>