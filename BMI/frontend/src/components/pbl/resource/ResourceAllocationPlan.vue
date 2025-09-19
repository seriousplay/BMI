<template>
  <div class="allocation-plan">
    <!-- 分配策略选择 -->
    <div class="strategy-selector">
      <h4>分配策略</h4>
      <el-radio-group v-model="allocationStrategy" @change="updateAllocation">
        <el-radio-button label="automatic">智能分配</el-radio-button>
        <el-radio-button label="manual">手动分配</el-radio-button>
        <el-radio-button label="balanced">均衡分配</el-radio-button>
      </el-radio-group>
    </div>

    <!-- 项目阶段时间线 -->
    <div class="timeline-view">
      <h4>项目时间线</h4>
      <div class="timeline-container">
        <div 
          v-for="phase in projectPhases"
          :key="phase.id"
          class="phase-bar"
          :style="getPhaseStyle(phase)"
        >
          <div class="phase-content">
            <span class="phase-name">{{ phase.name }}</span>
            <span class="phase-duration">{{ phase.duration }}天</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 资源分配表 -->
    <div class="allocation-table">
      <h4>资源分配详情</h4>
      <el-table :data="allocationData" style="width: 100%" border>
        <el-table-column prop="resource.name" label="资源名称" width="200">
          <template #default="{ row }">
            <div class="resource-info">
              <el-tag :type="getResourceTypeColor(row.resource.type)" size="small">
                {{ getResourceTypeName(row.resource.type) }}
              </el-tag>
              <span class="resource-name">{{ row.resource.name }}</span>
            </div>
          </template>
        </el-table-column>
        
        <el-table-column prop="phase" label="使用阶段" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ getPhaseLabel(row.phase) }}</el-tag>
          </template>
        </el-table-column>
        
        <el-table-column prop="startDate" label="开始时间" width="120" />
        <el-table-column prop="endDate" label="结束时间" width="120" />
        
        <el-table-column prop="quantity" label="数量" width="80" align="center">
          <template #default="{ row }">
            <el-input-number
              v-model="row.quantity"
              :min="1"
              :max="row.resource.quantity"
              size="small"
              @change="validateAllocation"
            />
          </template>
        </el-table-column>
        
        <el-table-column prop="utilization" label="利用率" width="100" align="center">
          <template #default="{ row }">
            <el-progress
              :percentage="row.utilization"
              :color="getUtilizationColor(row.utilization)"
              :format="() => `${row.utilization}%`"
            />
          </template>
        </el-table-column>
        
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusColor(row.status)" size="small">
              {{ getStatusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row, $index }">
            <el-button-group size="small">
              <el-button type="primary" @click="editAllocation(row, $index)">
                <el-icon><Edit /></el-icon>
              </el-button>
              <el-button type="warning" @click="adjustTiming(row, $index)">
                <el-icon><Clock /></el-icon>
              </el-button>
              <el-button type="danger" @click="removeAllocation($index)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </el-button-group>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 冲突检测和建议 -->
    <div class="conflict-detection" v-if="conflicts.length > 0">
      <h4>资源冲突检测</h4>
      <el-alert
        v-for="conflict in conflicts"
        :key="conflict.id"
        :title="conflict.title"
        :description="conflict.description"
        type="warning"
        show-icon
        closable
        style="margin-bottom: 12px;"
      >
        <template #default>
          <div class="conflict-actions">
            <el-button type="primary" size="small" @click="resolveConflict(conflict)">
              智能调整
            </el-button>
            <el-button size="small" @click="ignoreConflict(conflict.id)">
              忽略
            </el-button>
          </div>
        </template>
      </el-alert>
    </div>

    <!-- 资源使用统计 -->
    <div class="usage-statistics">
      <h4>资源使用统计</h4>
      <el-row :gutter="20">
        <el-col :span="8">
          <div class="stat-card">
            <div class="stat-value">{{ totalAllocations }}</div>
            <div class="stat-label">总分配数</div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stat-card">
            <div class="stat-value">{{ averageUtilization }}%</div>
            <div class="stat-label">平均利用率</div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stat-card">
            <div class="stat-value">{{ conflictCount }}</div>
            <div class="stat-label">冲突数量</div>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- AI建议 -->
    <div class="ai-suggestions" v-if="suggestions.length > 0">
      <h4>AI优化建议</h4>
      <el-card 
        v-for="suggestion in suggestions"
        :key="suggestion.id"
        class="suggestion-card"
        shadow="hover"
      >
        <template #header>
          <div class="suggestion-header">
            <el-icon><Lightbulb /></el-icon>
            <span>{{ suggestion.title }}</span>
          </div>
        </template>
        <p>{{ suggestion.description }}</p>
        <div class="suggestion-actions">
          <el-button type="primary" size="small" @click="applySuggestion(suggestion)">
            应用建议
          </el-button>
          <el-button size="small" @click="dismissSuggestion(suggestion.id)">
            忽略
          </el-button>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Edit, Delete, Clock, Lightbulb } from '@element-plus/icons-vue'
