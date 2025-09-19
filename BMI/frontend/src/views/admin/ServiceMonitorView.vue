<template>
  <div class="service-monitor">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h1>服务监控仪表板</h1>
          <p>实时监控系统服务状态和性能指标</p>
        </div>
        <div class="header-right">
          <el-button type="primary" icon="Refresh" @click="refreshServices">
            刷新数据
          </el-button>
          <el-button icon="Setting" @click="showSettingsDialog">
            监控设置
          </el-button>
        </div>
      </div>
    </div>

    <!-- 系统概览卡片 -->
    <el-row :gutter="20" class="overview-row">
      <el-col :span="6">
        <el-card class="overview-card">
          <div class="overview-item">
            <el-icon class="overview-icon running"><CircleCheck /></el-icon>
            <div class="overview-info">
              <div class="overview-number">{{ systemOverview.running }}</div>
              <div class="overview-label">运行中服务</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="overview-card">
          <div class="overview-item">
            <el-icon class="overview-icon stopped"><CircleClose /></el-icon>
            <div class="overview-info">
              <div class="overview-number">{{ systemOverview.stopped }}</div>
              <div class="overview-label">停止服务</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="overview-card">
          <div class="overview-item">
            <el-icon class="overview-icon warning"><Warning /></el-icon>
            <div class="overview-info">
              <div class="overview-number">{{ systemOverview.warning }}</div>
              <div class="overview-label">告警服务</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="overview-card">
          <div class="overview-item">
            <el-icon class="overview-icon load"><Monitor /></el-icon>
            <div class="overview-info">
              <div class="overview-number">{{ systemOverview.loadAvg }}%</div>
              <div class="overview-label">系统负载</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 服务状态列表 -->
    <el-card class="services-card">
      <template #header>
        <div class="services-header">
          <span>服务状态监控</span>
          <div class="header-actions">
            <el-radio-group v-model="filterType" size="small" @change="filterServices">
              <el-radio-button label="all">全部</el-radio-button>
              <el-radio-button label="running">运行中</el-radio-button>
              <el-radio-button label="stopped">已停止</el-radio-button>
              <el-radio-button label="warning">告警</el-radio-button>
            </el-radio-group>
          </div>
        </div>
      </template>

      <el-table :data="filteredServices" v-loading="loading" row-key="id">
        <el-table-column prop="name" label="服务名称" width="200">
          <template #default="scope">
            <div class="service-name">
              <el-icon class="service-icon" :color="getServiceIconColor(scope.row.status)">
                <component :is="getServiceIcon(scope.row.type)" />
              </el-icon>
              <div>
                <div class="name">{{ scope.row.name }}</div>
                <div class="description">{{ scope.row.description }}</div>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="getStatusTagType(scope.row.status)" size="small">
              {{ getStatusLabel(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="port" label="端口" width="80" />
        <el-table-column prop="uptime" label="运行时间" width="150" />
        <el-table-column prop="cpu" label="CPU使用率" width="120">
          <template #default="scope">
            <el-progress 
              :percentage="scope.row.cpu" 
              :color="getProgressColor(scope.row.cpu)"
              :stroke-width="8"
            />
          </template>
        </el-table-column>
        <el-table-column prop="memory" label="内存使用" width="120">
          <template #default="scope">
            <el-progress 
              :percentage="scope.row.memory" 
              :color="getProgressColor(scope.row.memory)"
              :stroke-width="8"
            />
          </template>
        </el-table-column>
        <el-table-column prop="requests" label="请求数/分钟" width="120" />
        <el-table-column prop="errorRate" label="错误率" width="100">
          <template #default="scope">
            <span :class="{ 'error-high': scope.row.errorRate > 5 }">
              {{ scope.row.errorRate }}%
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="scope">
            <el-button 
              v-if="scope.row.status === 'stopped'" 
              type="success" 
              text 
              size="small" 
              @click="startService(scope.row)"
            >
              启动
            </el-button>
            <el-button 
              v-if="scope.row.status === 'running'" 
              type="warning" 
              text 
              size="small" 
              @click="stopService(scope.row)"
            >
              停止
            </el-button>
            <el-button 
              type="primary" 
              text 
              size="small" 
              @click="restartService(scope.row)"
            >
              重启
            </el-button>
            <el-button 
              type="info" 
              text 
              size="small" 
              @click="viewLogs(scope.row)"
            >
              日志
            </el-button>
            <el-button 
              type="primary" 
              text 
              size="small" 
              @click="viewDetails(scope.row)"
            >
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 性能图表 -->
    <el-row :gutter="20" class="charts-row">
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>CPU使用率趋势</span>
          </template>
          <div class="chart-container" ref="cpuChartRef"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>内存使用趋势</span>
          </template>
          <div class="chart-container" ref="memoryChartRef"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="charts-row">
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>请求量统计</span>
          </template>
          <div class="chart-container" ref="requestChartRef"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span>响应时间分布</span>
          </template>
          <div class="chart-container" ref="responseTimeChartRef"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 服务详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      :title="`${currentService?.name} 详细信息`"
      width="800px"
    >
      <div v-if="currentService" class="service-details">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="服务名称">{{ currentService.name }}</el-descriptions-item>
          <el-descriptions-item label="服务类型">{{ currentService.type }}</el-descriptions-item>
          <el-descriptions-item label="运行状态">
            <el-tag :type="getStatusTagType(currentService.status)">
              {{ getStatusLabel(currentService.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="监听端口">{{ currentService.port }}</el-descriptions-item>
          <el-descriptions-item label="启动时间">{{ currentService.startTime }}</el-descriptions-item>
          <el-descriptions-item label="运行时间">{{ currentService.uptime }}</el-descriptions-item>
          <el-descriptions-item label="进程ID">{{ currentService.pid }}</el-descriptions-item>
          <el-descriptions-item label="工作目录">{{ currentService.workDir }}</el-descriptions-item>
          <el-descriptions-item label="配置文件">{{ currentService.configFile }}</el-descriptions-item>
          <el-descriptions-item label="日志文件">{{ currentService.logFile }}</el-descriptions-item>
        </el-descriptions>

        <h3 style="margin-top: 20px;">环境变量</h3>
        <el-table :data="currentService.env" size="small">
          <el-table-column prop="key" label="变量名" width="200" />
          <el-table-column prop="value" label="值" />
        </el-table>

        <h3 style="margin-top: 20px;">健康检查</h3>
        <div class="health-check">
          <el-tag :type="currentService.health.status === 'healthy' ? 'success' : 'danger'">
            {{ currentService.health.status === 'healthy' ? '健康' : '异常' }}
          </el-tag>
          <span style="margin-left: 10px;">最后检查: {{ currentService.health.lastCheck }}</span>
        </div>
      </div>
    </el-dialog>

    <!-- 日志查看对话框 -->
    <el-dialog
      v-model="logDialogVisible"
      :title="`${currentService?.name} 服务日志`"
      width="1000px"
    >
      <div class="log-viewer">
        <div class="log-controls">
          <el-radio-group v-model="logLevel" size="small">
            <el-radio-button label="all">全部</el-radio-button>
            <el-radio-button label="error">错误</el-radio-button>
            <el-radio-button label="warn">警告</el-radio-button>
            <el-radio-button label="info">信息</el-radio-button>
          </el-radio-group>
          <el-button size="small" @click="clearLogs">清空</el-button>
          <el-button size="small" @click="downloadLogs">下载</el-button>
        </div>
        <div class="log-content" ref="logContentRef">
          <div 
            v-for="(log, index) in filteredLogs" 
            :key="index" 
            :class="['log-line', `log-${log.level}`]"
          >
            <span class="log-time">{{ log.time }}</span>
            <span class="log-level">{{ log.level.toUpperCase() }}</span>
            <span class="log-message">{{ log.message }}</span>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  CircleCheck, CircleClose, Warning, Monitor, Refresh, Setting,
  Connection, DataLine, Lightning, Coin, Microphone, VideoCamera
} from '@element-plus/icons-vue'

// 响应式数据
const loading = ref(false)
const filterType = ref('all')
const detailDialogVisible = ref(false)
const logDialogVisible = ref(false)
const logLevel = ref('all')
const currentService = ref(null)
const logContentRef = ref()

// 系统概览数据
const systemOverview = reactive({
  running: 7,
  stopped: 2,
  warning: 1,
  loadAvg: 68
})

// 服务列表数据
const services = ref([
  {
    id: 1,
    name: '北冥智学服务器',
    description: '主应用服务器',
    type: 'web',
    status: 'running',
    port: 8001,
    uptime: '2天 14小时',
    cpu: 45,
    memory: 62,
    requests: 1247,
    errorRate: 0.8,
    startTime: '2024-01-13 09:30:00',
    pid: 12345,
    workDir: '/Users/heyiqing/LLM/BMI',
    configFile: '/Users/heyiqing/LLM/BMI/.env',
    logFile: '/Users/heyiqing/LLM/BMI/logs/app.log',
    env: [
      { key: 'ENVIRONMENT', value: 'development' },
      { key: 'PORT', value: '8001' },
      { key: 'DATABASE_URL', value: 'postgresql://...' }
    ],
    health: {
      status: 'healthy',
      lastCheck: '2024-01-15 14:30:00'
    }
  },
  {
    id: 2,
    name: '管理员认证服务',
    description: 'Admin后台认证',
    type: 'auth',
    status: 'running',
    port: 8013,
    uptime: '1天 8小时',
    cpu: 12,
    memory: 25,
    requests: 89,
    errorRate: 0.0,
    startTime: '2024-01-14 06:15:00',
    pid: 12346,
    workDir: '/Users/heyiqing/LLM/BMI',
    configFile: '/Users/heyiqing/LLM/BMI/admin_auth_service.py',
    logFile: '/Users/heyiqing/LLM/BMI/logs/admin.log',
    env: [
      { key: 'JWT_SECRET', value: '***' },
      { key: 'PORT', value: '8013' }
    ],
    health: {
      status: 'healthy',
      lastCheck: '2024-01-15 14:30:00'
    }
  },
  {
    id: 3,
    name: 'AI代理服务',
    description: 'AI模型代理服务',
    type: 'ai',
    status: 'running',
    port: 8002,
    uptime: '3天 5小时',
    cpu: 78,
    memory: 89,
    requests: 2341,
    errorRate: 2.1,
    startTime: '2024-01-12 09:15:00',
    pid: 12347,
    workDir: '/Users/heyiqing/LLM/BMI',
    configFile: '/Users/heyiqing/LLM/BMI/ai-proxy-server.py',
    logFile: '/Users/heyiqing/LLM/BMI/logs/ai.log',
    env: [
      { key: 'OPENAI_API_KEY', value: '***' },
      { key: 'CLAUDE_API_KEY', value: '***' }
    ],
    health: {
      status: 'healthy',
      lastCheck: '2024-01-15 14:30:00'
    }
  },
  {
    id: 4,
    name: '语音识别服务',
    description: 'STT语音转文字',
    type: 'stt',
    status: 'running',
    port: 8010,
    uptime: '1天 16小时',
    cpu: 34,
    memory: 56,
    requests: 456,
    errorRate: 1.2,
    startTime: '2024-01-13 22:30:00',
    pid: 12348,
    workDir: '/Users/heyiqing/LLM/BMI',
    configFile: '/Users/heyiqing/LLM/BMI/stt_service.py',
    logFile: '/Users/heyiqing/LLM/BMI/logs/stt.log',
    env: [
      { key: 'STT_MODEL', value: 'whisper' },
      { key: 'PORT', value: '8010' }
    ],
    health: {
      status: 'healthy',
      lastCheck: '2024-01-15 14:30:00'
    }
  },
  {
    id: 5,
    name: '语音合成服务',
    description: 'TTS文字转语音',
    type: 'tts',
    status: 'stopped',
    port: 8011,
    uptime: '-',
    cpu: 0,
    memory: 0,
    requests: 0,
    errorRate: 0,
    startTime: '-',
    pid: null,
    workDir: '/Users/heyiqing/LLM/BMI',
    configFile: '/Users/heyiqing/LLM/BMI/tts_service.py',
    logFile: '/Users/heyiqing/LLM/BMI/logs/tts.log',
    env: [
      { key: 'TTS_ENGINE', value: 'azure' },
      { key: 'PORT', value: '8011' }
    ],
    health: {
      status: 'down',
      lastCheck: '2024-01-15 14:30:00'
    }
  },
  {
    id: 6,
    name: '数据库服务',
    description: 'PostgreSQL数据库',
    type: 'database',
    status: 'running',
    port: 5432,
    uptime: '5天 12小时',
    cpu: 23,
    memory: 67,
    requests: 8967,
    errorRate: 0.1,
    startTime: '2024-01-10 08:00:00',
    pid: 12349,
    workDir: '/usr/local/var/postgres',
    configFile: '/usr/local/var/postgres/postgresql.conf',
    logFile: '/usr/local/var/log/postgres.log',
    env: [
      { key: 'PGDATA', value: '/usr/local/var/postgres' },
      { key: 'PGPORT', value: '5432' }
    ],
    health: {
      status: 'healthy',
      lastCheck: '2024-01-15 14:30:00'
    }
  },
  {
    id: 7,
    name: 'Redis缓存',
    description: 'Redis内存数据库',
    type: 'cache',
    status: 'warning',
    port: 6379,
    uptime: '4天 18小时',
    cpu: 15,
    memory: 89,
    requests: 12456,
    errorRate: 5.2,
    startTime: '2024-01-11 20:00:00',
    pid: 12350,
    workDir: '/usr/local/var/db/redis',
    configFile: '/usr/local/etc/redis.conf',
    logFile: '/usr/local/var/log/redis.log',
    env: [
      { key: 'REDIS_PORT', value: '6379' },
      { key: 'REDIS_PASSWORD', value: '***' }
    ],
    health: {
      status: 'warning',
      lastCheck: '2024-01-15 14:30:00'
    }
  }
])

// 日志数据
const logs = ref([
  { time: '2024-01-15 14:30:15', level: 'info', message: '服务启动成功' },
  { time: '2024-01-15 14:30:16', level: 'info', message: '监听端口 8001' },
  { time: '2024-01-15 14:30:17', level: 'warn', message: '数据库连接池达到最大值' },
  { time: '2024-01-15 14:30:18', level: 'error', message: 'API调用失败: timeout' },
  { time: '2024-01-15 14:30:19', level: 'info', message: '处理用户请求: /api/users' }
])

// 计算属性
const filteredServices = computed(() => {
  if (filterType.value === 'all') return services.value
  return services.value.filter(service => {
    switch (filterType.value) {
      case 'running':
        return service.status === 'running'
      case 'stopped':
        return service.status === 'stopped'
      case 'warning':
        return service.status === 'warning'
      default:
        return true
    }
  })
})

const filteredLogs = computed(() => {
  if (logLevel.value === 'all') return logs.value
  return logs.value.filter(log => log.level === logLevel.value)
})

// 方法
const getServiceIcon = (type: string) => {
  const icons = {
    web: 'Connection',
    auth: 'Connection',
    ai: 'Lightning',
    stt: 'Microphone',
    tts: 'VideoCamera',
    database: 'Coin',
    cache: 'DataLine'
  }
  return icons[type] || 'Connection'
}

const getServiceIconColor = (status: string) => {
  const colors = {
    running: '#67C23A',
    stopped: '#909399',
    warning: '#E6A23C',
    error: '#F56C6C'
  }
  return colors[status] || '#909399'
}

const getStatusTagType = (status: string) => {
  const types = {
    running: 'success',
    stopped: 'info',
    warning: 'warning',
    error: 'danger'
  }
  return types[status] || 'info'
}

const getStatusLabel = (status: string) => {
  const labels = {
    running: '运行中',
    stopped: '已停止',
    warning: '告警',
    error: '错误'
  }
  return labels[status] || status
}

const getProgressColor = (percentage: number) => {
  if (percentage < 50) return '#67C23A'
  if (percentage < 80) return '#E6A23C'
  return '#F56C6C'
}

const filterServices = () => {
  // 过滤逻辑已在computed中实现
}

const refreshServices = () => {
  loading.value = true
  setTimeout(() => {
    loading.value = false
    ElMessage.success('数据刷新成功')
  }, 1000)
}

const startService = (service: any) => {
  ElMessageBox.confirm(`确定要启动 ${service.name} 服务吗？`, '启动服务', {
    type: 'info'
  }).then(() => {
    service.status = 'running'
    ElMessage.success('服务启动成功')
  })
}

const stopService = (service: any) => {
  ElMessageBox.confirm(`确定要停止 ${service.name} 服务吗？`, '停止服务', {
    type: 'warning'
  }).then(() => {
    service.status = 'stopped'
    ElMessage.success('服务已停止')
  })
}

const restartService = (service: any) => {
  ElMessageBox.confirm(`确定要重启 ${service.name} 服务吗？`, '重启服务', {
    type: 'warning'
  }).then(() => {
    ElMessage.success('服务重启成功')
  })
}

const viewDetails = (service: any) => {
  currentService.value = service
  detailDialogVisible.value = true
}

const viewLogs = (service: any) => {
  currentService.value = service
  logDialogVisible.value = true
}

const clearLogs = () => {
  logs.value = []
  ElMessage.success('日志已清空')
}

const downloadLogs = () => {
  ElMessage.success('日志下载成功')
}

const showSettingsDialog = () => {
  ElMessage.info('监控设置功能开发中')
}

// 图表初始化
const initCharts = () => {
  // 这里可以集成ECharts或其他图表库
  // 由于示例中没有引入图表库，这里只是占位
  console.log('初始化图表')
}

// 自动刷新
let refreshTimer: NodeJS.Timeout | null = null

const startAutoRefresh = () => {
  refreshTimer = setInterval(() => {
    // 模拟数据更新
    services.value.forEach(service => {
      if (service.status === 'running') {
        service.cpu = Math.max(0, service.cpu + (Math.random() - 0.5) * 10)
        service.memory = Math.max(0, service.memory + (Math.random() - 0.5) * 5)
        service.requests = Math.floor(service.requests + Math.random() * 100)
      }
    })
  }, 5000)
}

const stopAutoRefresh = () => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
    refreshTimer = null
  }
}

// 生命周期
onMounted(() => {
  initCharts()
  startAutoRefresh()
})

onUnmounted(() => {
  stopAutoRefresh()
})
</script>

<style scoped>
.service-monitor {
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}

.page-header {
  margin-bottom: 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-left h1 {
  margin: 0 0 5px 0;
  color: #2c3e50;
  font-size: 24px;
}

.header-left p {
  margin: 0;
  color: #7f8c8d;
  font-size: 14px;
}

.overview-row {
  margin-bottom: 20px;
}

.overview-card {
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.overview-item {
  display: flex;
  align-items: center;
  gap: 15px;
}

.overview-icon {
  font-size: 32px;
}

.overview-icon.running {
  color: #67C23A;
}

.overview-icon.stopped {
  color: #909399;
}

.overview-icon.warning {
  color: #E6A23C;
}

.overview-icon.load {
  color: #409EFF;
}

.overview-info {
  flex: 1;
}

.overview-number {
  font-size: 24px;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 5px;
}

.overview-label {
  font-size: 14px;
  color: #7f8c8d;
}

.services-card {
  margin-bottom: 20px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.services-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.service-name {
  display: flex;
  align-items: center;
  gap: 10px;
}

.service-icon {
  font-size: 20px;
}

.name {
  font-weight: 500;
  color: #2c3e50;
}

.description {
  font-size: 12px;
  color: #7f8c8d;
  margin-top: 2px;
}

.error-high {
  color: #F56C6C;
  font-weight: 600;
}

.charts-row {
  margin-bottom: 20px;
}

.chart-card {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.chart-container {
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #7f8c8d;
  background: #f8f9fa;
  border-radius: 4px;
}

.service-details {
  padding: 10px 0;
}

.health-check {
  display: flex;
  align-items: center;
  padding: 10px;
  background: #f8f9fa;
  border-radius: 4px;
}

.log-viewer {
  height: 500px;
  display: flex;
  flex-direction: column;
}

.log-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  background: #f8f9fa;
  border-radius: 4px 4px 0 0;
}

.log-content {
  flex: 1;
  padding: 10px;
  background: #1e1e1e;
  color: #fff;
  font-family: 'Courier New', monospace;
  font-size: 12px;
  overflow-y: auto;
  border-radius: 0 0 4px 4px;
}

.log-line {
  display: flex;
  gap: 10px;
  margin-bottom: 5px;
  padding: 2px 5px;
  border-radius: 2px;
}

.log-line.log-error {
  background: rgba(245, 108, 108, 0.2);
}

.log-line.log-warn {
  background: rgba(230, 162, 60, 0.2);
}

.log-line.log-info {
  background: rgba(64, 158, 255, 0.2);
}

.log-time {
  color: #7f8c8d;
  white-space: nowrap;
}

.log-level {
  color: #67C23A;
  font-weight: 600;
  width: 50px;
  white-space: nowrap;
}

.log-message {
  flex: 1;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .service-monitor {
    padding: 12px;
  }
  
  .header-content {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }
  
  .overview-row .el-col {
    margin-bottom: 12px;
  }
}
</style>