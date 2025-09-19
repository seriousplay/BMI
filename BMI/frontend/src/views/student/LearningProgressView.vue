<template>
  <div class="learning-progress-container">
    <!-- 页面头部 -->
    <div class="progress-header">
      <h1>📊 学习进展分析</h1>
      <p class="subtitle">追踪你的学习成长轨迹</p>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-container">
      <el-skeleton :rows="6" animated />
    </div>

    <!-- 主要内容 -->
    <div v-else class="progress-content">
      <!-- 学习统计概览 -->
      <div class="stats-overview">
        <div class="stat-card">
          <div class="stat-icon">🎯</div>
          <div class="stat-info">
            <div class="stat-value">{{ (stats.current_level * 100).toFixed(1) }}%</div>
            <div class="stat-label">当前掌握度</div>
          </div>
        </div>
        
        <div class="stat-card">
          <div class="stat-icon">📚</div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.total_conversations }}</div>
            <div class="stat-label">总对话次数</div>
          </div>
        </div>
        
        <div class="stat-card">
          <div class="stat-icon">📈</div>
          <div class="stat-info">
            <div class="stat-value">{{ (stats.improvement_rate * 100 > 0 ? '+' : '') }}{{ (stats.improvement_rate * 100).toFixed(1) }}%</div>
            <div class="stat-label">进步速度</div>
          </div>
        </div>
        
        <div class="stat-card">
          <div class="stat-icon">🔥</div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.learning_streak }}</div>
            <div class="stat-label">连续学习天数</div>
          </div>
        </div>
      </div>

      <!-- 图表区域 -->
      <div class="charts-container">
        <!-- 学科掌握度雷达图 -->
        <div class="chart-card">
          <h3>🎯 学科掌握度分析</h3>
          <div ref="radarChart" class="chart-container"></div>
          <div class="chart-legend">
            <div class="legend-item">
              <span class="legend-color" style="background: #4299e1"></span>
              <span>当前水平</span>
            </div>
          </div>
        </div>

        <!-- 学习进度时间线 -->
        <div class="chart-card">
          <h3>📈 学习进度趋势</h3>
          <div ref="timelineChart" class="chart-container"></div>
          <div class="chart-legend">
            <div class="legend-item">
              <span class="legend-color" style="background: #48bb78"></span>
              <span>理解水平</span>
            </div>
            <div class="legend-item">
              <span class="legend-color" style="background: #ed8936"></span>
              <span>学习会话</span>
            </div>
          </div>
        </div>

        <!-- 知识图谱 -->
        <div class="chart-card full-width">
          <h3>🕸️ 知识关联图谱</h3>
          <div ref="knowledgeGraph" class="chart-container large"></div>
          <div class="chart-legend">
            <div class="legend-item">
              <span class="legend-color" style="background: #48bb78"></span>
              <span>精通 (80%+)</span>
            </div>
            <div class="legend-item">
              <span class="legend-color" style="background: #4299e1"></span>
              <span>良好 (60-80%)</span>
            </div>
            <div class="legend-item">
              <span class="legend-color" style="background: #ed8936"></span>
              <span>一般 (40-60%)</span>
            </div>
            <div class="legend-item">
              <span class="legend-color" style="background: #e53e3e"></span>
              <span>需提升 (<40%)</span>
            </div>
          </div>
        </div>

        <!-- 技能树 -->
        <div class="chart-card full-width">
          <h3>🌳 技能成长树</h3>
          <div class="skill-tree">
            <div v-for="subject in skillTree.subjects" :key="subject.name" class="subject-tree">
              <h4>{{ subject.name }}</h4>
              <div class="skill-branches">
                <div 
                  v-for="branch in subject.children" 
                  :key="branch.name" 
                  class="skill-branch"
                  :class="{ 'unlocked': branch.unlocked, 'locked': !branch.unlocked }"
                >
                  <div class="branch-header">
                    <span class="branch-icon">{{ branch.unlocked ? '🔓' : '🔒' }}</span>
                    <span class="branch-name">{{ branch.name }}</span>
                    <div class="progress-bar">
                      <div 
                        class="progress-fill" 
                        :style="{ width: (branch.level * 100) + '%' }"
                      ></div>
                    </div>
                    <span class="progress-text">{{ (branch.level * 100).toFixed(0) }}%</span>
                  </div>
                  <div class="skills-list">
                    <span 
                      v-for="skill in branch.skills" 
                      :key="skill" 
                      class="skill-tag"
                      :class="{ 'mastered': branch.level > 0.7 }"
                    >
                      {{ skill }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 学习建议 -->
      <div class="recommendations">
        <h3>💡 个性化学习建议</h3>
        <div class="recommendation-cards">
          <div class="rec-card strength">
            <h4>🌟 你的优势领域</h4>
            <ul>
              <li v-for="strength in stats.strong_subjects" :key="strength">{{ strength }}</li>
            </ul>
          </div>
          
          <div class="rec-card improvement">
            <h4>📚 需要加强的方面</h4>
            <ul>
              <li v-for="area in stats.areas_for_improvement" :key="area">{{ area }}</li>
            </ul>
          </div>
          
          <div class="rec-card topics">
            <h4>❤️ 你喜欢的话题</h4>
            <ul>
              <li v-for="topic in stats.favorite_topics" :key="topic">{{ topic }}</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useAuthStore } from '@/stores/auth'