import type { ProjectResource } from '@/types'

// Props
const props = defineProps<{
  project: any
  resources: ProjectResource[]
}>()

// 响应式数据
const allocationStrategy = ref('automatic')
const allocationData = ref<any[]>([])
const conflicts = ref<any[]>([])
const suggestions = ref<any[]>([])

// 项目阶段数据
const projectPhases = ref([
  { id: 'planning', name: '规划阶段', duration: 7, startDate: '2024-01-01', color: '#409eff' },
  { id: 'research', name: '研究阶段', duration: 14, startDate: '2024-01-08', color: '#67c23a' },
  { id: 'development', name: '开发阶段', duration: 21, startDate: '2024-01-22', color: '#e6a23c' },
  { id: 'testing', name: '测试阶段', duration: 10, startDate: '2024-02-12', color: '#f56c6c' },
  { id: 'presentation', name: '展示阶段', duration: 3, startDate: '2024-02-22', color: '#909399' }
])

// 计算属性
const totalAllocations = computed(() => allocationData.value.length)

const averageUtilization = computed(() => {
  if (allocationData.value.length === 0) return 0
  const total = allocationData.value.reduce((sum, item) => sum + item.utilization, 0)
  return Math.round(total / allocationData.value.length)
})

const conflictCount = computed(() => conflicts.value.length)

// 方法
const getPhaseStyle = (phase: any) => {
  return {
    background: `linear-gradient(90deg, ${phase.color}, ${phase.color}99)`,
    width: `${(phase.duration / 45) * 100}%` // 45天总工期
  }
}

const getResourceTypeColor = (type: string): string => {
  const colors = {
    learning: 'success',
    tools: 'primary',
    human: 'warning',
    space: 'info'
  }
  return colors[type] || 'default'
}

const getResourceTypeName = (type: string): string => {
  const names = {
    learning: '学习材料',
    tools: '工具软件',
    human: '人力资源',
    space: '物理空间'
  }
  return names[type] || type
}

const getPhaseLabel = (phaseId: string): string => {
  const phase = projectPhases.value.find(p => p.id === phaseId)
  return phase ? phase.name : phaseId
}

const getUtilizationColor = (utilization: number): string => {
  if (utilization >= 90) return '#f56c6c'
  if (utilization >= 70) return '#e6a23c'
  return '#67c23a'
}

const getStatusColor = (status: string): string => {
  const colors = {
    allocated: 'success',
    pending: 'warning',
    conflict: 'danger',
    available: 'info'
  }
  return colors[status] || 'default'
}

const getStatusLabel = (status: string): string => {
  const labels = {
    allocated: '已分配',
    pending: '待分配',
    conflict: '冲突',
    available: '可用'
  }
  return labels[status] || status
}

