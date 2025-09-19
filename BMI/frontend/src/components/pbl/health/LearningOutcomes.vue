<template>
  <div class="learning-outcomes">
    <div class="outcomes-header">
      <h3>学习成果分析</h3>
      <div class="header-controls">
        <el-select v-model="assessmentPeriod" placeholder="评估周期" size="small">
          <el-option label="本周" value="week" />
          <el-option label="本月" value="month" />
          <el-option label="本学期" value="semester" />
        </el-select>
        <el-select v-model="outcomeType" placeholder="成果类型" size="small">
          <el-option label="全部成果" value="all" />
          <el-option label="知识掌握" value="knowledge" />
          <el-option label="技能发展" value="skills" />
          <el-option label="态度转变" value="attitude" />
        </el-select>
        <el-button @click="exportReport" type="primary" size="small" :loading="exporting">
          <el-icon><Download /></el-icon>
          导出报告
        </el-button>
      </div>
    </div>

    <div class="outcomes-dashboard">
      <!-- 整体学习效果 -->
      <div class="outcome-card overall-effectiveness">
        <div class="card-header">
          <h4>整体学习效果</h4>
          <el-icon class="header-icon"><Medal /></el-icon>
        </div>
        <div class="effectiveness-content">
          <div class="effectiveness-score">
            <div class="score-visual">
              <el-progress 
                type="dashboard"
                :percentage="overallEffectiveness"
                :width="140"
                :color="getEffectivenessColor(overallEffectiveness)"
              >
                <template #default="{ percentage }">
                  <div class="score-display">
                    <span class="score-value">{{ percentage }}</span>
                    <span class="score-unit">%</span>
                  </div>
                </template>
              </el-progress>
            </div>
            <div class="score-details">
              <div class="score-level">{{ getEffectivenessLevel(overallEffectiveness) }}</div>
              <div class="score-description">{{ getEffectivenessDescription(overallEffectiveness) }}</div>
            </div>
          </div>
          
          <div class="effectiveness-breakdown">
            <div class="breakdown-grid">
              <div class="breakdown-item">
                <div class="item-icon">📚</div>
                <div class="item-info">
                  <div class="item-label">知识掌握</div>
                  <div class="item-value">{{ knowledgeRetentionRate }}%</div>
                  <div class="item-trend" :class="knowledgeTrend.type">
                    <el-icon><ArrowUp v-if="knowledgeTrend.type === 'up'" /><ArrowDown v-else /></el-icon>
                    {{ knowledgeTrend.value }}%
                  </div>
                </div>
              </div>
              
              <div class="breakdown-item">
                <div class="item-icon">🛠️</div>
                <div class="item-info">
                  <div class="item-label">技能发展</div>
                  <div class="item-value">{{ skillDevelopmentRate }}%</div>
                  <div class="item-trend" :class="skillTrend.type">
                    <el-icon><ArrowUp v-if="skillTrend.type === 'up'" /><ArrowDown v-else /></el-icon>
                    {{ skillTrend.value }}%
                  </div>
                </div>
              </div>
              
              <div class="breakdown-item">
                <div class="item-icon">🎯</div>
                <div class="item-info">
                  <div class="item-label">目标达成</div>
                  <div class="item-value">{{ goalAchievementRate }}%</div>
                  <div class="item-trend" :class="goalTrend.type">
                    <el-icon><ArrowUp v-if="goalTrend.type === 'up'" /><ArrowDown v-else /></el-icon>
                    {{ goalTrend.value }}%
                  </div>
                </div>
              </div>
              
              <div class="breakdown-item">
                <div class="item-icon">🔄</div>
                <div class="item-info">
                  <div class="item-label">迁移应用</div>
                  <div class="item-value">{{ transferabilityRate }}%</div>
                  <div class="item-trend" :class="transferTrend.type">
                    <el-icon><ArrowUp v-if="transferTrend.type === 'up'" /><ArrowDown v-else /></el-icon>
                    {{ transferTrend.value }}%
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 学习目标达成情况 -->
      <div class="outcome-card objective-achievement">
        <div class="card-header">
          <h4>学习目标达成</h4>
          <el-icon class="header-icon"><Flag /></el-icon>
        </div>
        <div class="objective-content">
          <div class="objective-overview">
            <div class="achievement-stats">
              <div class="stat-item">
                <span class="stat-number">{{ completedObjectives }}</span>
                <span class="stat-label">已完成</span>
              </div>
              <div class="stat-divider">/</div>
              <div class="stat-item">
                <span class="stat-number">{{ totalObjectives }}</span>
                <span class="stat-label">总目标</span>
              </div>
            </div>
            <div class="achievement-rate">
              <span class="rate-text">达成率: {{ objectiveAchievementRate }}%</span>
            </div>
          </div>
          
          <div class="objective-list">
            <div v-for="objective in learningObjectives" :key="objective.id" class="objective-item">
              <div class="objective-header">
                <span class="objective-title">{{ objective.title }}</span>
                <el-tag :type="getObjectiveTagType(objective.status)" size="small">
                  {{ getObjectiveStatusText(objective.status) }}
                </el-tag>
              </div>
              <div class="objective-progress">
                <el-progress 
                  :percentage="objective.progress"
                  :status="getObjectiveProgressStatus(objective.status)"
                  :stroke-width="6"
                />
              </div>
              <div class="objective-details">
                <span class="objective-category">{{ objective.category }}</span>
                <span class="objective-difficulty" :class="objective.difficulty">
                  {{ getDifficultyText(objective.difficulty) }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 知识图谱分析 -->
      <div class="outcome-card knowledge-map">
        <div class="card-header">
          <h4>知识图谱分析</h4>
          <el-icon class="header-icon"><Connection /></el-icon>
        </div>
        <div class="knowledge-content">
          <div class="map-visualization">
            <svg viewBox="0 0 400 300" class="knowledge-graph">
              <!-- 连接线 -->
              <g class="knowledge-connections">
                <path 
                  v-for="connection in knowledgeConnections" 
                  :key="`${connection.from}-${connection.to}`"
                  :d="connection.path"
                  :stroke="getKnowledgeConnectionColor(connection.strength)"
                  :stroke-width="connection.strength * 2"
                  fill="none"
                  opacity="0.7"
                  class="knowledge-link"
                />
              </g>
              
              <!-- 知识节点 -->
              <g class="knowledge-nodes">
                <circle
                  v-for="node in knowledgeNodes"
                  :key="node.id"
                  :cx="node.x"
                  :cy="node.y"
                  :r="node.size"
                  :fill="getKnowledgeNodeColor(node.mastery)"
                  :stroke="node.important ? '#409eff' : '#ddd'"
                  :stroke-width="node.important ? 3 : 1"
                  class="knowledge-node"
                  @click="selectKnowledgeNode(node)"
                />
                <text
                  v-for="node in knowledgeNodes"
                  :key="`text-${node.id}`"
                  :x="node.x"
                  :y="node.y + 4"
                  text-anchor="middle"
                  class="node-text"
                  font-size="10"
                  fill="#333"
                >
                  {{ node.label }}
                </text>
              </g>
            </svg>
          </div>
          
          <div class="map-legend">
            <div class="legend-section">
              <h5>掌握程度</h5>
              <div class="mastery-levels">
                <div class="mastery-item">
                  <div class="mastery-color excellent"></div>
                  <span>优秀 (90%+)</span>
                </div>
                <div class="mastery-item">
                  <div class="mastery-color good"></div>
                  <span>良好 (70-90%)</span>
                </div>
                <div class="mastery-item">
                  <div class="mastery-color average"></div>
                  <span>一般 (50-70%)</span>
                </div>
                <div class="mastery-item">
                  <div class="mastery-color poor"></div>
                  <span>待提升 (&lt;50%)</span>
                </div>
              </div>
            </div>
            
            <div class="legend-section">
              <h5>知识关联</h5>
              <div class="connection-types">
                <div class="connection-item">
                  <div class="connection-line strong"></div>
                  <span>强关联</span>
                </div>
                <div class="connection-item">
                  <div class="connection-line medium"></div>
                  <span>中关联</span>
                </div>
                <div class="connection-item">
                  <div class="connection-line weak"></div>
                  <span>弱关联</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 能力发展雷达图 -->
      <div class="outcome-card skill-radar">
        <div class="card-header">
          <h4>能力发展雷达</h4>
          <el-icon class="header-icon"><Radar /></el-icon>
        </div>
        <div class="radar-content">
          <div class="radar-chart">
            <svg viewBox="0 0 300 300" class="radar-svg">
              <!-- 雷达网格 -->
              <g class="radar-grid">
                <!-- 同心圆 -->
                <circle cx="150" cy="150" r="120" fill="none" stroke="#f0f0f0" stroke-width="1"/>
                <circle cx="150" cy="150" r="90" fill="none" stroke="#f0f0f0" stroke-width="1"/>
                <circle cx="150" cy="150" r="60" fill="none" stroke="#f0f0f0" stroke-width="1"/>
                <circle cx="150" cy="150" r="30" fill="none" stroke="#f0f0f0" stroke-width="1"/>
                
                <!-- 辐射线 -->
                <line v-for="(axis, index) in radarAxes" :key="index"
                      x1="150" y1="150" 
                      :x2="axis.endX" :y2="axis.endY"
                      stroke="#f0f0f0" stroke-width="1"/>
              </g>
              
              <!-- 数据区域 -->
              <g class="radar-data">
                <polygon
                  :points="radarPolygonPoints"
                  fill="rgba(64, 158, 255, 0.2)"
                  stroke="#409eff"
                  stroke-width="2"
                />
                
                <!-- 数据点 -->
                <circle
                  v-for="(point, index) in radarDataPoints"
                  :key="index"
                  :cx="point.x"
                  :cy="point.y"
                  r="4"
                  fill="#409eff"
                />
              </g>
              
              <!-- 轴标签 -->
              <g class="radar-labels">
                <text
                  v-for="(axis, index) in radarAxes"
                  :key="`label-${index}`"
                  :x="axis.labelX"
                  :y="axis.labelY"
                  text-anchor="middle"
                  font-size="12"
                  fill="#666"
                >
                  {{ axis.label }}
                </text>
              </g>
            </svg>
          </div>
          
          <div class="radar-metrics">
            <div v-for="skill in skillMetrics" :key="skill.name" class="skill-metric">
              <div class="skill-header">
                <span class="skill-name">{{ skill.name }}</span>
                <span class="skill-score">{{ skill.score }}分</span>
              </div>
              <div class="skill-progress">
                <el-progress 
                  :percentage="skill.score" 
                  :color="getSkillColor(skill.score)"
                  :stroke-width="6"
                  :show-text="false"
                />
              </div>
              <div class="skill-improvement">
                <span class="improvement-text" :class="skill.improvement.type">
                  {{ skill.improvement.text }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 学习成果展示 -->
      <div class="outcome-card learning-artifacts">
        <div class="card-header">
          <h4>学习成果展示</h4>
          <el-icon class="header-icon"><Collection /></el-icon>
        </div>
        <div class="artifacts-content">
          <div class="artifact-stats">
            <div class="stat-card">
              <div class="stat-icon">📄</div>
              <div class="stat-info">
                <div class="stat-number">{{ artifactCounts.reports }}</div>
                <div class="stat-label">研究报告</div>
              </div>
            </div>
            
            <div class="stat-card">
              <div class="stat-icon">🎨</div>
              <div class="stat-info">
                <div class="stat-number">{{ artifactCounts.presentations }}</div>
                <div class="stat-label">作品展示</div>
              </div>
            </div>
            
            <div class="stat-card">
              <div class="stat-icon">🔬</div>
              <div class="stat-info">
                <div class="stat-number">{{ artifactCounts.experiments }}</div>
                <div class="stat-label">实验记录</div>
              </div>
            </div>
            
            <div class="stat-card">
              <div class="stat-icon">💭</div>
              <div class="stat-info">
                <div class="stat-number">{{ artifactCounts.reflections }}</div>
                <div class="stat-label">反思总结</div>
              </div>
            </div>
          </div>
          
          <div class="artifact-showcase">
            <div v-for="artifact in featuredArtifacts" :key="artifact.id" class="artifact-item">
              <div class="artifact-thumbnail">
                <div class="thumbnail-placeholder" :class="artifact.type">
                  {{ getArtifactIcon(artifact.type) }}
                </div>
              </div>
              <div class="artifact-info">
                <h5 class="artifact-title">{{ artifact.title }}</h5>
                <p class="artifact-description">{{ artifact.description }}</p>
                <div class="artifact-meta">
                  <span class="artifact-author">{{ artifact.author }}</span>
                  <span class="artifact-date">{{ artifact.date }}</span>
                  <el-rate 
                    v-model="artifact.rating" 
                    disabled 
                    size="small"
                    class="artifact-rating"
                  />
                </div>
              </div>
              <div class="artifact-actions">
                <el-button type="text" size="small" @click="viewArtifact(artifact)">
                  查看详情
                </el-button>
                <el-button type="text" size="small" @click="shareArtifact(artifact)">
                  分享
                </el-button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'
import { 
  Download, Medal, Flag, Connection, Radar, Collection,
  ArrowUp, ArrowDown 
} from '@element-plus/icons-vue'
import type { ProjectHealthMetrics } from '@/types'

// Props
const props = defineProps<{
  metrics: ProjectHealthMetrics
}>()

// 响应式数据
const assessmentPeriod = ref('month')
const outcomeType = ref('all')
const exporting = ref(false)

// 计算属性
const overallEffectiveness = computed(() => {
  const objectiveAvg = Object.values(props.metrics.learning.objectiveAchievement)
    .reduce((sum, val) => sum + val, 0) / Object.keys(props.metrics.learning.objectiveAchievement).length
    
  return Math.round(
    (objectiveAvg + 
     props.metrics.learning.knowledgeRetention + 
     props.metrics.learning.transferability) / 3
  )
})

const knowledgeRetentionRate = computed(() => props.metrics.learning.knowledgeRetention)
const skillDevelopmentRate = computed(() => 85)
const goalAchievementRate = computed(() => {
  return Object.values(props.metrics.learning.objectiveAchievement)
    .reduce((sum, val) => sum + val, 0) / Object.keys(props.metrics.learning.objectiveAchievement).length
})
const transferabilityRate = computed(() => props.metrics.learning.transferability)

// 趋势数据（模拟）
const knowledgeTrend = computed(() => ({ type: 'up', value: 5 }))
const skillTrend = computed(() => ({ type: 'up', value: 3 }))
const goalTrend = computed(() => ({ type: 'down', value: 2 }))
const transferTrend = computed(() => ({ type: 'up', value: 7 }))

const completedObjectives = computed(() => 8)
const totalObjectives = computed(() => 12)
const objectiveAchievementRate = computed(() => 
  Math.round((completedObjectives.value / totalObjectives.value) * 100)
)

const learningObjectives = computed(() => [
  {
    id: 1,
    title: '环境保护意识培养',
    progress: 95,
    status: 'completed',
    category: '态度目标',
    difficulty: 'medium'
  },
  {
    id: 2,
    title: '数据分析技能',
    progress: 80,
    status: 'active',
    category: '技能目标',
    difficulty: 'high'
  },
  {
    id: 3,
    title: '团队协作能力',
    progress: 70,
    status: 'active',
    category: '能力目标',
    difficulty: 'medium'
  },
  {
    id: 4,
    title: '科学研究方法',
    progress: 45,
    status: 'pending',
    category: '知识目标',
    difficulty: 'high'
  }
])

// 知识图谱数据
const knowledgeNodes = computed(() => [
  { id: 1, x: 200, y: 80, size: 20, label: '环境科学', mastery: 90, important: true },
  { id: 2, x: 120, y: 150, size: 16, label: '数据分析', mastery: 75, important: false },
  { id: 3, x: 280, y: 150, size: 18, label: '调研方法', mastery: 85, important: true },
  { id: 4, x: 80, y: 220, size: 14, label: '统计学', mastery: 60, important: false },
  { id: 5, x: 200, y: 250, size: 15, label: '报告撰写', mastery: 70, important: false },
  { id: 6, x: 320, y: 220, size: 17, label: '演示技巧', mastery: 80, important: false }
])

const knowledgeConnections = computed(() => [
  { from: 1, to: 2, strength: 0.8, path: 'M 200,80 Q 160,115 120,150' },
  { from: 1, to: 3, strength: 0.9, path: 'M 200,80 Q 240,115 280,150' },
  { from: 2, to: 4, strength: 0.7, path: 'M 120,150 Q 100,185 80,220' },
  { from: 2, to: 5, strength: 0.6, path: 'M 120,150 Q 160,200 200,250' },
  { from: 3, to: 6, strength: 0.8, path: 'M 280,150 Q 300,185 320,220' },
  { from: 5, to: 6, strength: 0.5, path: 'M 200,250 Q 260,235 320,220' }
])

// 雷达图数据
const skillMetrics = computed(() => [
  { name: '批判思维', score: 85, improvement: { type: 'up', text: '+3分' } },
  { name: '创新能力', score: 78, improvement: { type: 'up', text: '+5分' } },
  { name: '沟通表达', score: 82, improvement: { type: 'stable', text: '持平' } },
  { name: '团队协作', score: 88, improvement: { type: 'up', text: '+2分' } },
  { name: '问题解决', score: 76, improvement: { type: 'down', text: '-1分' } },
  { name: '自主学习', score: 90, improvement: { type: 'up', text: '+4分' } }
])

const radarAxes = computed(() => {
  const skills = skillMetrics.value
  const angleStep = (2 * Math.PI) / skills.length
  
  return skills.map((skill, index) => {
    const angle = index * angleStep - Math.PI / 2
    const endX = 150 + 120 * Math.cos(angle)
    const endY = 150 + 120 * Math.sin(angle)
    const labelX = 150 + 140 * Math.cos(angle)
    const labelY = 150 + 140 * Math.sin(angle)
    
    return {
      label: skill.name,
      endX,
      endY,
      labelX,
      labelY
    }
  })
})

const radarDataPoints = computed(() => {
  const skills = skillMetrics.value
  const angleStep = (2 * Math.PI) / skills.length
  
  return skills.map((skill, index) => {
    const angle = index * angleStep - Math.PI / 2
    const radius = (skill.score / 100) * 120
    const x = 150 + radius * Math.cos(angle)
    const y = 150 + radius * Math.sin(angle)
    
    return { x, y }
  })
})

const radarPolygonPoints = computed(() => {
  return radarDataPoints.value.map(point => `${point.x},${point.y}`).join(' ')
})

// 学习成果数据
const artifactCounts = computed(() => ({
  reports: 12,
  presentations: 8,
  experiments: 15,
  reflections: 20
}))

const featuredArtifacts = computed(() => [
  {
    id: 1,
    type: 'report',
    title: '城市空气质量调研报告',
    description: '基于一个月数据收集的综合分析报告',
    author: '张同学',
    date: '2024-01-15',
    rating: 4.5
  },
  {
    id: 2,
    type: 'presentation',
    title: '环保行动方案展示',
    description: '针对校园环保的创新解决方案',
    author: '李同学',
    date: '2024-01-12',
    rating: 4.8
  },
  {
    id: 3,
    type: 'experiment',
    title: '水质检测实验记录',
    description: '本地河流水质的科学检测过程',
    author: '王同学',
    date: '2024-01-10',
    rating: 4.2
  }
])

// 方法
const getEffectivenessColor = (score: number) => {
  if (score >= 90) return '#67c23a'
  if (score >= 80) return '#95d475'
  if (score >= 70) return '#e6a23c'
  if (score >= 60) return '#f78989'
  return '#f56c6c'
}

const getEffectivenessLevel = (score: number) => {
  if (score >= 90) return '优秀'
  if (score >= 80) return '良好'
  if (score >= 70) return '中等'
  if (score >= 60) return '及格'
  return '待提升'
}

const getEffectivenessDescription = (score: number) => {
  if (score >= 90) return '学习成果卓越，超出预期'
  if (score >= 80) return '学习效果良好，达成预期'
  if (score >= 70) return '基本达成学习目标'
  if (score >= 60) return '部分达成，需要加强'
  return '需要重点关注和改进'
}

const getObjectiveTagType = (status: string) => {
  const tagMap = {
    completed: 'success',
    active: 'warning',
    pending: 'info'
  }
  return tagMap[status] || 'info'
}

const getObjectiveStatusText = (status: string) => {
  const statusMap = {
    completed: '已完成',
    active: '进行中',
    pending: '待开始'
  }
  return statusMap[status] || status
}

const getObjectiveProgressStatus = (status: string) => {
  if (status === 'completed') return 'success'
  return ''
}

const getDifficultyText = (difficulty: string) => {
  const difficultyMap = {
    high: '高难度',
    medium: '中难度',
    low: '低难度'
  }
  return difficultyMap[difficulty] || difficulty
}

const getKnowledgeNodeColor = (mastery: number) => {
  if (mastery >= 90) return '#67c23a'
  if (mastery >= 70) return '#95d475'
  if (mastery >= 50) return '#e6a23c'
  return '#f56c6c'
}

const getKnowledgeConnectionColor = (strength: number) => {
  if (strength >= 0.8) return '#409eff'
  if (strength >= 0.6) return '#67c23a'
  return '#e6a23c'
}

const getSkillColor = (score: number) => {
  if (score >= 85) return '#67c23a'
  if (score >= 70) return '#95d475'
  if (score >= 60) return '#e6a23c'
  return '#f56c6c'
}

const getArtifactIcon = (type: string) => {
  const iconMap = {
    report: '📄',
    presentation: '🎨',
    experiment: '🔬',
    reflection: '💭'
  }
  return iconMap[type] || '📁'
}

const exportReport = async () => {
  exporting.value = true
  // 模拟导出过程
  await new Promise(resolve => setTimeout(resolve, 2000))
  exporting.value = false
  // 这里可以触发实际的导出功能
}

const selectKnowledgeNode = (node: any) => {
  // 处理知识节点选择
  console.log('Selected knowledge node:', node)
}

const viewArtifact = (artifact: any) => {
  // 查看学习成果详情
  console.log('Viewing artifact:', artifact)
}

const shareArtifact = (artifact: any) => {
  // 分享学习成果
  console.log('Sharing artifact:', artifact)
}

onMounted(() => {
  // 组件初始化
})
</script>

<style scoped>
.learning-outcomes {
  width: 100%;
}

.outcomes-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.outcomes-header h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #333;
}

.header-controls {
  display: flex;
  gap: 12px;
  align-items: center;
}

.outcomes-dashboard {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 24px;
}

.outcome-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid #f0f0f0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-header h4 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.header-icon {
  font-size: 20px;
  color: #409eff;
}

