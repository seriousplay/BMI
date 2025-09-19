<template>
  <div class="resource-recommendation">
    <div class="recommendation-filters">
      <el-row :gutter="16">
        <el-col :span="6">
          <el-select v-model="filters.type" placeholder="资源类型">
            <el-option label="全部类型" value="all" />
            <el-option label="视频教程" value="video" />
            <el-option label="在线课程" value="course" />
            <el-option label="电子书籍" value="book" />
            <el-option label="练习题库" value="exercise" />
            <el-option label="工具软件" value="tool" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="filters.difficulty" placeholder="难度水平">
            <el-option label="全部难度" value="all" />
            <el-option label="初级" value="beginner" />
            <el-option label="中级" value="intermediate" />
            <el-option label="高级" value="advanced" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="filters.subject" placeholder="学科领域">
            <el-option label="全部学科" value="all" />
            <el-option label="数学" value="math" />
            <el-option label="科学" value="science" />
            <el-option label="语文" value="language" />
            <el-option label="艺术" value="art" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="filters.format" placeholder="内容格式">
            <el-option label="全部格式" value="all" />
            <el-option label="互动内容" value="interactive" />
            <el-option label="文本内容" value="text" />
            <el-option label="音视频" value="media" />
          </el-select>
        </el-col>
      </el-row>
    </div>

    <div class="resource-grid">
      <div 
        v-for="resource in filteredResources"
        :key="resource.id"
        class="resource-card"
        @click="selectResource(resource)"
      >
        <div class="resource-header">
          <div class="resource-type">
            <el-icon><component :is="getResourceIcon(resource.type)" /></el-icon>
            <span>{{ getResourceTypeLabel(resource.type) }}</span>
          </div>
          <div class="match-badge">
            <el-tag type="success" size="small">{{ resource.match_score }}% 匹配</el-tag>
          </div>
        </div>

        <div class="resource-content">
          <h4 class="resource-title">{{ resource.title }}</h4>
          <p class="resource-description">{{ resource.description }}</p>

          <div class="resource-meta">
            <div class="meta-item">
              <el-rate 
                v-model="resource.rating" 
                disabled 
                show-score 
                text-color="#ff9900"
                score-template="{value}"
              />
            </div>
            <div class="meta-item">
              <el-icon><User /></el-icon>
              <span>{{ resource.user_count || 'N/A' }}+ 用户</span>
            </div>
            <div class="meta-item" v-if="resource.duration">
              <el-icon><Clock /></el-icon>
              <span>{{ resource.duration }}</span>
            </div>
          </div>

          <div class="resource-tags">
            <el-tag
              v-for="tag in resource.tags"
              :key="tag"
              size="small"
              type="info"
            >
              {{ tag }}
            </el-tag>
          </div>

          <div class="ai-analysis" v-if="resource.ai_analysis">
            <h5>AI分析</h5>
            <p>{{ resource.ai_analysis }}</p>
          </div>
        </div>

        <div class="resource-actions">
          <el-button type="primary" size="small" @click.stop="applyResource(resource)">
            使用资源
          </el-button>
          <el-button size="small" @click.stop="saveResource(resource)">
            收藏
          </el-button>
          <el-button size="small" @click.stop="previewResource(resource)">
            预览
          </el-button>
        </div>
      </div>
    </div>

    <!-- 资源详情对话框 -->
    <el-dialog
      v-model="showResourceDetail"
      :title="selectedResource?.title"
      width="700px"
    >
      <div v-if="selectedResource" class="resource-detail">
        <div class="detail-overview">
          <div class="overview-image">
            <img 
              :src="selectedResource.thumbnail || '/placeholder-image.jpg'"
              :alt="selectedResource.title"
            />
          </div>
          <div class="overview-info">
            <div class="resource-rating">
              <el-rate 
                v-model="selectedResource.rating" 
                disabled 
                show-score 
                text-color="#ff9900"
                score-template="{value} 分"
              />
              <span class="review-count">({{ selectedResource.review_count || 0 }} 评价)</span>
            </div>
            <div class="resource-stats">
              <div class="stat-item">
                <span class="stat-value">{{ selectedResource.match_score }}%</span>
                <span class="stat-label">匹配度</span>
              </div>
              <div class="stat-item">
                <span class="stat-value">{{ selectedResource.user_count || 'N/A' }}</span>
                <span class="stat-label">使用者</span>
              </div>
              <div class="stat-item" v-if="selectedResource.completion_rate">
                <span class="stat-value">{{ selectedResource.completion_rate }}%</span>
                <span class="stat-label">完成率</span>
              </div>
            </div>
          </div>
        </div>

        <div class="detail-description">
          <h5>资源描述</h5>
          <p>{{ selectedResource.description }}</p>
          <div v-if="selectedResource.features" class="features-list">
            <h6>主要特色:</h6>
            <ul>
              <li v-for="feature in selectedResource.features" :key="feature">
                {{ feature }}
              </li>
            </ul>
          </div>
        </div>

        <div class="detail-ai-recommendation">
          <h5>AI个性化建议</h5>
          <div class="ai-suggestion-card">
            <div class="suggestion-content">
              <p>{{ getPersonalizedRecommendation(selectedResource) }}</p>
            </div>
            <div class="suggestion-tips">
              <h6>使用建议:</h6>
              <ul>
                <li v-for="tip in getUsageTips(selectedResource)" :key="tip">
                  {{ tip }}
                </li>
              </ul>
            </div>
          </div>
        </div>

        <div class="detail-learning-path" v-if="selectedResource.related_resources">
          <h5>相关学习路径</h5>
          <div class="related-resources">
            <div 
              v-for="related in selectedResource.related_resources.slice(0, 3)"
              :key="related.id"
              class="related-item"
            >
              <span>{{ related.title }}</span>
              <el-tag size="small" type="info">{{ related.type }}</el-tag>
            </div>
          </div>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="showResourceDetail = false">关闭</el-button>
        <el-button type="primary" @click="confirmResourceSelection">
          使用此资源
        </el-button>
      </template>
    </el-dialog>

    <!-- AI智能推荐面板 -->
    <div class="ai-recommendations-panel">
      <h4>AI智能推荐</h4>
      <div class="smart-suggestions">
        <div class="suggestion-category">
          <h5>基于学习目标</h5>
          <div class="category-resources">
            <div 
              v-for="resource in getGoalBasedRecommendations()"
              :key="resource.id"
              class="mini-resource-card"
              @click="selectResource(resource)"
            >
              <div class="mini-card-content">
                <span class="mini-title">{{ resource.title }}</span>
                <el-tag size="small" type="success">{{ resource.match_score }}%</el-tag>
              </div>
            </div>
          </div>
        </div>

        <div class="suggestion-category">
          <h5>基于学习风格</h5>
          <div class="category-resources">
            <div 
              v-for="resource in getStyleBasedRecommendations()"
              :key="resource.id"
              class="mini-resource-card"
              @click="selectResource(resource)"
            >
              <div class="mini-card-content">
                <span class="mini-title">{{ resource.title }}</span>
                <el-tag size="small" type="primary">{{ resource.reason }}</el-tag>
              </div>
            </div>
          </div>
        </div>

        <div class="suggestion-category">
          <h5>热门推荐</h5>
          <div class="category-resources">
            <div 
              v-for="resource in getPopularRecommendations()"
              :key="resource.id"
              class="mini-resource-card"
              @click="selectResource(resource)"
            >
              <div class="mini-card-content">
                <span class="mini-title">{{ resource.title }}</span>
                <el-tag size="small" type="warning">热门</el-tag>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { 
  VideoPlay, Reading, Tools, DocumentCopy, 
  User, Clock 
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

// Props
const props = defineProps<{
  currentResources: any[]
  recommendedResources: any[]
  filters: any
}>()

// Emits
const emit = defineEmits<{
  'apply-resource': [resource: any]
  'save-resource': [resource: any]
}>()

// 响应式数据
const selectedResource = ref<any>(null)
const showResourceDetail = ref(false)
const filters = ref({
  type: 'all',
  difficulty: 'all',
  subject: 'all',
  format: 'all'
})

// 计算属性
const filteredResources = computed(() => {
  let resources = [...props.recommendedResources]
  
  if (filters.value.type !== 'all') {
    resources = resources.filter(r => r.type === filters.value.type)
  }
  
  if (filters.value.difficulty !== 'all') {
    resources = resources.filter(r => r.difficulty === filters.value.difficulty)
  }
  
  if (filters.value.subject !== 'all') {
    resources = resources.filter(r => r.subject === filters.value.subject)
  }
  
  if (filters.value.format !== 'all') {
    resources = resources.filter(r => r.format === filters.value.format)
  }
  
  return resources.sort((a, b) => b.match_score - a.match_score)
})

// 方法
const getResourceIcon = (type: string) => {
  const icons = {
    video: 'VideoPlay',
    course: 'Reading',
    book: 'Reading',
    exercise: 'DocumentCopy',
    tool: 'Tools'
  }
  return icons[type] || 'DocumentCopy'
}

const getResourceTypeLabel = (type: string): string => {
  const labels = {
    video: '视频教程',
    course: '在线课程',
    book: '电子书籍',
    exercise: '练习题库',
    tool: '工具软件'
  }
  return labels[type] || type
}

const selectResource = (resource: any) => {
  selectedResource.value = resource
  showResourceDetail.value = true
}

const applyResource = (resource: any) => {
  emit('apply-resource', resource)
  ElMessage.success(`已应用资源: ${resource.title}`)
}

const saveResource = (resource: any) => {
  emit('save-resource', resource)
  ElMessage.success(`已收藏资源: ${resource.title}`)
}

const previewResource = (resource: any) => {
  selectedResource.value = resource
  showResourceDetail.value = true
}

const confirmResourceSelection = () => {
  if (selectedResource.value) {
    emit('apply-resource', selectedResource.value)
    ElMessage.success(`已选择资源: ${selectedResource.value.title}`)
  }
  showResourceDetail.value = false
}

const getPersonalizedRecommendation = (resource: any): string => {
  // 基于用户档案生成个性化建议
  return `根据您的学习风格和当前项目需求，这个${getResourceTypeLabel(resource.type)}特别适合您。它的${resource.match_score}%匹配度表明内容与您的学习目标高度吻合。`
}

const getUsageTips = (resource: any): string[] => {
  const baseTips = [
    '建议结合项目实践使用',
    '定期回顾学习内容',
    '记录学习笔记和心得'
  ]
  
  if (resource.type === 'video') {
    baseTips.unshift('可以调整播放速度适应学习节奏')
  }
  
  if (resource.type === 'exercise') {
    baseTips.push('建议先尝试独立解决再查看答案')
  }
  
  return baseTips
}

const getGoalBasedRecommendations = () => {
  // 基于学习目标的推荐
  return props.recommendedResources
    .filter(r => r.match_score >= 85)
    .slice(0, 3)
}

const getStyleBasedRecommendations = () => {
  // 基于学习风格的推荐
  return props.recommendedResources
    .filter(r => r.format === 'interactive' || r.type === 'video')
    .slice(0, 3)
    .map(r => ({
      ...r,
      reason: r.format === 'interactive' ? '互动学习' : '视觉学习'
    }))
}

const getPopularRecommendations = () => {
  // 热门推荐
  return props.recommendedResources
    .filter(r => r.user_count > 1000)
    .sort((a, b) => (b.user_count || 0) - (a.user_count || 0))
    .slice(0, 3)
}
</script>

<style scoped>
.resource-recommendation {
  padding: 24px;
}

.recommendation-filters {
  margin-bottom: 24px;
}

.resource-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
}

