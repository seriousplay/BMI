<template>
  <div class="intelligent-teaching-suggestions">
    <!-- 标题和控制区域 -->
    <div class="suggestions-header">
      <div class="header-left">
        <h3>
          <el-icon><BulbIcon /></el-icon>
          智能教学建议
        </h3>
        <p class="subtitle">基于AI分析为您生成个性化教学优化方案</p>
      </div>
      <div class="header-right">
        <el-button-group>
          <el-button 
            :type="activeTab === 'recommendations' ? 'primary' : ''" 
            @click="activeTab = 'recommendations'"
            size="small"
          >
            推荐建议
          </el-button>
          <el-button 
            :type="activeTab === 'analytics' ? 'primary' : ''" 
            @click="activeTab = 'analytics'"
            size="small"
          >
            分析报告
          </el-button>
          <el-button 
            :type="activeTab === 'settings' ? 'primary' : ''" 
            @click="activeTab = 'settings'"
            size="small"
          >
            个性设置
          </el-button>
        </el-button-group>
        <el-button 
          type="primary" 
          @click="refreshSuggestions" 
          :loading="loading"
          size="small"
          style="margin-left: 12px;"
        >
          <el-icon><Refresh /></el-icon>
          刷新建议
        </el-button>
      </div>
    </div>

    <!-- 推荐建议面板 -->
    <div v-if="activeTab === 'recommendations'" class="recommendations-panel">
      <!-- 快速筛选 -->
      <div class="filter-bar">
        <el-space>
          <el-text>筛选建议：</el-text>
          <el-tag 
            v-for="filter in availableFilters" 
            :key="filter.value"
            :class="{ active: selectedFilters.includes(filter.value) }"
            :type="selectedFilters.includes(filter.value) ? 'primary' : ''"
            size="small"
            @click="toggleFilter(filter.value)"
            style="cursor: pointer;"
          >
            {{ filter.label }}
          </el-tag>
        </el-space>
      </div>

      <!-- 建议卡片列表 -->
      <div class="suggestions-grid" v-loading="loading">
        <div v-if="filteredSuggestions.length === 0 && !loading" class="empty-state">
          <el-empty description="暂无符合条件的建议">
            <el-button type="primary" @click="refreshSuggestions">
              重新生成建议
            </el-button>
          </el-empty>
        </div>
        
        <el-card 
          v-for="suggestion in filteredSuggestions"
          :key="suggestion.id"
          class="suggestion-card"
          :class="`priority-${suggestion.priority}`"
          shadow="hover"
        >
          <template #header>
            <div class="card-header">
              <div class="title-section">
                <h4>{{ suggestion.title }}</h4>
                <el-tag 
                  :type="getPriorityColor(suggestion.priority)" 
                  size="small"
                >
                  {{ getPriorityText(suggestion.priority) }}
                </el-tag>
              </div>
              <div class="confidence-score">
                <el-tooltip content="AI置信度" placement="top">
                  <div class="confidence-bar">
                    <div 
                      class="confidence-fill" 
                      :style="{ width: `${suggestion.confidence * 100}%` }"
                    ></div>
                    <span class="confidence-text">{{ Math.round(suggestion.confidence * 100) }}%</span>
                  </div>
                </el-tooltip>
              </div>
            </div>
          </template>
          
          <div class="card-content">
            <p class="description">{{ suggestion.description }}</p>
            
            <!-- 预期影响 -->
            <div class="impact-section">
              <el-icon><TrendCharts /></el-icon>
              <span class="impact-text">预期效果：{{ suggestion.impact }}</span>
            </div>
            
            <!-- 行动步骤 -->
            <div class="action-section" v-if="suggestion.actionItems?.length > 0">
              <h5>
                <el-icon><List /></el-icon>
                具体行动步骤：
              </h5>
              <ul class="action-list">
                <li v-for="(action, index) in suggestion.actionItems" :key="index">
                  {{ action }}
                </li>
              </ul>
            </div>
            
            <!-- 目标学生 -->
            <div v-if="suggestion.targetStudents?.length > 0" class="target-students">
              <el-icon><UserFilled /></el-icon>
              <span>目标学生：</span>
              <el-tag 
                v-for="student in suggestion.targetStudents" 
                :key="student"
                size="small"
                style="margin-left: 4px;"
              >
                {{ student }}
              </el-tag>
            </div>
          </div>
          
          <template #footer>
            <div class="card-actions">
              <el-button 
                type="primary" 
                size="small" 
                @click="applySuggestion(suggestion)"
              >
                <el-icon><Check /></el-icon>
                采纳建议
              </el-button>
              <el-button 
                size="small" 
                @click="viewDetails(suggestion)"
              >
                <el-icon><View /></el-icon>
                详细分析
              </el-button>
              <el-button 
                size="small" 
                @click="ignoreSuggestion(suggestion)"
              >
                <el-icon><Close /></el-icon>
                暂时忽略
              </el-button>
            </div>
          </template>
        </el-card>
      </div>
    </div>

    <!-- 分析报告面板 -->
    <div v-if="activeTab === 'analytics'" class="analytics-panel">
      <div class="analytics-grid">
        <!-- 教学效果总览 -->
        <el-card class="analytics-card" header="教学效果总览">
          <div class="metrics-grid">
            <div class="metric-item" v-for="metric in teachingMetrics" :key="metric.name">
              <div class="metric-label">{{ metric.name }}</div>
              <div class="metric-value">{{ metric.value }}%</div>
              <div class="metric-trend" :class="metric.trend > 0 ? 'positive' : 'negative'">
                <el-icon>
                  <ArrowUp v-if="metric.trend > 0" />
                  <ArrowDown v-else />
                </el-icon>
                {{ Math.abs(metric.trend) }}%
              </div>
            </div>
          </div>
        </el-card>
        
        <!-- AI建议采纳情况 -->
        <el-card class="analytics-card" header="建议采纳统计">
          <div class="adoption-stats">
            <div class="stat-item">
              <span class="stat-label">总建议数</span>
              <span class="stat-value">{{ adoptionStats.total }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">已采纳</span>
              <span class="stat-value adopted">{{ adoptionStats.adopted }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">采纳率</span>
              <span class="stat-value">{{ adoptionRate }}%</span>
            </div>
          </div>
        </el-card>
        
        <!-- 建议类型分布 -->
        <el-card class="analytics-card" header="建议类型分析">
          <div class="type-distribution">
            <div v-for="type in suggestionTypes" :key="type.name" class="type-item">
              <div class="type-header">
                <span class="type-name">{{ type.name }}</span>
                <span class="type-count">{{ type.count }}</span>
              </div>
              <div class="type-bar">
                <div 
                  class="type-fill" 
                  :style="{ width: `${(type.count / totalSuggestions) * 100}%` }"
                ></div>
              </div>
            </div>
          </div>
        </el-card>
      </div>
    </div>

    <!-- 个性设置面板 -->
    <div v-if="activeTab === 'settings'" class="settings-panel">
      <el-form :model="settings" label-width="120px">
        <el-card header="AI分析偏好">
          <el-form-item label="分析频率">
            <el-radio-group v-model="settings.analysisFrequency">
              <el-radio label="realtime">实时分析</el-radio>
              <el-radio label="daily">每日分析</el-radio>
              <el-radio label="weekly">每周分析</el-radio>
            </el-radio-group>
          </el-form-item>
          
          <el-form-item label="关注重点">
            <el-checkbox-group v-model="settings.focusAreas">
              <el-checkbox label="engagement">学生参与度</el-checkbox>
              <el-checkbox label="performance">学习成绩</el-checkbox>
              <el-checkbox label="behavior">课堂行为</el-checkbox>
              <el-checkbox label="content">教学内容</el-checkbox>
            </el-checkbox-group>
          </el-form-item>
          
          <el-form-item label="建议风格">
            <el-select v-model="settings.suggestionStyle" placeholder="选择建议风格">
              <el-option label="详细全面" value="detailed" />
              <el-option label="简洁明了" value="concise" />
              <el-option label="实操性强" value="practical" />
            </el-select>
          </el-form-item>
          
          <el-form-item label="置信度阈值">
            <el-slider 
              v-model="settings.confidenceThreshold" 
              :min="0.5" 
              :max="1" 
              :step="0.05"
              show-stops
              show-input
            />
            <span class="threshold-hint">只显示置信度高于 {{ Math.round(settings.confidenceThreshold * 100) }}% 的建议</span>
          </el-form-item>
        </el-card>
        
        <el-card header="通知设置" style="margin-top: 16px;">
          <el-form-item label="推送通知">
            <el-switch v-model="settings.notifications.enabled" />
          </el-form-item>
          
          <el-form-item label="紧急建议提醒" v-if="settings.notifications.enabled">
            <el-switch v-model="settings.notifications.urgent" />
          </el-form-item>
          
          <el-form-item label="每日摘要" v-if="settings.notifications.enabled">
            <el-switch v-model="settings.notifications.dailySummary" />
          </el-form-item>
        </el-card>
        
        <div class="settings-actions">
          <el-button type="primary" @click="saveSettings">
            保存设置
          </el-button>
          <el-button @click="resetSettings">
            恢复默认
          </el-button>
        </div>
      </el-form>
    </div>

    <!-- 建议详情对话框 -->
    <el-dialog 
      v-model="showDetailDialog" 
      :title="`建议详情 - ${selectedSuggestion?.title}`"
      width="50%"
      destroy-on-close
    >
      <div v-if="selectedSuggestion" class="suggestion-details">
        <!-- 详细描述 -->
        <div class="detail-section">
          <h4>详细描述</h4>
          <p>{{ selectedSuggestion.description }}</p>
        </div>
        
        <!-- AI分析过程 -->
        <div class="detail-section">
          <h4>AI分析过程</h4>
          <div class="analysis-process">
            <el-steps :active="3" finish-status="success">
              <el-step title="数据收集" description="收集学生行为、成绩等数据" />
              <el-step title="模式识别" description="识别学习模式和问题点" />
              <el-step title="方案生成" description="基于最佳实践生成建议" />
              <el-step title="效果预测" description="预测实施效果和风险评估" />
            </el-steps>
          </div>
        </div>
        
        <!-- 实施计划 -->
        <div class="detail-section">
          <h4>实施计划</h4>
          <el-timeline>
            <el-timeline-item 
              v-for="(step, index) in implementationPlan" 
              :key="index"
              :timestamp="`第${index + 1}步`"
            >
              <p><strong>{{ step.title }}</strong></p>
              <p>{{ step.description }}</p>
              <p><small>预计用时：{{ step.duration }}</small></p>
            </el-timeline-item>
          </el-timeline>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="showDetailDialog = false">关闭</el-button>
        <el-button type="primary" @click="applySuggestion(selectedSuggestion!)">
          立即实施
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  BulbIcon, Refresh, TrendCharts, List, UserFilled, 
  Check, View, Close, ArrowUp, ArrowDown
} from '@element-plus/icons-vue'
import type { AIRecommendation } from '@/services/aiService'
import { aiService } from '@/services/aiService'

// 组件属性
const props = defineProps<{
  teacherId: string
  classId?: string
}>()

// 组件事件
const emit = defineEmits<{
  'suggestion-applied': [suggestion: AIRecommendation]
  'settings-updated': [settings: any]
}>()

// 响应式数据
const activeTab = ref<'recommendations' | 'analytics' | 'settings'>('recommendations')
const loading = ref(false)
const suggestions = ref<AIRecommendation[]>([])
const selectedSuggestion = ref<AIRecommendation>()
const showDetailDialog = ref(false)

// 筛选相关
const selectedFilters = ref<string[]>([])
const availableFilters = ref([
  { label: '高优先级', value: 'high' },
  { label: '中优先级', value: 'medium' },
  { label: '低优先级', value: 'low' },
  { label: '教学方法', value: 'teaching' },
  { label: '内容创作', value: 'content' },
  { label: '学生干预', value: 'intervention' }
])

// 设置相关
const settings = ref({
  analysisFrequency: 'daily',
  focusAreas: ['engagement', 'performance'],
  suggestionStyle: 'detailed',
  confidenceThreshold: 0.75,
  notifications: {
    enabled: true,
    urgent: true,
    dailySummary: false
  }
})

// 分析数据
const teachingMetrics = ref([
  { name: '学生参与度', value: 85, trend: 8 },
  { name: '知识掌握率', value: 78, trend: 5 },
  { name: '作业完成率', value: 82, trend: -2 },
  { name: '课堂活跃度', value: 90, trend: 12 }
])

const adoptionStats = ref({
  total: 24,
  adopted: 18,
  ignored: 4,
  pending: 2
})

const suggestionTypes = ref([
  { name: '教学方法', count: 12 },
  { name: '内容优化', count: 8 },
  { name: '学生干预', count: 4 }
])

// 计算属性
const filteredSuggestions = computed(() => {
  if (selectedFilters.value.length === 0) return suggestions.value
  
  return suggestions.value.filter(suggestion => {
    return selectedFilters.value.some(filter => 
      suggestion.priority === filter || suggestion.type === filter
    )
  })
})

const adoptionRate = computed(() => {
  if (adoptionStats.value.total === 0) return 0
  return Math.round((adoptionStats.value.adopted / adoptionStats.value.total) * 100)
})

const totalSuggestions = computed(() => {
  return suggestionTypes.value.reduce((sum, type) => sum + type.count, 0)
})

const implementationPlan = computed(() => [
  {
    title: '准备阶段',
    description: '收集所需材料和资源，制定详细实施计划',
    duration: '1-2天'
  },
  {
    title: '试点实施', 
    description: '在小范围内试行新方法，观察学生反应',
    duration: '3-5天'
  },
  {
    title: '全面推广',
    description: '将成功的方法推广到整个班级',
    duration: '1-2周'
  },
  {
    title: '效果评估',
    description: '评估实施效果，根据反馈进行调整',
    duration: '1周'
  }
])

// 方法
const refreshSuggestions = async () => {
  loading.value = true
  try {
    const classId = props.classId || 'default-class'
    suggestions.value = await aiService.getTeachingRecommendations(classId)
    ElMessage.success('建议刷新成功')
  } catch (error) {
    console.error('刷新建议失败:', error)
    ElMessage.error('刷新建议失败，请重试')
  } finally {
    loading.value = false
  }
}

const toggleFilter = (filterValue: string) => {
  const index = selectedFilters.value.indexOf(filterValue)
  if (index > -1) {
    selectedFilters.value.splice(index, 1)
  } else {
    selectedFilters.value.push(filterValue)
  }
}

const getPriorityColor = (priority: string) => {
  const colors = {
    high: 'danger',
    medium: 'warning', 
    low: 'info'
  }
  return colors[priority as keyof typeof colors] || 'info'
}

const getPriorityText = (priority: string) => {
  const texts = {
    high: '高优先级',
    medium: '中优先级',
    low: '低优先级'
  }
  return texts[priority as keyof typeof texts] || priority
}

const applySuggestion = async (suggestion: AIRecommendation) => {
  try {
    const result = await ElMessageBox.confirm(
      `确定要采纳建议 "${suggestion.title}" 吗？这将开始实施相应的教学改进计划。`,
      '确认采纳建议',
      {
        confirmButtonText: '确定采纳',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    
    if (result === 'confirm') {
      // 这里可以调用API保存采纳状态
      ElMessage.success(`已采纳建议：${suggestion.title}`)
      emit('suggestion-applied', suggestion)
      
      // 更新采纳统计
      adoptionStats.value.adopted++
      adoptionStats.value.pending--
    }
  } catch {
    // 用户取消了操作
  }
}

const viewDetails = (suggestion: AIRecommendation) => {
  selectedSuggestion.value = suggestion
  showDetailDialog.value = true
}

const ignoreSuggestion = async (suggestion: AIRecommendation) => {
  try {
    await ElMessageBox.confirm(
      `确定要忽略建议 "${suggestion.title}" 吗？`,
      '确认忽略',
      {
        confirmButtonText: '确定忽略',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    // 从列表中移除
    const index = suggestions.value.findIndex(s => s.id === suggestion.id)
    if (index > -1) {
      suggestions.value.splice(index, 1)
    }
    
    ElMessage.info(`已忽略建议：${suggestion.title}`)
    
    // 更新统计
    adoptionStats.value.ignored++
    adoptionStats.value.pending--
  } catch {
    // 用户取消了操作
  }
}

const saveSettings = () => {
  // 这里可以调用API保存设置
  ElMessage.success('设置保存成功')
  emit('settings-updated', settings.value)
}

const resetSettings = () => {
  settings.value = {
    analysisFrequency: 'daily',
    focusAreas: ['engagement', 'performance'],
    suggestionStyle: 'detailed',
    confidenceThreshold: 0.75,
    notifications: {
      enabled: true,
      urgent: true,
      dailySummary: false
    }
  }
  ElMessage.info('设置已重置为默认值')
}

// 生命周期
onMounted(() => {
  refreshSuggestions()
})
</script>

<style scoped>
.intelligent-teaching-suggestions {
  .suggestions-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 24px;
    padding: 20px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 12px;
    color: white;
    
    .header-left {
      h3 {
        margin: 0 0 8px 0;
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 20px;
      }
      
      .subtitle {
        margin: 0;
        opacity: 0.9;
        font-size: 14px;
      }
    }
    
    .header-right {
      display: flex;
      align-items: center;
    }
  }
  
  .filter-bar {
    margin-bottom: 20px;
    padding: 16px;
    background: #f8f9fa;
    border-radius: 8px;
    
    .el-tag {
      margin: 0 8px 8px 0;
      transition: all 0.3s;
      
      &.active {
        transform: scale(1.05);
      }
    }
  }
  
  .suggestions-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
    gap: 20px;
    
    .suggestion-card {
      border-radius: 12px;
      transition: transform 0.3s ease;
      
      &:hover {
        transform: translateY(-2px);
      }
      
      &.priority-high {
        border-left: 4px solid #f56565;
      }
      
      &.priority-medium {
        border-left: 4px solid #ed8936;
      }
      
      &.priority-low {
        border-left: 4px solid #4299e1;
      }
      
      .card-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        
        .title-section {
          flex: 1;
          
          h4 {
            margin: 0 0 8px 0;
            color: #2d3748;
          }
        }
        
        .confidence-score {
          margin-left: 16px;
          
          .confidence-bar {
            position: relative;
            width: 60px;
            height: 6px;
            background: #e2e8f0;
            border-radius: 3px;
            
            .confidence-fill {
              height: 100%;
              background: linear-gradient(to right, #4299e1, #48bb78);
              border-radius: 3px;
              transition: width 0.3s;
            }
            
            .confidence-text {
              position: absolute;
              top: -20px;
              right: 0;
              font-size: 12px;
              color: #666;
            }
          }
        }
      }
      
      .card-content {
        .description {
          margin-bottom: 16px;
          color: #4a5568;
          line-height: 1.6;
        }
        
        .impact-section {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-bottom: 16px;
          padding: 8px 12px;
          background: #e6fffa;
          border-radius: 6px;
          
          .impact-text {
            color: #00a69c;
            font-weight: 500;
          }
        }
        
        .action-section {
          margin-bottom: 16px;
          
          h5 {
            display: flex;
            align-items: center;
            gap: 6px;
            margin: 0 0 8px 0;
            color: #2d3748;
            font-size: 14px;
          }
          
          .action-list {
            margin: 0;
            padding-left: 20px;
            
            li {
              margin-bottom: 4px;
              color: #4a5568;
              font-size: 14px;
            }
          }
        }
        
        .target-students {
          display: flex;
          align-items: center;
          gap: 8px;
          flex-wrap: wrap;
          color: #666;
          font-size: 14px;
        }
      }
      
      .card-actions {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
      }
    }
  }
  
  .analytics-panel {
    .analytics-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 20px;
      
      .analytics-card {
        border-radius: 12px;
        
        .metrics-grid {
          display: grid;
          grid-template-columns: repeat(2, 1fr);
          gap: 16px;
          
          .metric-item {
            text-align: center;
            padding: 16px;
            background: #f7fafc;
            border-radius: 8px;
            
            .metric-label {
              font-size: 14px;
              color: #666;
              margin-bottom: 8px;
            }
            
            .metric-value {
              font-size: 24px;
              font-weight: bold;
              color: #2d3748;
              margin-bottom: 4px;
            }
            
            .metric-trend {
              font-size: 12px;
              display: flex;
              align-items: center;
              justify-content: center;
              gap: 4px;
              
              &.positive {
                color: #48bb78;
              }
              
              &.negative {
                color: #f56565;
              }
            }
          }
        }
        
        .adoption-stats {
          display: flex;
          justify-content: space-around;
          
          .stat-item {
            text-align: center;
            
            .stat-label {
              display: block;
              font-size: 14px;
              color: #666;
              margin-bottom: 8px;
            }
            
            .stat-value {
              display: block;
              font-size: 24px;
              font-weight: bold;
              color: #2d3748;
              
              &.adopted {
                color: #48bb78;
              }
            }
          }
        }
        
        .type-distribution {
          .type-item {
            margin-bottom: 16px;
            
            .type-header {
              display: flex;
              justify-content: space-between;
              margin-bottom: 8px;
              
              .type-name {
                font-weight: 500;
              }
              
              .type-count {
                color: #666;
              }
            }
            
            .type-bar {
              height: 6px;
              background: #e2e8f0;
              border-radius: 3px;
              
              .type-fill {
                height: 100%;
                background: linear-gradient(to right, #667eea, #764ba2);
                border-radius: 3px;
                transition: width 0.3s;
              }
            }
          }
        }
      }
    }
  }
  
  .settings-panel {
    max-width: 600px;
    
    .threshold-hint {
      color: #666;
      font-size: 12px;
      margin-left: 12px;
    }
    
    .settings-actions {
      margin-top: 24px;
      text-align: center;
    }
  }
  
  .suggestion-details {
    .detail-section {
      margin-bottom: 24px;
      
      h4 {
        color: #2d3748;
        margin-bottom: 12px;
      }
      
      .analysis-process {
        margin: 16px 0;
      }
    }
  }
  
  .empty-state {
    grid-column: 1 / -1;
    padding: 40px;
  }
}
</style>