/* 整体学习效果卡片 */
.overall-effectiveness {
  grid-column: 1 / -1;
}

.effectiveness-content {
  display: flex;
  gap: 40px;
  align-items: center;
}

.effectiveness-score {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  flex-shrink: 0;
}

.score-display {
  display: flex;
  align-items: baseline;
  gap: 4px;
}

.score-value {
  font-size: 24px;
  font-weight: 700;
  color: #333;
}

.score-unit {
  font-size: 16px;
  color: #666;
}

.score-details {
  text-align: center;
}

.score-level {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.score-description {
  font-size: 14px;
  color: #666;
}

.effectiveness-breakdown {
  flex: 1;
}

.breakdown-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.breakdown-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.item-icon {
  font-size: 32px;
  flex-shrink: 0;
}

.item-info {
  flex: 1;
}

.item-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 4px;
}

.item-value {
  font-size: 24px;
  font-weight: 700;
  color: #333;
  margin-bottom: 4px;
}

.item-trend {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  font-weight: 600;
}

.item-trend.up {
  color: #67c23a;
}

.item-trend.down {
  color: #f56c6c;
}

/* 学习目标达成卡片 */
.objective-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.objective-overview {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.achievement-stats {
  display: flex;
  align-items: center;
  gap: 12px;
}

.stat-item {
  text-align: center;
}

.stat-number {
  display: block;
  font-size: 32px;
  font-weight: 700;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

.stat-divider {
  font-size: 24px;
  color: #ddd;
}

.achievement-rate {
  text-align: center;
}

.rate-text {
  font-size: 18px;
  font-weight: 600;
  color: #409eff;
}

.objective-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.objective-item {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}

.objective-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.objective-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.objective-progress {
  margin-bottom: 8px;
}

.objective-details {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.objective-category {
  font-size: 12px;
  color: #666;
  background: white;
  padding: 4px 8px;
  border-radius: 4px;
}

.objective-difficulty {
  font-size: 12px;
  padding: 4px 8px;
  border-radius: 4px;
  font-weight: 600;
}

.objective-difficulty.high {
  background: #fef2f2;
  color: #f56c6c;
}

.objective-difficulty.medium {
  background: #fefbf2;
  color: #e6a23c;
}

.objective-difficulty.low {
  background: #f0f9ff;
  color: #67c23a;
}

/* 知识图谱卡片 */
.knowledge-content {
  display: flex;
  gap: 24px;
}

.map-visualization {
  flex: 2;
  background: #f8f9fa;
  border-radius: 12px;
  padding: 16px;
}

.knowledge-graph {
  width: 100%;
  height: 300px;
}

.knowledge-node {
  cursor: pointer;
  transition: all 0.3s ease;
}

.knowledge-node:hover {
  stroke-width: 3;
  stroke: #409eff;
}

.node-text {
  pointer-events: none;
  font-weight: 600;
}

.knowledge-link {
  transition: opacity 0.3s ease;
}

.knowledge-link:hover {
  opacity: 1;
}

.map-legend {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.legend-section h5 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.mastery-levels, .connection-types {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.mastery-item, .connection-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.mastery-color {
  width: 16px;
  height: 16px;
  border-radius: 50%;
}

.mastery-color.excellent {
  background: #67c23a;
}

.mastery-color.good {
  background: #95d475;
}

.mastery-color.average {
  background: #e6a23c;
}

.mastery-color.poor {
  background: #f56c6c;
}

.connection-line {
  width: 24px;
  height: 3px;
  border-radius: 2px;
}

.connection-line.strong {
  background: #409eff;
}

.connection-line.medium {
  background: #67c23a;
}

.connection-line.weak {
  background: #e6a23c;
}

/* 能力发展雷达图 */
.radar-content {
  display: flex;
  gap: 24px;
}

.radar-chart {
  flex: 1;
  background: #f8f9fa;
  border-radius: 12px;
  padding: 16px;
}

.radar-svg {
  width: 100%;
  height: 300px;
}

.radar-metrics {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.skill-metric {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}

.skill-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.skill-name {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.skill-score {
  font-size: 16px;
  font-weight: 700;
  color: #409eff;
}

.skill-progress {
  margin-bottom: 8px;
}

.skill-improvement {
  text-align: right;
}

.improvement-text {
  font-size: 12px;
  font-weight: 600;
}

.improvement-text.up {
  color: #67c23a;
}

.improvement-text.down {
  color: #f56c6c;
}

.improvement-text.stable {
  color: #909399;
}

/* 学习成果展示 */
.artifacts-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.artifact-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}

.stat-icon {
  font-size: 24px;
}

.stat-info {
  flex: 1;
}

.stat-info .stat-number {
  font-size: 20px;
  font-weight: 700;
  color: #333;
  margin-bottom: 2px;
}

.stat-info .stat-label {
  font-size: 12px;
  color: #666;
}

.artifact-showcase {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.artifact-item {
  display: flex;
  gap: 16px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}

.artifact-thumbnail {
  flex-shrink: 0;
}

.thumbnail-placeholder {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  background: white;
}

.thumbnail-placeholder.report {
  background: #e7f3ff;
}

.thumbnail-placeholder.presentation {
  background: #fff7e6;
}

.thumbnail-placeholder.experiment {
  background: #f0f9ff;
}

.artifact-info {
  flex: 1;
}

.artifact-title {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.artifact-description {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #666;
  line-height: 1.4;
}

.artifact-meta {
  display: flex;
  align-items: center;
  gap: 16px;
}

.artifact-author, .artifact-date {
  font-size: 12px;
  color: #999;
}

.artifact-rating {
  margin-left: auto;
}

.artifact-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
  justify-content: center;
}

/* 响应式设计 */
@media (max-width: 1400px) {
  .outcomes-dashboard {
    grid-template-columns: 1fr;
  }
  
  .effectiveness-content {
    flex-direction: column;
    text-align: center;
  }
  
  .breakdown-grid {
    grid-template-columns: 1fr;
  }
  
  .knowledge-content, .radar-content {
    flex-direction: column;
  }
}

@media (max-width: 768px) {
  .outcomes-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .header-controls {
    justify-content: space-between;
  }
  
  .artifact-stats {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .artifact-item {
    flex-direction: column;
  }
  
  .artifact-actions {
    flex-direction: row;
    justify-content: flex-start;
  }
}
</style>