<template>
  <div class="health-overview">
    <div class="health-score-card">
      <div class="score-header">
        <h4>项目健康度</h4>
        <el-button 
          @click="$emit('refresh')"
          type="primary"
          size="small"
          :loading="refreshing"
        >
          <el-icon><Refresh /></el-icon>
          刷新数据
        </el-button>
      </div>
      
      <div class="score-content">
        <div class="main-score">
          <el-progress 
            type="dashboard"
            :percentage="healthMetrics.overallHealth"
            :width="120"
            :color="getHealthColor(healthMetrics.overallHealth)"
          />
          <div class="score-label">
            <span class="score-text">{{ getHealthStatus(healthMetrics.overallHealth) }}</span>
            <span class="score-desc">{{ getHealthDescription(healthMetrics.overallHealth) }}</span>
          </div>
        </div>
        
        <div class="sub-scores">
          <div class="score-item">
            <div class="score-icon engagement">📊</div>
            <div class="score-info">
              <div class="score-name">参与度</div>
              <div class="score-value">{{ engagementScore }}%</div>
            </div>
          </div>
          
          <div class="score-item">
            <div class="score-icon progress">🎯</div>
            <div class="score-info">
              <div class="score-name">进度</div>
              <div class="score-value">{{ progressScore }}%</div>
            </div>
          </div>
          
          <div class="score-item">
            <div class="score-icon collaboration">🤝</div>
            <div class="score-info">
              <div class="score-name">协作</div>
              <div class="score-value">{{ collaborationScore }}%</div>
            </div>
          </div>
          
          <div class="score-item">
            <div class="score-icon learning">🧠</div>
            <div class="score-info">
              <div class="score-name">学习</div>
              <div class="score-value">{{ learningScore }}%</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Refresh } from '@element-plus/icons-vue'
import type { ProjectHealthMetrics } from '@/types'

// Props
const props = defineProps<{
  healthMetrics: ProjectHealthMetrics
  refreshing?: boolean
}>()

// Emits
defineEmits<{
  refresh: []
}>()

// 计算属性
const engagementScore = computed(() => {
  return Math.round(
    (props.healthMetrics.engagement.activeStudents / props.healthMetrics.engagement.totalStudents) * 100
  )
})

const progressScore = computed(() => {
  return Math.round(
    (props.healthMetrics.progress.onTimeCompletion + 
     props.healthMetrics.progress.qualityScore) / 2
  )
})

const collaborationScore = computed(() => {
  return Math.round(
    (props.healthMetrics.collaboration.teamworkScore + 
     props.healthMetrics.collaboration.communicationFrequency + 
     (100 - props.healthMetrics.collaboration.conflictLevel) + 
     props.healthMetrics.collaboration.leadershipDistribution) / 4
  )
})

const learningScore = computed(() => {
  const objectiveAvg = Object.values(props.healthMetrics.learning.objectiveAchievement)
    .reduce((sum, val) => sum + val, 0) / Object.keys(props.healthMetrics.learning.objectiveAchievement).length
    
  return Math.round(
    (objectiveAvg + 
     props.healthMetrics.learning.knowledgeRetention + 
     props.healthMetrics.learning.transferability) / 3
  )
})

// 方法
const getHealthColor = (score: number) => {
  if (score >= 80) return '#67c23a'
  if (score >= 60) return '#e6a23c'
  return '#f56c6c'
}

const getHealthStatus = (score: number) => {
  if (score >= 80) return '健康'
  if (score >= 60) return '良好'
  return '需关注'
}

const getHealthDescription = (score: number) => {
  if (score >= 80) return '项目运行状态良好'
  if (score >= 60) return '存在改进空间'
  return '建议及时干预'
}
</script>

<style scoped>
.health-overview {
  width: 100%;
}

.health-score-card {
  padding: 24px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.score-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.score-header h4 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.score-content {
  display: flex;
  gap: 40px;
  align-items: center;
}

.main-score {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.score-label {
  text-align: center;
}

.score-text {
  display: block;
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.score-desc {
  font-size: 14px;
  color: #666;
}

.sub-scores {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
  flex: 1;
}

.score-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}

.score-icon {
  font-size: 24px;
}

.score-info {
  flex: 1;
}

.score-name {
  font-size: 14px;
  color: #666;
  margin-bottom: 4px;
}

.score-value {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .score-content {
    flex-direction: column;
    gap: 24px;
  }
  
  .sub-scores {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .sub-scores {
    grid-template-columns: 1fr;
  }
}
</style>