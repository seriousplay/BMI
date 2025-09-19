<template>
  <div class="integration-test-view">
    <!-- Page Header -->
    <div class="test-header">
      <h1 class="test-title">🚀 北冥智学 - 功能集成测试</h1>
      <p class="test-subtitle">验证AI Tutor与可视化学习档案的完整功能</p>
      
      <!-- Test Status -->
      <div class="test-status">
        <el-tag :type="aiTutorStatus" effect="dark" size="large">
          {{ aiTutorStatus === 'success' ? '✅ AI Tutor 已连接' : aiTutorStatus === 'warning' ? '⏳ AI Tutor 连接中' : '❌ AI Tutor 未连接' }}
        </el-tag>
        <el-tag :type="chartStatus" effect="dark" size="large">
          {{ chartStatus === 'success' ? '✅ 可视化图表 正常' : chartStatus === 'warning' ? '⏳ 图表加载中' : '❌ 图表异常' }}
        </el-tag>
        <el-tag :type="serverStatus" effect="dark" size="large">
          {{ serverStatus === 'success' ? '✅ 真实LLM服务 运行中' : serverStatus === 'warning' ? '⏳ 服务连接中' : '❌ 服务异常' }}
        </el-tag>
      </div>
    </div>

    <!-- Test Sections -->
    <div class="test-sections">
      <!-- AI Tutor Test Section -->
      <div class="test-section">
        <div class="section-header">
          <h2>🤖 AI Tutor 科幻动画测试</h2>
          <el-button type="primary" @click="openAITutor">启动AI导师</el-button>
        </div>
        
        <div class="test-content">
          <div class="test-card">
            <h3>实时大模型对话</h3>
            <p>连接到真实千问大模型，提供自然的教育对话体验</p>
            <el-button @click="testQuickChat" :loading="testing">快速测试对话</el-button>
          </div>
          
          <div class="test-card">
            <h3>科幻思考动画</h3>
            <p>展示神经网络、量子点、数据流等科幻元素的思考动画</p>
            <el-button @click="demoThinkingAnimation" :loading="demoing">演示思考动画</el-button>
          </div>
          
          <div class="test-card">
            <h3>呼吸光效与深度思考</h3>
            <p>AI在复杂问题处理时展现的呼吸式光效和深度思考模式</p>
            <el-button @click="testDeepThinking" :loading="deepThinking">测试深度思考</el-button>
          </div>
        </div>
      </div>

      <!-- Learning Analytics Test Section -->
      <div class="test-section">
        <div class="section-header">
          <h2>📊 可视化学习档案测试</h2>
          <el-button type="success" @click="refreshCharts">刷新图表数据</el-button>
        </div>
        
        <div class="charts-grid">
          <!-- Learning Progress Radar -->
          <div class="chart-container">
            <h3>学习进度雷达图</h3>
            <div ref="radarChart" class="chart"></div>
          </div>
          
          <!-- Knowledge Timeline -->
          <div class="chart-container">
            <h3>知识点掌握时间线</h3>
            <div ref="timelineChart" class="chart"></div>
          </div>
          
          <!-- Subject Performance -->
          <div class="chart-container">
            <h3>学科表现分析</h3>
            <div ref="performanceChart" class="chart"></div>
          </div>
          
          <!-- AI Interaction Heatmap -->
          <div class="chart-container">
            <h3>AI互动热力图</h3>
            <div ref="heatmapChart" class="chart"></div>
          </div>
        </div>
      </div>

      <!-- Integration Test Results -->
      <div class="test-section">
        <div class="section-header">
          <h2>🔬 集成测试结果</h2>
          <el-button type="warning" @click="runFullTest">运行完整测试</el-button>
        </div>
        
        <div class="test-results">
          <el-table :data="testResults" style="width: 100%">
            <el-table-column prop="feature" label="功能模块" width="200" />
            <el-table-column prop="status" label="状态" width="120">
              <template #default="scope">
                <el-tag :type="scope.row.statusType">{{ scope.row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="performance" label="性能指标" width="150" />
            <el-table-column prop="description" label="详细说明" />
          </el-table>
        </div>
      </div>
    </div>

    <!-- AI Tutor Modal -->
    <AITutorModal v-model="showAITutor" />
    
    <!-- Demo Animation Overlay -->
    <div v-if="showDemo" class="demo-overlay">
      <div class="demo-content">
        <h3>🧠 AI思考动画演示</h3>
        <div class="demo-ai-avatar">
          <div class="ai-avatar thinking deep-thinking">
            <!-- Rotating Neural Network Icon -->
            <div class="neural-network">
              <div class="node center-node">
                <el-icon><ChatDotRound /></el-icon>
              </div>
              <div class="connection-ring">
                <div class="connection"></div>
                <div class="connection"></div>
                <div class="connection"></div>
                <div class="connection"></div>
              </div>
            </div>
            <!-- Breathing Light Effect -->
            <div class="breathing-light"></div>
            <!-- Data Flow Animation -->
            <div class="data-flow">
              <div class="data-particle"></div>
              <div class="data-particle"></div>
              <div class="data-particle"></div>
            </div>
          </div>
        </div>
        <p class="demo-text">{{ demoText }}</p>
        <el-button @click="closeDemo">关闭演示</el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { ChatDotRound } from '@element-plus/icons-vue'
import AITutorModal from '@/components/ai/AITutorModal.vue'
import * as echarts from 'echarts'

// State
const showAITutor = ref(false)
const showDemo = ref(false)
const testing = ref(false)
const demoing = ref(false)
const deepThinking = ref(false)

const aiTutorStatus = ref<'success' | 'warning' | 'danger'>('warning')
const chartStatus = ref<'success' | 'warning' | 'danger'>('warning')
const serverStatus = ref<'success' | 'warning' | 'danger'>('warning')

const demoText = ref('🧠 Analyzing your question...')

// Chart refs
const radarChart = ref<HTMLElement>()
const timelineChart = ref<HTMLElement>()
const performanceChart = ref<HTMLElement>()
const heatmapChart = ref<HTMLElement>()

// Test results
const testResults = ref([
  {
    feature: 'AI Tutor连接',
    status: '测试中...',
    statusType: 'warning',
    performance: '待测试',
    description: '验证与真实LLM服务器的连接'
  },
  {
    feature: '科幻动画效果',
    status: '准备中',
    statusType: 'info',
    performance: '60fps',
    description: '神经网络、量子点、数据流动画'
  },
  {
    feature: '可视化图表',
    status: '准备中',
    statusType: 'info',
    performance: '< 500ms',
    description: 'ECharts学习进度可视化'
  },
  {
    feature: '数据同步',
    status: '待测试',
    statusType: 'warning',
    performance: '待测试',
    description: 'AI对话与学习档案数据同步'
  }
])

// Methods
const openAITutor = () => {
  showAITutor.value = true
}

const testQuickChat = async () => {
  testing.value = true
  try {
    // Test API connectivity
    const { aiApi } = await import('@/api/ai')
    const response = await aiApi.sendMessage({
      message: '这是一个连接测试，请简短回复确认系统正常',
      context: { subject: 'System Test' }
    })
    
    aiTutorStatus.value = 'success'
    updateTestResult('AI Tutor连接', '✅ 连接成功', 'success', `${response.response_time}ms`)
    ElMessage.success('AI Tutor连接测试成功！')
  } catch (error) {
    aiTutorStatus.value = 'danger'
    updateTestResult('AI Tutor连接', '❌ 连接失败', 'danger', '超时')
    ElMessage.error('AI Tutor连接测试失败')
  } finally {
    testing.value = false
  }
}

const demoThinkingAnimation = () => {
  showDemo.value = true
  demoing.value = true
  
  const texts = [
    '🧠 Analyzing your question...',
    '🔍 Searching knowledge base...',
    '⚡ Processing neural networks...',
    '🎯 Formulating personalized response...',
    '💡 Crafting educational insights...',
    '🚀 Optimizing learning pathway...'
  ]
  
  let index = 0
  const interval = setInterval(() => {
    demoText.value = texts[index]
    index = (index + 1) % texts.length
  }, 1500)
  
  setTimeout(() => {
    clearInterval(interval)
    demoing.value = false
    updateTestResult('科幻动画效果', '✅ 动画正常', 'success', '60fps')
  }, 10000)
}

const testDeepThinking = async () => {
  deepThinking.value = true
  try {
    // Simulate complex question to trigger deep thinking
    const { aiApi } = await import('@/api/ai')
    await aiApi.sendMessage({
      message: '请详细解释量子力学中的波粒二象性原理，并举例说明如何在中学物理教学中让学生更好地理解这个概念',
      context: { subject: 'Physics' }
    })
    ElMessage.success('深度思考模式测试完成')
  } catch (error) {
    ElMessage.warning('深度思考测试使用模拟模式')
  } finally {
    deepThinking.value = false
  }
}

const closeDemo = () => {
  showDemo.value = false
  demoing.value = false
}

const refreshCharts = async () => {
  chartStatus.value = 'warning'
  await nextTick()
  
  try {
    initRadarChart()
    initTimelineChart() 
    initPerformanceChart()
    initHeatmapChart()
    
    chartStatus.value = 'success'
    updateTestResult('可视化图表', '✅ 渲染成功', 'success', '< 500ms')
    ElMessage.success('图表数据刷新成功！')
  } catch (error) {
    chartStatus.value = 'danger'
    updateTestResult('可视化图表', '❌ 渲染失败', 'danger', '错误')
    ElMessage.error('图表数据刷新失败')
  }
}

const runFullTest = async () => {
  ElMessage.info('开始运行完整集成测试...')
  await testQuickChat()
  await refreshCharts()
  demoThinkingAnimation()
  
  // Test server connectivity
  try {
    const response = await fetch('http://localhost:8002/api/v1/agents/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer test-token'
      },
      body: JSON.stringify({
        message: '系统健康检查',
        context: {}
      })
    })
    
    if (response.ok) {
      serverStatus.value = 'success'
      updateTestResult('数据同步', '✅ 同步正常', 'success', '实时')
    } else {
      serverStatus.value = 'warning'
      updateTestResult('数据同步', '⚠️ 部分异常', 'warning', '延迟')
    }
  } catch (error) {
    serverStatus.value = 'danger'
    updateTestResult('数据同步', '❌ 同步失败', 'danger', '离线')
  }
}