import * as echarts from 'echarts'

const authStore = useAuthStore()
const loading = ref(true)

// 数据状态
const progressData = ref<any>({})
const knowledgeMapData = ref<any>({})
const stats = ref<any>({
  current_level: 0,
  total_conversations: 0,
  improvement_rate: 0,
  learning_streak: 0,
  strong_subjects: [],
  areas_for_improvement: [],
  favorite_topics: []
})
const skillTree = ref<any>({ subjects: [] })

// 图表引用
const radarChart = ref<HTMLElement>()
const timelineChart = ref<HTMLElement>()
const knowledgeGraph = ref<HTMLElement>()

// 获取学习进展数据
const fetchProgressData = async () => {
  try {
    const userId = authStore.user?.id || 'demo_showcase_student'
    
    // 先尝试从API获取数据
    try {
      const progressResponse = await fetch(`${import.meta.env.VITE_API_BASE_URL}/learning/progress/${userId}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('bmi_token')}`
        }
      })
      
      if (progressResponse.ok) {
        const progressResult = await progressResponse.json()
        if (progressResult.progress_data) {
          progressData.value = progressResult.progress_data
          stats.value = progressResult.progress_data.statistics || stats.value
          skillTree.value = progressResult.progress_data.skill_tree || skillTree.value
        }
      }
      
      // 获取知识图谱数据
      const knowledgeResponse = await fetch(`${import.meta.env.VITE_API_BASE_URL}/learning/knowledge-map/${userId}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('bmi_token')}`
        }
      })
      
      if (knowledgeResponse.ok) {
        const knowledgeResult = await knowledgeResponse.json()
        if (knowledgeResult.knowledge_map) {
          knowledgeMapData.value = knowledgeResult.knowledge_map
        }
      }
    } catch (apiError) {
      console.log('API暂不可用，使用演示数据')
      // 使用演示数据作为备用
      loadDemoData()
    }
    
  } catch (error) {
    console.error('获取学习进展数据失败:', error)
    // 使用演示数据作为备用
    loadDemoData()
  } finally {
    loading.value = false
  }
}

