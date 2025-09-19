<template>
  <div class="cross-disciplinary-integration">
    <div class="integration-header">
      <h3>跨学科整合设计</h3>
      <div class="header-actions">
        <el-button type="primary" @click="generateIntegrationPlan">
          <el-icon><MagicStick /></el-icon>
          AI生成整合方案
        </el-button>
        <el-button @click="showConnectionMap = !showConnectionMap">
          <el-icon><Share /></el-icon>
          {{ showConnectionMap ? '隐藏' : '显示' }}知识连接图
        </el-button>
      </div>
    </div>

    <!-- 学科选择和权重配置 -->
    <div class="subject-configuration">
      <h4>学科配置</h4>
      <div class="subject-grid">
        <div 
          v-for="subject in availableSubjects" 
          :key="subject.id"
          class="subject-card"
          :class="{ 'selected': isSubjectSelected(subject.id) }"
          @click="toggleSubject(subject)"
        >
          <div class="subject-icon">
            <el-icon :color="subject.color">
              <component :is="subject.icon" />
            </el-icon>
          </div>
          <div class="subject-info">
            <h5>{{ subject.name }}</h5>
            <p>{{ subject.description }}</p>
          </div>
          <div class="subject-role" v-if="isSubjectSelected(subject.id)">
            <el-select 
              v-model="getSelectedSubject(subject.id).role" 
              size="small"
              @change="updateSubjectRole(subject.id, $event)"
            >
              <el-option label="主导学科" value="primary" />
              <el-option label="支撑学科" value="supporting" />
              <el-option label="拓展学科" value="extension" />
            </el-select>
          </div>
        </div>
      </div>
    </div>

    <!-- 知识连接图谱 -->
    <div class="knowledge-map" v-if="showConnectionMap">
      <h4>知识连接图谱</h4>
      <div class="map-container" ref="mapContainer">
        <KnowledgeConnectionMap 
          :subjects="selectedSubjects"
          :connections="knowledgeConnections"
          @connection-created="addConnection"
          @connection-removed="removeConnection"
        />
      </div>
    </div>

    <!-- 整合活动设计 -->
    <div class="integration-activities">
      <h4>跨学科活动设计</h4>
      <div class="activities-list">
        <div 
          v-for="(activity, index) in integrationActivities"
          :key="index"
          class="activity-card"
        >
          <div class="activity-header">
            <div class="activity-title">
              <el-input 
                v-model="activity.name" 
                placeholder="活动名称"
                size="small"
              />
              <el-tag 
                v-for="subjectId in activity.subjects"
                :key="subjectId"
                :color="getSubjectColor(subjectId)"
                size="small"
              >
                {{ getSubjectName(subjectId) }}
              </el-tag>
            </div>
            <div class="activity-actions">
              <el-button 
                type="text" 
                @click="editActivity(index)"
                :icon="Edit"
              />
              <el-button 
                type="text" 
                @click="removeActivity(index)"
                :icon="Delete"
              />
            </div>
          </div>
          
          <div class="activity-content">
            <el-form :model="activity" size="small">
              <el-form-item label="活动描述">
                <el-input
                  v-model="activity.description"
                  type="textarea"
                  :rows="2"
                  placeholder="描述这个跨学科活动的具体内容..."
                />
              </el-form-item>
              
              <el-form-item label="知识点融合">
                <el-tag
                  v-for="point in activity.knowledgePoints"
                  :key="point"
                  closable
                  @close="removeKnowledgePoint(index, point)"
                  style="margin-right: 8px; margin-bottom: 4px;"
                >
                  {{ point }}
                </el-tag>
                <el-input
                  v-if="activity.showKnowledgeInput"
                  v-model="activity.newKnowledgePoint"
                  size="small"
                  style="width: 120px;"
                  @keyup.enter="addKnowledgePoint(index)"
                  @blur="addKnowledgePoint(index)"
                />
                <el-button
                  v-else
                  size="small"
                  @click="showKnowledgeInput(index)"
                >
                  + 添加知识点
                </el-button>
              </el-form-item>
              
              <el-form-item label="评估方式">
                <el-checkbox-group v-model="activity.assessmentMethods">
                  <el-checkbox label="项目作品">项目作品</el-checkbox>
                  <el-checkbox label="报告展示">报告展示</el-checkbox>
                  <el-checkbox label="同伴评价">同伴评价</el-checkbox>
                  <el-checkbox label="过程记录">过程记录</el-checkbox>
                </el-checkbox-group>
              </el-form-item>
            </el-form>
          </div>
        </div>
        
        <el-button 
          class="add-activity-btn"
          type="dashed" 
          @click="addActivity"
        >
          <el-icon><Plus /></el-icon>
          添加跨学科活动
        </el-button>
      </div>
    </div>

    <!-- 整合效果预测 -->
    <div class="integration-analysis">
      <h4>整合效果分析</h4>
      <el-row :gutter="20">
        <el-col :span="8">
          <div class="analysis-card">
            <div class="card-header">
              <el-icon><TrendCharts /></el-icon>
              <span>知识融合度</span>
            </div>
            <div class="metric-value">{{ knowledgeFusion }}%</div>
            <el-progress :percentage="knowledgeFusion" :show-text="false" />
          </div>
        </el-col>
        <el-col :span="8">
          <div class="analysis-card">
            <div class="card-header">
              <el-icon><Connection /></el-icon>
              <span>学科关联性</span>
            </div>
            <div class="metric-value">{{ subjectConnection }}%</div>
            <el-progress :percentage="subjectConnection" :show-text="false" />
          </div>
        </el-col>
        <el-col :span="8">
          <div class="analysis-card">
            <div class="card-header">
              <el-icon><DataAnalysis /></el-icon>
              <span>实践可行性</span>
            </div>
            <div class="metric-value">{{ practicalFeasibility }}%</div>
            <el-progress :percentage="practicalFeasibility" :show-text="false" />
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- AI建议和优化 -->
    <div class="ai-recommendations" v-if="aiRecommendations.length > 0">
      <h4>AI优化建议</h4>
      <div class="recommendations-list">
        <el-card 
          v-for="recommendation in aiRecommendations"
          :key="recommendation.id"
          class="recommendation-card"
          shadow="hover"
        >
          <template #header>
            <div class="recommendation-header">
              <el-icon><Lightbulb /></el-icon>
              <span>{{ recommendation.title }}</span>
              <el-tag :type="getRecommendationTypeColor(recommendation.type)" size="small">
                {{ recommendation.type }}
              </el-tag>
            </div>
          </template>
          <p>{{ recommendation.description }}</p>
          <div class="recommendation-actions">
            <el-button type="primary" size="small" @click="applyRecommendation(recommendation)">
              应用建议
            </el-button>
            <el-button size="small" @click="dismissRecommendation(recommendation.id)">
              忽略
            </el-button>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { 
  MagicStick, Share, Edit, Delete, Plus, TrendCharts, 
  Connection, DataAnalysis, Lightbulb 
} from '@element-plus/icons-vue'
import KnowledgeConnectionMap from './integration/KnowledgeConnectionMap.vue'