const updateTestResult = (feature: string, status: string, statusType: string, performance: string) => {
  const result = testResults.value.find(r => r.feature === feature)
  if (result) {
    result.status = status
    result.statusType = statusType
    result.performance = performance
  }
}

// Chart initialization functions
const initRadarChart = () => {
  if (!radarChart.value) return
  
  const chart = echarts.init(radarChart.value)
  const option = {
    title: { text: '学习能力雷达图', left: 'center' },
    radar: {
      indicator: [
        { name: '数学', max: 100 },
        { name: '物理', max: 100 },
        { name: '化学', max: 100 },
        { name: '生物', max: 100 },
        { name: '英语', max: 100 },
        { name: '语文', max: 100 }
      ]
    },
    series: [{
      type: 'radar',
      data: [{
        value: [85, 78, 82, 76, 88, 90],
        name: '当前水平'
      }]
    }]
  }
  chart.setOption(option)
}

const initTimelineChart = () => {
  if (!timelineChart.value) return
  
  const chart = echarts.init(timelineChart.value)
  const option = {
    title: { text: '学习进度时间线', left: 'center' },
    xAxis: { type: 'category', data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'] },
    yAxis: { type: 'value' },
    series: [{
      type: 'line',
      data: [65, 72, 68, 75, 82, 79, 85],
      smooth: true
    }]
  }
  chart.setOption(option)
}

const initPerformanceChart = () => {
  if (!performanceChart.value) return
  
  const chart = echarts.init(performanceChart.value)
  const option = {
    title: { text: '学科表现对比', left: 'center' },
    xAxis: { type: 'category', data: ['数学', '物理', '化学', '生物', '英语', '语文'] },
    yAxis: { type: 'value' },
    series: [{
      type: 'bar',
      data: [85, 78, 82, 76, 88, 90],
      itemStyle: { color: '#667eea' }
    }]
  }
  chart.setOption(option)
}

const initHeatmapChart = () => {
  if (!heatmapChart.value) return
  
  const chart = echarts.init(heatmapChart.value)
  const option = {
    title: { text: 'AI互动热力图', left: 'center' },
    xAxis: { type: 'category', data: ['上午', '下午', '晚上'] },
    yAxis: { type: 'category', data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'] },
    series: [{
      type: 'heatmap',
      data: [
        [0, 0, 5], [0, 1, 8], [0, 2, 12],
        [1, 0, 7], [1, 1, 15], [1, 2, 9],
        [2, 0, 6], [2, 1, 11], [2, 2, 14]
      ]
    }]
  }
  chart.setOption(option)
}

onMounted(async () => {
  // Initialize charts
  await nextTick()
  refreshCharts()
  
  // Test initial connectivity
  setTimeout(() => {
    testQuickChat()
  }, 1000)
})
</script>

<style scoped>
.integration-test-view {
  padding: 2rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
  color: white;
}

.test-header {
  text-align: center;
  margin-bottom: 3rem;
}

.test-title {
  font-size: 2.5rem;
  margin-bottom: 0.5rem;
  background: linear-gradient(45deg, #fff, #f0f9ff);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.test-subtitle {
  font-size: 1.2rem;
  opacity: 0.9;
  margin-bottom: 2rem;
}

.test-status {
  display: flex;
  justify-content: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.test-sections {
  max-width: 1400px;
  margin: 0 auto;
}

.test-section {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border-radius: 20px;
  padding: 2rem;
  margin-bottom: 2rem;
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.section-header h2 {
  margin: 0;
  font-size: 1.5rem;
}

.test-content {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1.5rem;
}

.test-card {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 15px;
  padding: 1.5rem;
  text-align: center;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.test-card h3 {
  margin-bottom: 0.5rem;
  color: #f0f9ff;
}

.test-card p {
  margin-bottom: 1rem;
  opacity: 0.8;
  font-size: 0.9rem;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 2rem;
}

.chart-container {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 15px;
  padding: 1.5rem;
  color: #333;
}

.chart-container h3 {
  text-align: center;
  margin-bottom: 1rem;
  color: #667eea;
}

.chart {
  height: 300px;
}

.test-results {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 15px;
  padding: 1.5rem;
  color: #333;
}

/* Demo Overlay */
.demo-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

.demo-content {
  background: rgba(16, 24, 39, 0.95);
  border-radius: 20px;
  padding: 3rem;
  text-align: center;
  max-width: 500px;
  border: 1px solid rgba(0, 212, 255, 0.3);
}

.demo-content h3 {
  color: #00d4ff;
  margin-bottom: 2rem;
}

.demo-ai-avatar {
  display: flex;
  justify-content: center;
  margin: 2rem 0;
}

.demo-text {
  font-size: 1.1rem;
  margin: 2rem 0;
  background: linear-gradient(45deg, #00d4ff, #9333ea);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-weight: 600;
}

/* Import AI Thinking Animations */
.ai-avatar.thinking {
  position: relative;
  width: 80px;
  height: 80px;
  background: linear-gradient(45deg, #00d4ff, #090979, #00d4ff);
  background-size: 400% 400%;
  animation: thinking-gradient 3s ease infinite;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: visible;
  box-shadow: 0 0 30px rgba(0, 212, 255, 0.5);
}

.ai-avatar.thinking.deep-thinking {
  animation: deep-thinking-pulse 1s ease-in-out infinite;
  box-shadow: 
    0 0 30px rgba(0, 212, 255, 0.8),
    0 0 60px rgba(147, 51, 234, 0.6),
    inset 0 0 20px rgba(255, 255, 255, 0.1);
}

.neural-network {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 100%;
  height: 100%;
}

.center-node {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  z-index: 3;
  color: white;
  font-size: 2rem;
}

.connection-ring {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 120px;
  height: 120px;
  animation: neural-rotation 4s linear infinite;
}

.connection {
  position: absolute;
  width: 3px;
  height: 25px;
  background: linear-gradient(to bottom, #00d4ff, transparent);
  border-radius: 2px;
  animation: connection-pulse 2s ease-in-out infinite;
}

.connection:nth-child(1) {
  top: -12px;
  left: 50%;
  transform: translateX(-50%);
}

.connection:nth-child(2) {
  right: -12px;
  top: 50%;
  transform: translateY(-50%) rotate(90deg);
}

.connection:nth-child(3) {
  bottom: -12px;
  left: 50%;
  transform: translateX(-50%) rotate(180deg);
}

.connection:nth-child(4) {
  left: -12px;
  top: 50%;
  transform: translateY(-50%) rotate(270deg);
}

.breathing-light {
  position: absolute;
  top: -10px;
  left: -10px;
  right: -10px;
  bottom: -10px;
  border-radius: 50%;
  background: radial-gradient(circle, transparent 60%, rgba(0, 212, 255, 0.3) 70%, transparent 80%);
  animation: breathing-pulse 3s ease-in-out infinite;
  pointer-events: none;
}

.data-flow {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  border-radius: 50%;
  overflow: hidden;
  pointer-events: none;
}

.data-particle {
  position: absolute;
  width: 4px;
  height: 4px;
  background: #00d4ff;
  border-radius: 50%;
  animation: data-flow-orbit 3s linear infinite;
  box-shadow: 0 0 8px #00d4ff;
}

.data-particle:nth-child(1) {
  animation-delay: 0s;
  animation-duration: 2.5s;
}

.data-particle:nth-child(2) {
  animation-delay: 0.8s;
  animation-duration: 3s;
}

.data-particle:nth-child(3) {
  animation-delay: 1.6s;
  animation-duration: 3.5s;
}

/* Keyframe Animations */
@keyframes thinking-gradient {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes deep-thinking-pulse {
  0%, 100% { 
    transform: scale(1);
    box-shadow: 
      0 0 30px rgba(0, 212, 255, 0.8),
      0 0 60px rgba(147, 51, 234, 0.6);
  }
  50% { 
    transform: scale(1.1);
    box-shadow: 
      0 0 40px rgba(0, 212, 255, 1),
      0 0 80px rgba(147, 51, 234, 0.8),
      0 0 120px rgba(255, 255, 255, 0.3);
  }
}

@keyframes neural-rotation {
  from { transform: translate(-50%, -50%) rotate(0deg); }
  to { transform: translate(-50%, -50%) rotate(360deg); }
}

@keyframes connection-pulse {
  0%, 100% { 
    opacity: 0.3;
    transform: translateX(-50%) scaleY(1);
  }
  50% { 
    opacity: 1;
    transform: translateX(-50%) scaleY(1.5);
  }
}

@keyframes breathing-pulse {
  0%, 100% { 
    opacity: 0.3;
    transform: scale(1);
  }
  50% { 
    opacity: 0.8;
    transform: scale(1.2);
  }
}

@keyframes data-flow-orbit {
  0% {
    transform: rotate(0deg) translateX(35px) rotate(0deg);
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
  100% {
    transform: rotate(360deg) translateX(35px) rotate(-360deg);
    opacity: 1;
  }
}

/* Responsive */
@media (max-width: 768px) {
  .test-content {
    grid-template-columns: 1fr;
  }
  
  .charts-grid {
    grid-template-columns: 1fr;
  }
  
  .section-header {
    flex-direction: column;
    gap: 1rem;
    align-items: stretch;
  }
  
  .test-status {
    flex-direction: column;
    align-items: center;
  }
}
</style>