// 加载演示数据
const loadDemoData = () => {
  // 演示统计数据
  stats.value = {
    current_level: 0.75,
    total_conversations: 42,
    improvement_rate: 0.15,
    learning_streak: 7,
    strong_subjects: ['数学', '物理', '编程'],
    areas_for_improvement: ['英语写作', '历史记忆', '化学方程式'],
    favorite_topics: ['机器学习', '游戏开发', '天体物理']
  }

  // 学科雷达图数据
  progressData.value = {
    subjects_radar: [
      { subject: '数学', level: 0.85 },
      { subject: '物理', level: 0.78 },
      { subject: '化学', level: 0.62 },
      { subject: '英语', level: 0.70 },
      { subject: '历史', level: 0.55 },
      { subject: '编程', level: 0.90 },
      { subject: '艺术', level: 0.45 }
    ],
    
    // 时间线数据
    timeline: [
      { date: '2024-01', average_level: 0.45, session_count: 8 },
      { date: '2024-02', average_level: 0.52, session_count: 12 },
      { date: '2024-03', average_level: 0.58, session_count: 15 },
      { date: '2024-04', average_level: 0.64, session_count: 18 },
      { date: '2024-05', average_level: 0.70, session_count: 22 },
      { date: '2024-06', average_level: 0.75, session_count: 25 }
    ]
  }

  // 知识图谱数据
  knowledgeMapData.value = {
    nodes: [
      { id: 'math-1', name: '代数基础', category: '数学', value: 85, symbolSize: 40, itemStyle: { color: '#48bb78' } },
      { id: 'math-2', name: '几何学', category: '数学', value: 78, symbolSize: 35, itemStyle: { color: '#48bb78' } },
      { id: 'math-3', name: '微积分', category: '数学', value: 92, symbolSize: 45, itemStyle: { color: '#48bb78' } },
      { id: 'physics-1', name: '力学', category: '物理', value: 75, symbolSize: 32, itemStyle: { color: '#4299e1' } },
      { id: 'physics-2', name: '电磁学', category: '物理', value: 68, symbolSize: 30, itemStyle: { color: '#4299e1' } },
      { id: 'cs-1', name: 'Python', category: '编程', value: 95, symbolSize: 50, itemStyle: { color: '#9f7aea' } },
      { id: 'cs-2', name: '算法', category: '编程', value: 88, symbolSize: 42, itemStyle: { color: '#9f7aea' } },
      { id: 'english-1', name: '语法', category: '英语', value: 60, symbolSize: 25, itemStyle: { color: '#ed8936' } },
      { id: 'english-2', name: '写作', category: '英语', value: 45, symbolSize: 20, itemStyle: { color: '#e53e3e' } }
    ],
    edges: [
      { source: 'math-1', target: 'math-3' },
      { source: 'math-2', target: 'physics-1' },
      { source: 'math-3', target: 'physics-2' },
      { source: 'math-1', target: 'cs-2' },
      { source: 'cs-1', target: 'cs-2' },
      { source: 'english-1', target: 'english-2' }
    ],
    categories: ['数学', '物理', '编程', '英语']
  }

  // 技能树数据
  skillTree.value = {
    subjects: [
      {
        name: '数学',
        children: [
          {
            name: '基础代数',
            level: 0.95,
            unlocked: true,
            skills: ['线性方程', '二次方程', '不等式', '函数']
          },
          {
            name: '几何学',
            level: 0.78,
            unlocked: true,
            skills: ['平面几何', '立体几何', '三角学']
          },
          {
            name: '微积分',
            level: 0.85,
            unlocked: true,
            skills: ['极限', '导数', '积分', '级数']
          },
          {
            name: '高等数学',
            level: 0.35,
            unlocked: false,
            skills: ['线性代数', '概率论', '数理统计']
          }
        ]
      },
      {
        name: '编程',
        children: [
          {
            name: 'Python基础',
            level: 0.92,
            unlocked: true,
            skills: ['语法基础', '数据类型', '控制结构', '函数']
          },
          {
            name: '算法与数据结构',
            level: 0.75,
            unlocked: true,
            skills: ['排序算法', '搜索算法', '数组', '链表']
          },
          {
            name: '机器学习',
            level: 0.45,
            unlocked: true,
            skills: ['监督学习', '神经网络', 'TensorFlow']
          },
          {
            name: '深度学习',
            level: 0.15,
            unlocked: false,
            skills: ['CNN', 'RNN', '强化学习']
          }
        ]
      }
    ]
  }
}

// 初始化雷达图
const initRadarChart = () => {
  if (!radarChart.value) return
  
  const chart = echarts.init(radarChart.value)
  const radarData = progressData.value.subjects_radar || []
  
  const option = {
    tooltip: {
      trigger: 'item'
    },
    radar: {
      indicator: radarData.map((item: any) => ({
        name: item.subject,
        max: 1,
        color: '#718096'
      })),
      radius: '70%',
      splitNumber: 5,
      axisLine: {
        lineStyle: {
          color: '#e2e8f0'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#f7fafc'
        }
      }
    },
    series: [{
      type: 'radar',
      data: [{
        value: radarData.map((item: any) => item.level),
        name: '掌握度',
        itemStyle: { 
          color: '#4299e1',
          shadowColor: 'rgba(66, 153, 225, 0.3)',
          shadowBlur: 10
        },
        areaStyle: { 
          opacity: 0.2,
          color: '#4299e1'
        },
        lineStyle: {
          width: 3,
          color: '#4299e1'
        },
        symbol: 'circle',
        symbolSize: 8
      }]
    }]
  }
  
  chart.setOption(option)
  
  // 响应式调整
  window.addEventListener('resize', () => {
    chart.resize()
  })
}