.resource-card {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 16px;
  padding: 20px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.resource-card:hover {
  border-color: #409eff;
  box-shadow: 0 8px 24px rgba(64, 158, 255, 0.1);
}

.resource-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.resource-type {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #666;
}

.resource-title {
  margin: 0 0 12px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
  line-height: 1.4;
}

.resource-description {
  color: #666;
  line-height: 1.6;
  margin-bottom: 16px;
  font-size: 14px;
}

.resource-meta {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 16px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #666;
}

.resource-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 16px;
}

.ai-analysis {
  background: #f8f9fa;
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 16px;
}

.ai-analysis h5 {
  margin: 0 0 8px 0;
  font-size: 13px;
  font-weight: 600;
  color: #409eff;
}

.ai-analysis p {
  margin: 0;
  font-size: 12px;
  color: #666;
  line-height: 1.5;
}

.resource-actions {
  display: flex;
  gap: 8px;
}

.resource-detail {
  padding: 20px 0;
}

.detail-overview {
  display: flex;
  gap: 20px;
  margin-bottom: 24px;
}

.overview-image {
  width: 120px;
  height: 80px;
  flex-shrink: 0;
}

.overview-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 8px;
}

.overview-info {
  flex: 1;
}

.resource-rating {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.review-count {
  font-size: 12px;
  color: #666;
}

.resource-stats {
  display: flex;
  gap: 20px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 18px;
  font-weight: 600;
  color: #409eff;
}

.stat-label {
  font-size: 12px;
  color: #666;
}

.detail-description {
  margin-bottom: 24px;
}

.detail-description h5 {
  margin: 0 0 12px 0;
  font-size: 16px;
  font-weight: 600;
}

.features-list {
  margin-top: 16px;
}

.features-list h6 {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
}

.features-list ul {
  margin: 0;
  padding-left: 20px;
  line-height: 1.6;
}

.detail-ai-recommendation {
  margin-bottom: 24px;
}

.detail-ai-recommendation h5 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
}

