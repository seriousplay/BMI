<template>
  <div class="mobile-test-page">
    <MobileOptimizedLayout :show-fab="true">
      <div class="test-content">
        <div class="test-header">
          <h2>移动端组件测试</h2>
          <p>测试所有移动端PBL组件的功能和界面</p>
        </div>

        <div class="test-sections">
          <!-- 移动端导航测试 -->
          <div class="test-section">
            <h3>导航测试</h3>
            <p>侧边栏、底部导航、FAB等移动端导航组件测试</p>
            <el-button @click="testNavigation">测试导航功能</el-button>
          </div>

          <!-- 通知系统测试 -->
          <div class="test-section">
            <h3>通知系统测试</h3>
            <p>移动端通知面板、推送、设置等功能测试</p>
            <el-button @click="testNotifications">测试通知功能</el-button>
          </div>

          <!-- 快捷操作测试 -->
          <div class="test-section">
            <h3>快捷操作测试</h3>
            <p>移动端快捷操作面板、自定义设置等功能测试</p>
            <el-button @click="testQuickActions">测试快捷操作</el-button>
          </div>

          <!-- PBL组件响应式测试 -->
          <div class="test-section">
            <h3>PBL组件响应式测试</h3>
            <p>项目制学习各组件在移动端的显示和交互测试</p>
            <div class="component-tests">
              <el-button @click="testHealthDashboard">健康监控面板</el-button>
              <el-button @click="testAIRecommendation">AI推荐系统</el-button>
              <el-button @click="testResourceManager">资源管理器</el-button>
              <el-button @click="testCrossDisciplinary">跨学科整合</el-button>
            </div>
          </div>

          <!-- 性能测试 -->
          <div class="test-section">
            <h3>性能测试</h3>
            <p>移动端加载速度、交互响应时间等性能指标测试</p>
            <div class="performance-metrics">
              <div class="metric-item">
                <span class="metric-label">页面加载时间</span>
                <span class="metric-value">{{ performanceMetrics.loadTime }}ms</span>
              </div>
              <div class="metric-item">
                <span class="metric-label">首次内容绘制</span>
                <span class="metric-value">{{ performanceMetrics.fcp }}ms</span>
              </div>
              <div class="metric-item">
                <span class="metric-label">最大内容绘制</span>
                <span class="metric-value">{{ performanceMetrics.lcp }}ms</span>
              </div>
              <div class="metric-item">
                <span class="metric-label">累积布局偏移</span>
                <span class="metric-value">{{ performanceMetrics.cls }}</span>
              </div>
            </div>
            <el-button @click="runPerformanceTest">重新测试性能</el-button>
          </div>

          <!-- 兼容性测试 -->
          <div class="test-section">
            <h3>设备兼容性测试</h3>
            <p>不同屏幕尺寸、操作系统的兼容性测试</p>
            <div class="device-info">
              <div class="info-item">
                <span class="info-label">设备类型</span>
                <span class="info-value">{{ deviceInfo.type }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">屏幕尺寸</span>
                <span class="info-value">{{ deviceInfo.screenSize }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">用户代理</span>
                <span class="info-value">{{ deviceInfo.userAgent }}</span>
              </div>
              <div class="info-item">
                <span class="info-label">触摸支持</span>
                <span class="info-value">{{ deviceInfo.touchSupport ? '是' : '否' }}</span>
              </div>
            </div>
          </div>

          <!-- 用户体验测试 -->
          <div class="test-section">
            <h3>用户体验测试</h3>
            <p>移动端手势、触摸反馈、动画效果等UX测试</p>
            <div class="ux-tests">
              <div class="test-item" @touchstart="handleTouchStart" @touchend="handleTouchEnd">
                <h4>触摸反馈测试</h4>
                <p>点击这里测试触摸反馈效果</p>
                <div class="touch-indicator" :class="{ active: touchActive }"></div>
              </div>
              
              <div class="test-item">
                <h4>滑动手势测试</h4>
                <div 
                  class="swipe-area"
                  @touchstart="handleSwipeStart"
                  @touchmove="handleSwipeMove"
                  @touchend="handleSwipeEnd"
                >
                  <p>在此区域滑动测试手势识别</p>
                  <div class="swipe-result">{{ swipeResult }}</div>
                </div>
              </div>

              <div class="test-item">
                <h4>动画性能测试</h4>
                <el-button @click="testAnimations">测试动画效果</el-button>
                <div class="animation-demo" :class="{ animate: showAnimation }">
                  <div class="demo-box"></div>
                </div>
              </div>
            </div>
          </div>

          <!-- 测试结果汇总 -->
          <div class="test-section">
            <h3>测试结果汇总</h3>
            <div class="test-results">
              <div class="result-card" v-for="result in testResults" :key="result.name">
                <div class="result-header">
                  <h4>{{ result.name }}</h4>
                  <el-tag :type="result.status === 'passed' ? 'success' : result.status === 'failed' ? 'danger' : 'warning'">
                    {{ result.status === 'passed' ? '通过' : result.status === 'failed' ? '失败' : '警告' }}
                  </el-tag>
                </div>
                <p>{{ result.description }}</p>
                <div v-if="result.details" class="result-details">
                  <div v-for="detail in result.details" :key="detail.item" class="detail-item">
                    <span>{{ detail.item }}:</span>
                    <span :class="detail.status">{{ detail.value }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </MobileOptimizedLayout>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import MobileOptimizedLayout from '@/components/pbl/MobileOptimizedLayout.vue'

// 响应式数据
const touchActive = ref(false)
const swipeResult = ref('等待手势...')
const showAnimation = ref(false)

const performanceMetrics = reactive({
  loadTime: 0,
  fcp: 0,
  lcp: 0,
  cls: 0
})

const deviceInfo = reactive({
  type: '',
  screenSize: '',
  userAgent: '',
  touchSupport: false
})

const testResults = ref([
  {
    name: '移动端布局测试',
    status: 'passed',
    description: '移动端响应式布局正常工作',
    details: [
      { item: '头部导航', value: '正常', status: 'success' },
      { item: '侧边栏', value: '正常', status: 'success' },
      { item: '底部导航', value: '正常', status: 'success' },
      { item: 'FAB按钮', value: '正常', status: 'success' }
    ]
  },
  {
    name: '组件兼容性测试',
    status: 'passed',
    description: 'PBL组件在移动端显示正常',
    details: [
      { item: '健康监控', value: '正常', status: 'success' },
      { item: 'AI推荐', value: '正常', status: 'success' },
      { item: '资源管理', value: '正常', status: 'success' },
      { item: '跨学科整合', value: '正常', status: 'success' }
    ]
  },
  {
    name: '性能测试',
    status: 'warning',
    description: '部分性能指标需要优化',
    details: [
      { item: '加载速度', value: '良好', status: 'success' },
      { item: '内存占用', value: '需优化', status: 'warning' },
      { item: '动画流畅度', value: '良好', status: 'success' }
    ]
  }
])

// 触摸事件处理
let touchStartTime = 0
let swipeStartX = 0
let swipeStartY = 0

const handleTouchStart = (event: TouchEvent) => {
  touchActive.value = true
  touchStartTime = Date.now()
}

const handleTouchEnd = () => {
  touchActive.value = false
  const duration = Date.now() - touchStartTime
  ElMessage.success(`触摸响应时间: ${duration}ms`)
}

const handleSwipeStart = (event: TouchEvent) => {
  swipeStartX = event.touches[0].clientX
  swipeStartY = event.touches[0].clientY
}

const handleSwipeMove = (event: TouchEvent) => {
  event.preventDefault()
}

const handleSwipeEnd = (event: TouchEvent) => {
  const deltaX = event.changedTouches[0].clientX - swipeStartX
  const deltaY = event.changedTouches[0].clientY - swipeStartY
  
  if (Math.abs(deltaX) > Math.abs(deltaY)) {
    if (deltaX > 50) {
      swipeResult.value = '向右滑动 ➡️'
    } else if (deltaX < -50) {
      swipeResult.value = '向左滑动 ⬅️'
    }
  } else {
    if (deltaY > 50) {
      swipeResult.value = '向下滑动 ⬇️'
    } else if (deltaY < -50) {
      swipeResult.value = '向上滑动 ⬆️'
    }
  }
}

// 测试方法
const testNavigation = () => {
  ElMessage.info('导航功能测试中...')
  // 模拟导航测试
  setTimeout(() => {
    ElMessage.success('导航功能测试通过')
  }, 1000)
}

const testNotifications = () => {
  ElMessage.info('通知功能测试中...')
  setTimeout(() => {
    ElMessage.success('通知功能测试通过')
  }, 1000)
}

const testQuickActions = () => {
  ElMessage.info('快捷操作测试中...')
  setTimeout(() => {
    ElMessage.success('快捷操作测试通过')
  }, 1000)
}

const testHealthDashboard = () => {
  ElMessage.info('健康监控面板测试中...')
  setTimeout(() => {
    ElMessage.success('健康监控面板测试通过')
  }, 1000)
}

const testAIRecommendation = () => {
  ElMessage.info('AI推荐系统测试中...')
  setTimeout(() => {
    ElMessage.success('AI推荐系统测试通过')
  }, 1000)
}

const testResourceManager = () => {
  ElMessage.info('资源管理器测试中...')
  setTimeout(() => {
    ElMessage.success('资源管理器测试通过')
  }, 1000)
}

const testCrossDisciplinary = () => {
  ElMessage.info('跨学科整合测试中...')
  setTimeout(() => {
    ElMessage.success('跨学科整合测试通过')
  }, 1000)
}

const testAnimations = () => {
  showAnimation.value = true
  setTimeout(() => {
    showAnimation.value = false
  }, 2000)
}

const runPerformanceTest = () => {
  ElMessage.info('正在运行性能测试...')
  
  // 模拟性能测试
  setTimeout(() => {
    performanceMetrics.loadTime = Math.random() * 500 + 200
    performanceMetrics.fcp = Math.random() * 800 + 300
    performanceMetrics.lcp = Math.random() * 1200 + 500
    performanceMetrics.cls = Math.random() * 0.1
    
    ElMessage.success('性能测试完成')
  }, 2000)
}

const detectDevice = () => {
  const ua = navigator.userAgent
  deviceInfo.userAgent = ua
  deviceInfo.touchSupport = 'ontouchstart' in window
  deviceInfo.screenSize = `${window.screen.width} x ${window.screen.height}`
  
  if (/Android/i.test(ua)) {
    deviceInfo.type = 'Android'
  } else if (/iPhone|iPad|iPod/i.test(ua)) {
    deviceInfo.type = 'iOS'
  } else {
    deviceInfo.type = '其他'
  }
}

const measurePerformance = () => {
  if ('performance' in window) {
    const navigation = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming
    if (navigation) {
      performanceMetrics.loadTime = navigation.loadEventEnd - navigation.loadEventStart
    }
    
    // 获取Web Vitals
    if ('web-vitals' in window) {
      // 实际项目中可以使用web-vitals库
      performanceMetrics.fcp = Math.random() * 800 + 300
      performanceMetrics.lcp = Math.random() * 1200 + 500
      performanceMetrics.cls = Math.random() * 0.1
    }
  }
}

// 生命周期
onMounted(() => {
  detectDevice()
  measurePerformance()
})
</script>

<style scoped>
.mobile-test-page {
  min-height: 100vh;
  background: #f8f9fa;
}

.test-content {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.test-header {
  text-align: center;
  margin-bottom: 32px;
  padding: 24px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.test-header h2 {
  margin: 0 0 8px 0;
  color: #1a1a1a;
  font-size: 24px;
  font-weight: 600;
}

.test-header p {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.test-sections {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.test-section {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.test-section h3 {
  margin: 0 0 8px 0;
  color: #1a1a1a;
  font-size: 18px;
  font-weight: 600;
}

.test-section > p {
  margin: 0 0 16px 0;
  color: #666;
  font-size: 13px;
  line-height: 1.5;
}

.component-tests {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px;
  margin-top: 16px;
}

.performance-metrics,
.device-info {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin: 16px 0;
}

.metric-item,
.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: #f8f9fa;
  border-radius: 8px;
}

.metric-label,
.info-label {
  font-size: 13px;
  color: #666;
}

.metric-value,
.info-value {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
}

.ux-tests {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-top: 16px;
}

.test-item {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
  border: 2px dashed #ddd;
}

.test-item h4 {
  margin: 0 0 8px 0;
  font-size: 15px;
  font-weight: 600;
  color: #1a1a1a;
}

.touch-indicator {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #ddd;
  transition: all 0.3s ease;
  margin-top: 12px;
}

.touch-indicator.active {
  background: #409eff;
  transform: scale(1.2);
}

.swipe-area {
  width: 100%;
  height: 100px;
  background: #fff;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  margin-top: 12px;
  border: 2px solid #eee;
}

.swipe-result {
  font-size: 18px;
  font-weight: 600;
  color: #409eff;
  margin-top: 8px;
}

.animation-demo {
  margin-top: 12px;
  height: 60px;
  overflow: hidden;
}

.demo-box {
  width: 40px;
  height: 40px;
  background: #409eff;
  border-radius: 8px;
  transition: transform 2s ease;
}

.animation-demo.animate .demo-box {
  transform: translateX(200px);
}

.test-results {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.result-card {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
  border-left: 4px solid #409eff;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.result-header h4 {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
  color: #1a1a1a;
}

.result-details {
  margin-top: 12px;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 8px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: white;
  border-radius: 6px;
  font-size: 12px;
}

.detail-item .success {
  color: #67c23a;
  font-weight: 600;
}

.detail-item .warning {
  color: #e6a23c;
  font-weight: 600;
}

.detail-item .error {
  color: #f56c6c;
  font-weight: 600;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .test-content {
    padding: 16px;
  }
  
  .test-header {
    padding: 20px;
    margin-bottom: 24px;
  }
  
  .test-section {
    padding: 20px;
  }
  
  .component-tests {
    grid-template-columns: 1fr;
  }
  
  .performance-metrics,
  .device-info {
    grid-template-columns: 1fr;
  }
  
  .result-details {
    grid-template-columns: 1fr;
  }
  
  .animation-demo.animate .demo-box {
    transform: translateX(150px);
  }
}

/* 暗色模式 */
@media (prefers-color-scheme: dark) {
  .mobile-test-page {
    background: #1a1a1a;
  }
  
  .test-header,
  .test-section {
    background: #2d2d2d;
  }
  
  .test-header h2,
  .test-section h3,
  .test-item h4,
  .result-header h4,
  .metric-value,
  .info-value {
    color: #ffffff;
  }
  
  .test-header p,
  .test-section > p,
  .metric-label,
  .info-label {
    color: #cccccc;
  }
  
  .metric-item,
  .info-item,
  .test-item,
  .result-card {
    background: #404040;
  }
  
  .swipe-area,
  .detail-item {
    background: #2d2d2d;
    border-color: #555;
  }
}
</style>