// Props
const props = defineProps<{
  project?: any
}>()

// 响应式数据
const showConnectionMap = ref(false)
const selectedSubjects = ref<any[]>([])
const knowledgeConnections = ref<any[]>([])
const integrationActivities = ref<any[]>([])
const aiRecommendations = ref<any[]>([])
const mapContainer = ref()

// 可选学科数据
const availableSubjects = ref([
  {
    id: 'math',
    name: '数学',
    description: '逻辑思维与数量关系',
    icon: 'Calculator',
    color: '#409eff'
  },
  {
    id: 'science',
    name: '科学',
    description: '实验探究与科学方法',
    icon: 'Experiment',
    color: '#67c23a'
  },
  {
    id: 'language',
    name: '语文',
    description: '表达沟通与文本理解',
    icon: 'Reading',
    color: '#e6a23c'
  },
  {
    id: 'art',
    name: '美术',
    description: '创意表达与审美体验',
    icon: 'Brush',
    color: '#f56c6c'
  },
  {
    id: 'music',
    name: '音乐',
    description: '节奏韵律与情感表达',
    icon: 'Headphones',
    color: '#909399'
  },
  {
    id: 'pe',
    name: '体育',
    description: '运动技能与团队协作',
    icon: 'Basketball',
    color: '#606266'
  }
])

