<template>
  <div class="recommendation-history">
    <div class="history-filters">
      <el-select v-model="filterType" placeholder="推荐类型">
        <el-option label="全部类型" value="all" />
        <el-option label="学习路径" value="pathway" />
        <el-option label="资源推荐" value="resource" />
        <el-option label="优化建议" value="optimization" />
      </el-select>
      <el-select v-model="filterStatus" placeholder="状态">
        <el-option label="全部状态" value="all" />
        <el-option label="已采纳" value="accepted" />
        <el-option label="已忽略" value="ignored" />
        <el-option label="待处理" value="pending" />
      </el-select>
    </div>

    <div class="history-list">
      <div 
        v-for="item in filteredHistory"
        :key="item.id"
        class="history-item"
        :class="getStatusClass(item.status)"
      >
        <div class="item-header">
          <div class="item-title">
            <el-icon><component :is="getTypeIcon(item.type)" /></el-icon>
            <span>{{ item.title }}</span>
          </div>
          <div class="item-meta">
            <el-tag :type="getStatusColor(item.status)" size="small">
              {{ getStatusLabel(item.status) }}
            </el-tag>
            <span class="item-date">{{ formatDate(item.created_at) }}</span>
          </div>
        </div>
        
        <div class="item-content">
          <p>{{ item.description }}</p>
          
          <div class="item-rating" v-if="item.rating">
            <el-rate v-model="item.rating" disabled size="small" />
            <span class="rating-text">{{ getRatingText(item.rating) }}</span>
          </div>
        </div>
        
        <div class="item-actions">
          <el-button 
            v-if="item.status === 'pending'"
            type="primary" 
            size="small"
            @click="acceptRecommendation(item.id)"
          >
            采纳
          </el-button>
          <el-button 
            size="small"
            @click="revisitRecommendation(item.id)"
          >
            重新查看
          </el-button>
          <el-button 
            v-if="item.status === 'accepted' && !item.rating"
            size="small"
            @click="showRatingDialog(item)"
          >
            评价
          </el-button>
        </div>
      </div>
    </div>

    <!-- 评价对话框 -->
    <el-dialog v-model="showRating" title="评价推荐" width="400px">
      <div class="rating-dialog">
        <p>请为这个推荐打分并提供反馈:</p>
        <div class="rating-section">
          <el-rate v-model="currentRating" size="large" />
          <p class="rating-label">{{ getRatingText(currentRating) }}</p>
        </div>
        <el-input
          v-model="currentFeedback"
          type="textarea"
          :rows="3"
          placeholder="请分享您的使用体验和建议..."
        />
      </div>
      <template #footer>
        <el-button @click="showRating = false">取消</el-button>
        <el-button type="primary" @click="submitRating">提交评价</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'

// Props
const props = defineProps<{
  history: any[]
  feedback: any[]
}>()

// Emits
const emit = defineEmits<{
  'rate-recommendation': [rating: any]
  'revisit-recommendation': [recommendationId: string]
}>()

// 响应式数据
const filterType = ref('all')
const filterStatus = ref('all')
const showRating = ref(false)
const currentRating = ref(5)
const currentFeedback = ref('')
const ratingItem = ref<any>(null)

// 计算属性
const filteredHistory = computed(() => {
  let filtered = [...props.history]
  
  if (filterType.value !== 'all') {
    filtered = filtered.filter(item => item.type === filterType.value)
  }
  
  if (filterStatus.value !== 'all') {
    filtered = filtered.filter(item => item.status === filterStatus.value)
  }
  
  return filtered.sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
})

// 方法
const getTypeIcon = (type: string) => {
  const icons = {
    pathway: 'Route',
    resource: 'CollectionTag',
    optimization: 'TrendCharts'
  }
  return icons[type] || 'Lightbulb'
}

const getStatusClass = (status: string): string => {
  return `status-${status}`
}

const getStatusColor = (status: string): string => {
  const colors = {
    accepted: 'success',
    ignored: 'info',
    pending: 'warning'
  }
  return colors[status] || 'default'
}

const getStatusLabel = (status: string): string => {
  const labels = {
    accepted: '已采纳',
    ignored: '已忽略',
    pending: '待处理'
  }
  return labels[status] || status
}

const formatDate = (date: string): string => {
  return new Intl.DateTimeFormat('zh-CN', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  }).format(new Date(date))
}

const getRatingText = (rating: number): string => {
  const texts = {
    1: '很不满意',
    2: '不满意',
    3: '一般',
    4: '满意',
    5: '非常满意'
  }
  return texts[rating] || '未评价'
}

const acceptRecommendation = (itemId: string) => {
  // 更新推荐状态为已采纳
  const item = props.history.find(h => h.id === itemId)
  if (item) {
    item.status = 'accepted'
    ElMessage.success('已采纳推荐')
  }
}

const revisitRecommendation = (itemId: string) => {
  emit('revisit-recommendation', itemId)
}

const showRatingDialog = (item: any) => {
  ratingItem.value = item
  currentRating.value = item.rating || 5
  currentFeedback.value = ''
  showRating.value = true
}

const submitRating = () => {
  if (ratingItem.value) {
    const rating = {
      recommendationId: ratingItem.value.id,
      rating: currentRating.value,
      feedback: currentFeedback.value,
      timestamp: new Date()
    }
    
    // 更新本地评分
    ratingItem.value.rating = currentRating.value
    
    emit('rate-recommendation', rating)
    ElMessage.success('感谢您的评价!')
  }
  showRating.value = false
}
</script>

<style scoped>
.recommendation-history {
  padding: 16px;
}

.history-filters {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.history-item {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 12px;
  padding: 16px;
  transition: all 0.3s ease;
}

.history-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.status-accepted {
  border-left: 4px solid #67c23a;
}

.status-ignored {
  opacity: 0.6;
}

.status-pending {
  border-left: 4px solid #e6a23c;
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.item-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
}

.item-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.item-date {
  font-size: 12px;
  color: #999;
}

.item-content p {
  margin: 0 0 12px 0;
  color: #666;
  line-height: 1.5;
  font-size: 13px;
}

.item-rating {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.rating-text {
  font-size: 12px;
  color: #666;
}

.item-actions {
  display: flex;
  gap: 8px;
}

.rating-dialog {
  text-align: center;
}

.rating-section {
  margin: 20px 0;
}

.rating-label {
  margin: 8px 0 0 0;
  font-size: 14px;
  color: #666;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .history-filters {
    flex-direction: column;
    gap: 8px;
  }
  
  .item-header {
    flex-direction: column;
    gap: 8px;
    align-items: stretch;
  }
  
  .item-actions {
    justify-content: center;
  }
}
</style>