const updateAllocation = () => {
  // 根据策略重新计算分配
  generateAllocationData()
}

const generateAllocationData = () => {
  // 生成示例分配数据
  allocationData.value = [
    {
      resource: props.resources[0],
      phase: 'research',
      startDate: '2024-01-08',
      endDate: '2024-01-15',
      quantity: 5,
      utilization: 83,
      status: 'allocated'
    },
    {
      resource: props.resources[1],
      phase: 'development',
      startDate: '2024-01-22',
      endDate: '2024-02-05',
      quantity: 3,
      utilization: 60,
      status: 'pending'
    }
  ]
  
  detectConflicts()
  generateSuggestions()
}

const detectConflicts = () => {
  // 检测资源冲突
  conflicts.value = [
    {
      id: 'conflict-1',
      title: '物理实验室时间冲突',
      description: '物理实验室在1月25日-30日被两个活动同时预约'
    }
  ]
}

const generateSuggestions = () => {
  // 生成AI建议
  suggestions.value = [
    {
      id: 'suggestion-1',
      title: '优化人力资源分配',
      description: '建议将项目导师的工作时间调整到研究阶段的前半段，可以提高整体效率'
    }
  ]
}

const editAllocation = (allocation: any, index: number) => {
  // 编辑分配
  console.log('编辑分配:', allocation)
}

const adjustTiming = (allocation: any, index: number) => {
  // 调整时间
  console.log('调整时间:', allocation)
}

const removeAllocation = (index: number) => {
  allocationData.value.splice(index, 1)
  validateAllocation()
}

const validateAllocation = () => {
  // 验证分配有效性
  detectConflicts()
}

const resolveConflict = (conflict: any) => {
  // 智能解决冲突
  console.log('解决冲突:', conflict)
}

const ignoreConflict = (conflictId: string) => {
  conflicts.value = conflicts.value.filter(c => c.id !== conflictId)
}

const applySuggestion = (suggestion: any) => {
  // 应用建议
  console.log('应用建议:', suggestion)
}

const dismissSuggestion = (suggestionId: string) => {
  suggestions.value = suggestions.value.filter(s => s.id !== suggestionId)
}

// 生命周期
onMounted(() => {
  generateAllocationData()
})
</script>

<style scoped>
.allocation-plan {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.strategy-selector h4,
.timeline-view h4,
.allocation-table h4,
.conflict-detection h4,
.usage-statistics h4,
.ai-suggestions h4 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.timeline-container {
  position: relative;
  height: 60px;
  background: #f8f9fa;
  border-radius: 8px;
  overflow: hidden;
}

.phase-bar {
  position: absolute;
  height: 100%;
  display: flex;
  align-items: center;
  padding: 0 12px;
  color: white;
  font-size: 12px;
  font-weight: 500;
}

.phase-content {
  display: flex;
  flex-direction: column;
}

.phase-name {
  font-weight: 600;
}

.phase-duration {
  font-size: 11px;
  opacity: 0.9;
}

.resource-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.resource-name {
  font-weight: 500;
}

.conflict-actions {
  margin-top: 8px;
  display: flex;
  gap: 8px;
}

.usage-statistics {
  background: #f8f9fa;
  padding: 20px;
  border-radius: 12px;
}

.stat-card {
  text-align: center;
  padding: 16px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #409eff;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

.suggestion-card {
  margin-bottom: 16px;
}

.suggestion-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.suggestion-actions {
  margin-top: 12px;
  display: flex;
  gap: 8px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .allocation-plan {
    gap: 16px;
  }
  
  .strategy-selector .el-radio-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  
  .timeline-container {
    height: 80px;
  }
  
  .phase-bar {
    font-size: 11px;
    padding: 0 8px;
  }
  
  .usage-statistics .el-row {
    gap: 8px;
  }
  
  .stat-card {
    margin-bottom: 8px;
  }
}
</style>