// 计算属性
const knowledgeFusion = computed(() => {
  // 根据选中学科数量和连接数计算融合度
  const subjectCount = selectedSubjects.value.length
  const connectionCount = knowledgeConnections.value.length
  if (subjectCount < 2) return 0
  return Math.min(100, Math.round((connectionCount / (subjectCount * (subjectCount - 1) / 2)) * 100))
})

const subjectConnection = computed(() => {
  // 根据活动中学科交叉程度计算关联性
  const totalActivities = integrationActivities.value.length
  if (totalActivities === 0) return 0
  const crossDisciplinaryActivities = integrationActivities.value.filter(a => a.subjects.length > 1).length
  return Math.round((crossDisciplinaryActivities / totalActivities) * 100)
})

const practicalFeasibility = computed(() => {
  // 根据资源配置和时间安排计算可行性
  // 这里简化为基于活动复杂度的计算
  if (integrationActivities.value.length === 0) return 100
  const avgComplexity = integrationActivities.value.reduce((sum, a) => sum + a.subjects.length, 0) / integrationActivities.value.length
  return Math.max(40, 100 - Math.round(avgComplexity * 15))
})

// 方法
const isSubjectSelected = (subjectId: string): boolean => {
  return selectedSubjects.value.some(s => s.id === subjectId)
}

const getSelectedSubject = (subjectId: string) => {
  return selectedSubjects.value.find(s => s.id === subjectId)
}

const toggleSubject = (subject: any) => {
  const index = selectedSubjects.value.findIndex(s => s.id === subject.id)
  if (index > -1) {
    selectedSubjects.value.splice(index, 1)
    // 移除相关连接
    knowledgeConnections.value = knowledgeConnections.value.filter(
      conn => conn.source !== subject.id && conn.target !== subject.id
    )
  } else {
    selectedSubjects.value.push({
      ...subject,
      role: 'supporting',
      weight: 1
    })
  }
}

const updateSubjectRole = (subjectId: string, role: string) => {
  const subject = selectedSubjects.value.find(s => s.id === subjectId)
  if (subject) {
    subject.role = role
    subject.weight = role === 'primary' ? 3 : role === 'supporting' ? 2 : 1
  }
}

const getSubjectColor = (subjectId: string): string => {
  const subject = availableSubjects.value.find(s => s.id === subjectId)
  return subject ? subject.color : '#909399'
}

const getSubjectName = (subjectId: string): string => {
  const subject = availableSubjects.value.find(s => s.id === subjectId)
  return subject ? subject.name : subjectId
}

const addConnection = (connection: any) => {
  knowledgeConnections.value.push(connection)
}

const removeConnection = (connectionId: string) => {
  knowledgeConnections.value = knowledgeConnections.value.filter(c => c.id !== connectionId)
}

const addActivity = () => {
  integrationActivities.value.push({
    name: '',
    description: '',
    subjects: [],
    knowledgePoints: [],
    assessmentMethods: [],
    showKnowledgeInput: false,
    newKnowledgePoint: ''
  })
}

const editActivity = (index: number) => {
  // 编辑活动逻辑
  console.log('编辑活动:', index)
}

const removeActivity = (index: number) => {
  integrationActivities.value.splice(index, 1)
}

const showKnowledgeInput = (index: number) => {
  integrationActivities.value[index].showKnowledgeInput = true
}

const addKnowledgePoint = (index: number) => {
  const activity = integrationActivities.value[index]
  if (activity.newKnowledgePoint.trim()) {
    activity.knowledgePoints.push(activity.newKnowledgePoint.trim())
    activity.newKnowledgePoint = ''
  }
  activity.showKnowledgeInput = false
}

