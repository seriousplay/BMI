<template>
  <div class="learning-pathway-recommendation">
    <div class="recommendation-header">
      <h4>个性化学习路径推荐</h4>
      <div class="filter-controls">
        <el-select v-model="difficultyFilter" placeholder="难度筛选">
          <el-option label="全部" value="all" />
          <el-option label="初级" value="easy" />
          <el-option label="中级" value="medium" />
          <el-option label="高级" value="hard" />
        </el-select>
        <el-select v-model="durationFilter" placeholder="时长筛选">
          <el-option label="全部" value="all" />
          <el-option label="1周内" value="week" />
          <el-option label="1-3周" value="weeks" />
          <el-option label="1个月+" value="month" />
        </el-select>
      </div>
    </div>

    <!-- 推荐路径列表 -->
    <div class="pathway-grid">
      <div 
        v-for="pathway in filteredPathways"
        :key="pathway.id"
        class="pathway-card"
        :class="{ 'selected': selectedPathway?.id === pathway.id }"
      >
        <div class="card-header">
          <div class="pathway-title">
            <h5>{{ pathway.title }}</h5>
            <el-tag 
              :type="getDifficultyColor(pathway.difficulty)" 
              size="small"
            >
              {{ getDifficultyLabel(pathway.difficulty) }}
            </el-tag>
          </div>
          <div class="match-score">
            <el-progress 
              type="circle" 
              :percentage="pathway.match_score"
              :width="50"
              :show-text="false"
            />
            <span class="score-text">{{ pathway.match_score }}% 匹配</span>
          </div>
        </div>

        <div class="pathway-info">
          <p class="description">{{ pathway.description }}</p>
          
          <div class="pathway-meta">
            <div class="meta-item">
              <el-icon><Timer /></el-icon>
              <span>{{ pathway.duration }}</span>
            </div>
            <div class="meta-item">
              <el-icon><CollectionTag /></el-icon>
              <span>{{ pathway.modules?.length || 0 }} 个模块</span>
            </div>
          </div>

          <div class="modules-preview">
            <div class="module-tags">
              <el-tag
                v-for="module in pathway.modules?.slice(0, 3)"
                :key="module"
                size="small"
                type="info"
              >
                {{ module }}
              </el-tag>
              <span v-if="pathway.modules?.length > 3" class="more-modules">
                +{{ pathway.modules.length - 3 }} 更多
              </span>
            </div>
          </div>
        </div>

        <div class="pathway-actions">
          <el-button 
            type="primary" 
            size="small"
            @click="selectPathway(pathway)"
          >
            选择此路径
          </el-button>
          <el-button 
            size="small"
            @click="previewPathway(pathway)"
          >
            详细预览
          </el-button>
          <el-button 
            size="small"
            @click="customizePathway(pathway)"
          >
            自定义
          </el-button>
        </div>
      </div>
    </div>

    <!-- 路径详情对话框 -->
    <el-dialog
      v-model="showPathwayDetail"
      :title="selectedPathway?.title"
      width="800px"
      class="pathway-detail-dialog"
    >
      <div v-if="selectedPathway" class="pathway-detail">
        <div class="detail-overview">
          <div class="overview-stats">
            <div class="stat-item">
              <div class="stat-value">{{ selectedPathway.duration }}</div>
              <div class="stat-label">学习周期</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ selectedPathway.modules?.length }}</div>
              <div class="stat-label">学习模块</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ selectedPathway.match_score }}%</div>
              <div class="stat-label">匹配度</div>
            </div>
          </div>
          
          <div class="pathway-description">
            <h5>路径描述</h5>
            <p>{{ selectedPathway.description }}</p>
          </div>
        </div>

        <div class="learning-modules">
          <h5>学习模块</h5>
          <div class="module-timeline">
            <div 
              v-for="(module, index) in selectedPathway.modules"
              :key="index"
              class="module-item"
            >
              <div class="module-step">{{ index + 1 }}</div>
              <div class="module-content">
                <h6>{{ module }}</h6>
                <p>预计学习时间: {{ getModuleDuration(index) }}天</p>
                <div class="module-skills">
                  <el-tag 
                    v-for="skill in getModuleSkills(module)"
                    :key="skill"
                    size="small"
                    type="success"
                  >
                    {{ skill }}
                  </el-tag>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="learning-outcomes">
          <h5>预期学习成果</h5>
          <ul class="outcome-list">
            <li v-for="outcome in getLearningOutcomes(selectedPathway)" :key="outcome">
              {{ outcome }}
            </li>
          </ul>
        </div>

        <div class="prerequisite-check">
          <h5>前置条件检查</h5>
          <div class="prerequisite-items">
            <div 
              v-for="prerequisite in getPrerequisites(selectedPathway)"
              :key="prerequisite.name"
              class="prerequisite-item"
            >
              <el-icon 
                :color="prerequisite.met ? '#67c23a' : '#f56c6c'"
              >
                <component :is="prerequisite.met ? 'Check' : 'Close'" />
              </el-icon>
              <span :class="{ 'not-met': !prerequisite.met }">
                {{ prerequisite.name }}
              </span>
            </div>
          </div>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="showPathwayDetail = false">取消</el-button>
        <el-button type="primary" @click="confirmPathwaySelection">
          确认选择
        </el-button>
      </template>
    </el-dialog>

    <!-- 自定义路径对话框 -->
    <el-dialog
      v-model="showCustomizeDialog"
      title="自定义学习路径"
      width="600px"
    >
      <PathwayCustomizer 
        v-if="showCustomizeDialog"
        :base-pathway="pathwayToCustomize"
        @save-customization="handleCustomizationSave"
        @cancel="showCustomizeDialog = false"
      />
    </el-dialog>

    <!-- AI分析面板 -->
    <div class="ai-analysis-panel">
      <h4>AI分析建议</h4>
      <div class="analysis-content">
        <div class="strength-analysis">
          <h5>
            <el-icon><TrendCharts /></el-icon>
            基于你的强项
          </h5>
          <p>{{ getStrengthAnalysis() }}</p>
        </div>
        
        <div class="improvement-areas">
          <h5>
            <el-icon><Warning /></el-icon>
            需要改进的方面
          </h5>
          <p>{{ getImprovementAnalysis() }}</p>
        </div>
        
        <div class="learning-tips">
          <h5>
            <el-icon><Lightbulb /></el-icon>
            学习建议
          </h5>
          <ul>
            <li v-for="tip in getLearningTips()" :key="tip">{{ tip }}</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { Timer, CollectionTag, TrendCharts, Warning, Lightbulb, Check, Close } from '@element-plus/icons-vue'