.ai-suggestion-card {
  background: #f0f9ff;
  border: 1px solid #b3d8ff;
  border-radius: 12px;
  padding: 16px;
}

.suggestion-content p {
  margin: 0 0 16px 0;
  color: #1a1a1a;
  line-height: 1.6;
}

.suggestion-tips h6 {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
}

.suggestion-tips ul {
  margin: 0;
  padding-left: 20px;
  line-height: 1.6;
}

.detail-learning-path h5 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
}

.related-resources {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.related-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #f8f9fa;
  border-radius: 8px;
}

.ai-recommendations-panel {
  background: #f8f9fa;
  padding: 24px;
  border-radius: 16px;
}

.ai-recommendations-panel h4 {
  margin: 0 0 20px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.smart-suggestions {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.suggestion-category h5 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
  color: #409eff;
}

.category-resources {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.mini-resource-card {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.mini-resource-card:hover {
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.1);
}

.mini-card-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.mini-title {
  font-size: 13px;
  color: #1a1a1a;
  font-weight: 500;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .resource-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .recommendation-filters .el-row {
    gap: 8px;
  }
  
  .detail-overview {
    flex-direction: column;
    gap: 16px;
  }
  
  .overview-image {
    width: 100%;
    height: 120px;
  }
  
  .resource-stats {
    justify-content: space-around;
  }
}
</style>