const removeKnowledgePoint = (activityIndex: number, point: string) => {
  const activity = integrationActivities.value[activityIndex]
  const index = activity.knowledgePoints.indexOf(point)
  if (index > -1) {
    activity.knowledgePoints.splice(index, 1)
  }
}

const generateIntegrationPlan = async () => {
  // 生成AI整合方案
  aiRecommendations.value = [
    {
      id: '1',
      title: '数学-科学融合建议',
      description: '建议在科学实验中加入数据分析环节，让学生运用数学知识处理实验数据',
      type: '知识融合'
    },
    {
      id: '2', 
      title: '艺术表达整合',
      description: '可以让学生用艺术形式展示科学概念，如绘制细胞结构图或制作数学几何模型',
      type: '表达方式'
    }
  ]
}

const getRecommendationTypeColor = (type: string): string => {
  const colors = {
    '知识融合': 'success',
    '表达方式': 'primary',
    '评估优化': 'warning',
    '资源配置': 'info'
  }
  return colors[type] || 'default'
}

const applyRecommendation = (recommendation: any) => {
  // 应用AI建议
  console.log('应用建议:', recommendation)
}

const dismissRecommendation = (recommendationId: string) => {
  aiRecommendations.value = aiRecommendations.value.filter(r => r.id !== recommendationId)
}

// 生命周期
onMounted(() => {
  // 初始化默认配置
  if (props.project?.subjects) {
    selectedSubjects.value = props.project.subjects
  }
})
</script>

<style scoped>
.cross-disciplinary-integration {
  padding: 24px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.integration-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;
}

.integration-header h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #1a1a1a;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.subject-configuration h4,
.knowledge-map h4,
.integration-activities h4,
.integration-analysis h4,
.ai-recommendations h4 {
  margin: 0 0 20px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.subject-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
  margin-bottom: 32px;
}

.subject-card {
  display: flex;
  align-items: center;
  padding: 16px;
  border: 2px solid #e4e7ed;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.subject-card:hover {
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.1);
}

.subject-card.selected {
  border-color: #409eff;
  background: #f0f9ff;
}

.subject-icon {
  margin-right: 12px;
}

.subject-icon .el-icon {
  font-size: 24px;
}

.subject-info {
  flex: 1;
}

.subject-info h5 {
  margin: 0 0 4px 0;
  font-size: 14px;
  font-weight: 600;
}

.subject-info p {
  margin: 0;
  font-size: 12px;
  color: #666;
}

.subject-role {
  margin-left: 12px;
}

.map-container {
  height: 400px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  margin-bottom: 32px;
}

.activities-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 32px;
}

.activity-card {
  border: 1px solid #e4e7ed;
  border-radius: 12px;
  padding: 20px;
}

.activity-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.activity-title {
  flex: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.activity-actions {
  display: flex;
  gap: 4px;
}

.add-activity-btn {
  height: 80px;
  border: 2px dashed #d9d9d9;
  background: #fafafa;
  color: #666;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 8px;
}

.add-activity-btn:hover {
  border-color: #409eff;
  color: #409eff;
}

.integration-analysis {
  margin-bottom: 32px;
}

.analysis-card {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
  text-align: center;
}

.analysis-card .card-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-bottom: 12px;
  font-size: 14px;
  color: #666;
}

.metric-value {
  font-size: 28px;
  font-weight: 600;
  color: #409eff;
  margin-bottom: 12px;
}

.recommendations-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.recommendation-card {
  border-radius: 12px;
}

.recommendation-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.recommendation-actions {
  margin-top: 12px;
  display: flex;
  gap: 8px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .cross-disciplinary-integration {
    padding: 16px;
  }
  
  .integration-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .header-actions {
    justify-content: center;
  }
  
  .subject-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }
  
  .activity-header {
    flex-direction: column;
    gap: 12px;
    align-items: stretch;
  }
}
</style>