import PathwayCustomizer from './PathwayCustomizer.vue'
import { ElMessage } from 'element-plus'

// Props
const props = defineProps<{
  studentProfile: any
  projectData: any
  pathways: any[]
}>()

// Emits
const emit = defineEmits<{
  'pathway-selected': [pathway: any]
  'customize-pathway': [pathway: any]
}>()

// 响应式数据
const selectedPathway = ref<any>(null)
const showPathwayDetail = ref(false)
const showCustomizeDialog = ref(false)
const pathwayToCustomize = ref<any>(null)

// 过滤条件
const difficultyFilter = ref('all')
const durationFilter = ref('all')

// 计算属性
const filteredPathways = computed(() => {
  let filtered = props.pathways

  if (difficultyFilter.value !== 'all') {
    filtered = filtered.filter(p => p.difficulty === difficultyFilter.value)
  }

  if (durationFilter.value !== 'all') {
    filtered = filtered.filter(p => {
      const duration = p.duration
      switch (durationFilter.value) {
        case 'week':
          return duration.includes('天') || duration.includes('周') && parseInt(duration) === 1
        case 'weeks':
          return duration.includes('周') && parseInt(duration) >= 1 && parseInt(duration) <= 3
        case 'month':
          return duration.includes('月') || (duration.includes('周') && parseInt(duration) > 3)
        default:
          return true
      }
    })
  }

  return filtered.sort((a, b) => b.match_score - a.match_score)
})