// 初始化时间线图
const initTimelineChart = () => {
  if (!timelineChart.value) return
  
  const chart = echarts.init(timelineChart.value)
  const timelineData = progressData.value.timeline || []
  
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      }
    },
    legend: {
      data: ['理解水平', '会话次数'],
      top: 10
    },
    grid: {
      left: 50,
      right: 50,
      bottom: 50,
      top: 50
    },
    xAxis: {
      type: 'category',
      data: timelineData.map((item: any) => item.date),
      axisLine: {
        lineStyle: {
          color: '#e2e8f0'
        }
      },
      axisLabel: {
        color: '#718096'
      }
    },
    yAxis: [
      { 
        type: 'value', 
        name: '理解水平', 
        min: 0, 
        max: 1,
        axisLine: {
          lineStyle: {
            color: '#48bb78'
          }
        },
        axisLabel: {
          color: '#48bb78',
          formatter: '{value}%'
        }
      },
      { 
        type: 'value', 
        name: '会话次数', 
        min: 0,
        axisLine: {
          lineStyle: {
            color: '#ed8936'
          }
        },
        axisLabel: {
          color: '#ed8936'
        }
      }
    ],
    series: [
      {
        name: '理解水平',
        type: 'line',
        data: timelineData.map((item: any) => (item.average_level * 100).toFixed(1)),
        itemStyle: { color: '#48bb78' },
        lineStyle: { width: 3 },
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        areaStyle: {
          opacity: 0.1,
          color: '#48bb78'
        }
      },
      {
        name: '会话次数',
        type: 'bar',
        yAxisIndex: 1,
        data: timelineData.map((item: any) => item.session_count),
        itemStyle: { 
          color: '#ed8936',
          borderRadius: [4, 4, 0, 0]
        },
        barWidth: '30%'
      }
    ]
  }
  
  chart.setOption(option)
  
  // 响应式调整
  window.addEventListener('resize', () => {
    chart.resize()
  })
}

// 初始化知识图谱
const initKnowledgeGraph = () => {
  if (!knowledgeGraph.value) return
  
  const chart = echarts.init(knowledgeGraph.value)
  const { nodes = [], edges = [], categories = [] } = knowledgeMapData.value
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        if (params.dataType === 'node') {
          return `${params.data.name}<br/>掌握度: ${params.data.value}%<br/>类别: ${params.data.category}`
        }
        return ''
      }
    },
    legend: {
      data: categories,
      top: 10,
      textStyle: {
        fontSize: 12
      }
    },
    series: [{
      type: 'graph',
      layout: 'force',
      data: nodes,
      links: edges,
      categories: categories.map((cat: string) => ({ name: cat })),
      roam: true,
      label: { 
        show: true, 
        position: 'right', 
        fontSize: 11,
        color: '#2d3748',
        fontWeight: 600
      },
      emphasis: {
        focus: 'adjacency',
        lineStyle: {
          width: 4,
          color: '#4299e1'
        },
        itemStyle: {
          shadowBlur: 20,
          shadowColor: 'rgba(66, 153, 225, 0.5)'
        }
      },
      force: {
        repulsion: 2000,
        edgeLength: 150,
        gravity: 0.1
      },
      lineStyle: {
        color: '#cbd5e0',
        width: 2,
        curveness: 0.1
      },
      edgeSymbol: ['none', 'arrow'],
      edgeSymbolSize: [0, 8]
    }]
  }
  
  chart.setOption(option)
  
  // 响应式调整
  window.addEventListener('resize', () => {
    chart.resize()
  })
}

onMounted(async () => {
  await fetchProgressData()
  
  nextTick(() => {
    initRadarChart()
    initTimelineChart() 
    initKnowledgeGraph()
  })
})
</script>

<style scoped>
.learning-progress-container {
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
}

