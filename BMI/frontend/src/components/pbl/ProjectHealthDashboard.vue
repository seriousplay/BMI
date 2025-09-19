<template>
  <div class="project-health-dashboard">
    <div class="dashboard-layout">
      <!-- 健康概览 -->
      <HealthOverview 
        :health-metrics="healthMetrics" 
        :refreshing="refreshing"
        @refresh="refreshHealthData"
      />

      <!-- 详细分析组件 -->
      <div class="analysis-tabs">
        <el-tabs v-model="activeTab" type="card">
          <el-tab-pane label="参与度分析" name="engagement">
            <EngagementMetrics :metrics="healthMetrics" />
          </el-tab-pane>
          
          <el-tab-pane label="进度监控" name="progress">
            <ProgressMonitoring :metrics="healthMetrics" />
          </el-tab-pane>
          
          <el-tab-pane label="协作健康" name="collaboration">
            <CollaborationHealth :metrics="healthMetrics" />
          </el-tab-pane>
          
          <el-tab-pane label="学习成果" name="learning">
            <LearningOutcomes :metrics="healthMetrics" />
          </el-tab-pane>
          
          <el-tab-pane label="AI洞察" name="ai-insights">
            <AIInsights :metrics="healthMetrics" />
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import type { ProjectHealthMetrics } from '@/types'
import HealthOverview from './health/HealthOverview.vue'
import EngagementMetrics from './health/EngagementMetrics.vue'
import ProgressMonitoring from './health/ProgressMonitoring.vue'
import CollaborationHealth from './health/CollaborationHealth.vue'
import LearningOutcomes from './health/LearningOutcomes.vue'
import AIInsights from './health/AIInsights.vue'

// Props
const props = defineProps<{
  healthMetrics: ProjectHealthMetrics
}>()

// 响应式数据
const refreshing = ref(false)
const activeTab = ref('engagement')

// 方法

const refreshHealthData = async () => {
  refreshing.value = true
  
  try {
    // 模拟刷新健康数据
    await new Promise(resolve => setTimeout(resolve, 1500))
    // 这里可以添加实际的数据刷新逻辑
  } finally {
    refreshing.value = false
  }
}

// 生命周期
onMounted(() => {
  // 组件初始化
})
</script>

<style scoped>
.project-health-dashboard {
  padding: 24px;
}

.dashboard-layout {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.analysis-tabs {
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  overflow: hidden;
}

.analysis-tabs :deep(.el-tabs__header) {
  margin: 0;
  background: #f8f9fa;
}

.analysis-tabs :deep(.el-tabs__nav-wrap) {
  padding: 0 24px;
}

.analysis-tabs :deep(.el-tabs__content) {
  padding: 24px;
}

.analysis-tabs :deep(.el-tab-pane) {
  min-height: 600px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .project-health-dashboard {
    padding: 16px;
  }
  
  .dashboard-layout {
    gap: 16px;
  }
  
  .analysis-tabs :deep(.el-tabs__nav-wrap) {
    padding: 0 16px;
  }
  
  .analysis-tabs :deep(.el-tabs__content) {
    padding: 16px;
  }
}
</style>