// 方法
const getDifficultyColor = (difficulty: string): string => {
  const colors = {
    easy: 'success',
    medium: 'warning',
    hard: 'danger'
  }
  return colors[difficulty] || 'info'
}

const getDifficultyLabel = (difficulty: string): string => {
  const labels = {
    easy: '初级',
    medium: '中级',
    hard: '高级'
  }
  return labels[difficulty] || difficulty
}

const selectPathway = (pathway: any) => {
  selectedPathway.value = pathway
  emit('pathway-selected', pathway)
  ElMessage.success(`已选择学习路径: ${pathway.title}`)
}

const previewPathway = (pathway: any) => {
  selectedPathway.value = pathway
  showPathwayDetail.value = true
}

const customizePathway = (pathway: any) => {
  pathwayToCustomize.value = pathway
  showCustomizeDialog.value = true
}

const confirmPathwaySelection = () => {
  if (selectedPathway.value) {
    emit('pathway-selected', selectedPathway.value)
    ElMessage.success(`已确认选择: ${selectedPathway.value.title}`)
  }
  showPathwayDetail.value = false
}

const handleCustomizationSave = (customizedPathway: any) => {
  emit('customize-pathway', customizedPathway)
  showCustomizeDialog.value = false
  ElMessage.success('自定义学习路径已保存')
}

const getModuleDuration = (index: number): number => {
  // 简化的模块时长计算
  const baseDuration = [3, 5, 4, 6, 3, 4]
  return baseDuration[index % baseDuration.length]
}

const getModuleSkills = (moduleName: string): string[] => {
  // 根据模块名称返回相关技能
  const skillMap = {
    '代数基础': ['方程求解', '函数理解', '逻辑推理'],
    '几何应用': ['空间想象', '图形分析', '测量计算'],
    '数据分析': ['统计思维', '图表解读', '趋势分析'],
    'STEAM项目': ['创新思维', '跨学科整合', '项目管理'],
    '创意表达': ['艺术审美', '创意设计', '表达能力'],
    '团队合作': ['沟通协调', '角色分工', '冲突解决']
  }
  return skillMap[moduleName] || ['综合能力', '实践应用', '批判思维']
}

const getLearningOutcomes = (pathway: any): string[] => {
  // 根据路径生成预期学习成果
  const baseOutcomes = [
    '掌握核心概念和原理',
    '能够独立解决相关问题',
    '具备实际应用能力',
    '培养批判性思维',
    '提升团队协作技能'
  ]
  
  if (pathway.difficulty === 'hard') {
    baseOutcomes.push('能够指导他人学习', '具备创新解决方案的能力')
  }
  
  return baseOutcomes
}

const getPrerequisites = (pathway: any): any[] => {
  // 根据路径难度和类型生成前置条件
  const prerequisites = [
    { name: '基础数学能力', met: props.studentProfile?.strengths?.includes('数学') || false },
    { name: '逻辑思维能力', met: true },
    { name: '自主学习能力', met: props.studentProfile?.learning_style !== 'dependent' },
  ]
  
  if (pathway.difficulty === 'medium' || pathway.difficulty === 'hard') {
    prerequisites.push({ name: '相关基础知识', met: true })
  }
  
  if (pathway.difficulty === 'hard') {
    prerequisites.push({ name: '高级思维能力', met: props.studentProfile?.grade >= 9 })
  }
  
  return prerequisites
}

const getStrengthAnalysis = (): string => {
  const strengths = props.studentProfile?.strengths || []
  if (strengths.length === 0) {
    return '根据你的学习记录，建议从基础课程开始，逐步建立知识体系。'
  }
  return `你在 ${strengths.join('、')} 方面表现突出，建议选择能够充分发挥这些优势的学习路径。`
}

const getImprovementAnalysis = (): string => {
  const weaknesses = props.studentProfile?.weaknesses || []
  if (weaknesses.length === 0) {
    return '你的基础比较均衡，可以根据兴趣选择学习方向。'
  }
  return `建议在 ${weaknesses.join('、')} 方面加强练习，可以通过相关的基础模块来提升。`
}