.progress-header {
  text-align: center;
  margin-bottom: 30px;
  color: white;
}

.progress-header h1 {
  font-size: 2.5rem;
  margin-bottom: 10px;
}

.subtitle {
  font-size: 1.1rem;
  opacity: 0.9;
}

.loading-container {
  background: white;
  padding: 30px;
  border-radius: 15px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.1);
}

.progress-content {
  max-width: 1200px;
  margin: 0 auto;
}

/* 统计概览 */
.stats-overview {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  background: white;
  padding: 20px;
  border-radius: 15px;
  box-shadow: 0 5px 15px rgba(0,0,0,0.1);
  display: flex;
  align-items: center;
  gap: 15px;
  transition: transform 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-icon {
  font-size: 2.5rem;
}

.stat-value {
  font-size: 1.8rem;
  font-weight: bold;
  color: #2d3748;
}

.stat-label {
  color: #718096;
  font-size: 0.9rem;
}

/* 图表容器 */
.charts-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.chart-card {
  background: white;
  padding: 20px;
  border-radius: 15px;
  box-shadow: 0 5px 15px rgba(0,0,0,0.1);
}

.chart-card.full-width {
  grid-column: 1 / -1;
}

.chart-card h3 {
  margin-bottom: 15px;
  color: #2d3748;
  font-size: 1.2rem;
}

.chart-container {
  width: 100%;
  height: 300px;
}

.chart-container.large {
  height: 400px;
}

.chart-legend {
  display: flex;
  gap: 20px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 0.9rem;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 2px;
}

/* 技能树 */
.skill-tree {
  margin-top: 20px;
}

.subject-tree {
  margin-bottom: 30px;
}

.subject-tree h4 {
  font-size: 1.3rem;
  color: #2d3748;
  margin-bottom: 15px;
}

.skill-branches {
  display: grid;
  gap: 15px;
}

.skill-branch {
  padding: 15px;
  border-radius: 10px;
  border: 2px solid #e2e8f0;
  transition: all 0.3s ease;
}

.skill-branch.unlocked {
  border-color: #48bb78;
  background: #f0fff4;
}

.skill-branch.locked {
  border-color: #cbd5e0;
  background: #f7fafc;
  opacity: 0.7;
}

.branch-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.branch-icon {
  font-size: 1.2rem;
}

.branch-name {
  font-weight: 600;
  color: #2d3748;
  min-width: 100px;
}

.progress-bar {
  flex: 1;
  height: 8px;
  background: #e2e8f0;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #4299e1, #48bb78);
  border-radius: 4px;
  transition: width 0.3s ease;
}

.progress-text {
  font-size: 0.9rem;
  color: #718096;
  min-width: 40px;
  text-align: right;
}

.skills-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.skill-tag {
  padding: 4px 10px;
  background: #edf2f7;
  color: #4a5568;
  border-radius: 15px;
  font-size: 0.8rem;
  transition: all 0.3s ease;
}

.skill-tag.mastered {
  background: #48bb78;
  color: white;
}

/* 学习建议 */
.recommendations {
  background: white;
  padding: 25px;
  border-radius: 15px;
  box-shadow: 0 5px 15px rgba(0,0,0,0.1);
}

.recommendations h3 {
  color: #2d3748;
  margin-bottom: 20px;
  font-size: 1.3rem;
}

.recommendation-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
}

.rec-card {
  padding: 20px;
  border-radius: 10px;
  border-left: 4px solid;
}

.rec-card.strength {
  background: #f0fff4;
  border-color: #48bb78;
}

.rec-card.improvement {
  background: #fffaf0;
  border-color: #ed8936;
}

.rec-card.topics {
  background: #ebf8ff;
  border-color: #4299e1;
}

.rec-card h4 {
  color: #2d3748;
  margin-bottom: 10px;
}

.rec-card ul {
  list-style: none;
  padding: 0;
}

.rec-card li {
  padding: 5px 0;
  color: #4a5568;
}

.rec-card li:before {
  content: "• ";
  color: #718096;
  margin-right: 5px;
}

@media (max-width: 768px) {
  .charts-container {
    grid-template-columns: 1fr;
  }
  
  .stats-overview {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .recommendation-cards {
    grid-template-columns: 1fr;
  }
}
</style>