const getLearningTips = (): string[] => {
  const tips = [
    '制定明确的学习目标和时间计划',
    '定期回顾和总结学习内容',
    '积极参与讨论和实践活动',
    '寻求同伴和老师的反馈'
  ]
  
  if (props.studentProfile?.learning_style === 'visual') {
    tips.unshift('多使用图表、思维导图等可视化工具')
  }
  
  return tips
}
</script>

<style scoped>
.learning-pathway-recommendation {
  padding: 24px;
}

.recommendation-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.recommendation-header h4 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
}

.filter-controls {
  display: flex;
  gap: 12px;
}

.pathway-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
}

.pathway-card {
  background: white;
  border: 2px solid #e4e7ed;
  border-radius: 16px;
  padding: 24px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.pathway-card:hover {
  border-color: #409eff;
  box-shadow: 0 8px 24px rgba(64, 158, 255, 0.1);
}

.pathway-card.selected {
  border-color: #409eff;
  background: #f0f9ff;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.pathway-title h5 {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.match-score {
  text-align: center;
}

.score-text {
  font-size: 12px;
  color: #666;
  margin-top: 4px;
  display: block;
}

.pathway-info {
  margin-bottom: 20px;
}

.description {
  color: #666;
  line-height: 1.6;
  margin-bottom: 16px;
}

.pathway-meta {
  display: flex;
  gap: 20px;
  margin-bottom: 16px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #666;
}

.modules-preview {
  margin-bottom: 16px;
}

.module-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.more-modules {
  font-size: 12px;
  color: #999;
  margin-left: 4px;
}

.pathway-actions {
  display: flex;
  gap: 8px;
}

.pathway-detail {
  padding: 20px 0;
}

.detail-overview {
  margin-bottom: 32px;
}

.overview-stats {
  display: flex;
  gap: 40px;
  margin-bottom: 24px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #409eff;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

.pathway-description h5 {
  margin: 0 0 12px 0;
  font-size: 16px;
  font-weight: 600;
}

.learning-modules {
  margin-bottom: 32px;
}

.learning-modules h5 {
  margin: 0 0 20px 0;
  font-size: 16px;
  font-weight: 600;
}

.module-timeline {
  position: relative;
}

.module-timeline::before {
  content: '';
  position: absolute;
  left: 20px;
  top: 0;
  bottom: 0;
  width: 2px;
  background: #e4e7ed;
}

.module-item {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
  position: relative;
}

.module-step {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: #409eff;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  flex-shrink: 0;
  z-index: 1;
}

.module-content {
  flex: 1;
  padding-top: 4px;
}

.module-content h6 {
  margin: 0 0 8px 0;
  font-size: 14px;
  font-weight: 600;
}

.module-content p {
  margin: 0 0 12px 0;
  font-size: 13px;
  color: #666;
}

.module-skills {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.learning-outcomes {
  margin-bottom: 32px;
}

.learning-outcomes h5 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
}

.outcome-list {
  margin: 0;
  padding-left: 20px;
  line-height: 1.8;
}

.prerequisite-check h5 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
}

.prerequisite-items {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.prerequisite-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.prerequisite-item .not-met {
  color: #f56c6c;
  text-decoration: line-through;
}

.ai-analysis-panel {
  background: #f8f9fa;
  padding: 24px;
  border-radius: 16px;
}

.ai-analysis-panel h4 {
  margin: 0 0 20px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

.analysis-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.strength-analysis,
.improvement-areas,
.learning-tips {
  background: white;
  padding: 16px;
  border-radius: 12px;
}

.strength-analysis h5,
.improvement-areas h5,
.learning-tips h5 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 8px;
}

.learning-tips ul {
  margin: 0;
  padding-left: 20px;
  line-height: 1.6;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .pathway-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .recommendation-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .overview-stats {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }
  
  .pathway-actions {
    flex-direction: column;
  }
}
</style>