<template>
  <div class="log-management">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h1>日志管理与分析</h1>
          <p>系统日志查看、搜索和分析工具</p>
        </div>
        <div class="header-right">
          <el-button type="primary" icon="Refresh" @click="refreshLogs">
            刷新日志
          </el-button>
          <el-button icon="Download" @click="exportLogs">
            导出日志
          </el-button>
          <el-button icon="Setting" @click="showSettings">
            日志设置
          </el-button>
        </div>
      </div>
    </div>

    <!-- 日志统计概览 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <el-icon class="stat-icon total"><Document /></el-icon>
            <div class="stat-info">
              <div class="stat-number">{{ logStats.total }}</div>
              <div class="stat-label">总日志条数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <el-icon class="stat-icon error"><CircleClose /></el-icon>
            <div class="stat-info">
              <div class="stat-number">{{ logStats.errors }}</div>
              <div class="stat-label">错误日志</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <el-icon class="stat-icon warning"><Warning /></el-icon>
            <div class="stat-info">
              <div class="stat-number">{{ logStats.warnings }}</div>
              <div class="stat-label">警告日志</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-item">
            <el-icon class="stat-icon today"><Clock /></el-icon>
            <div class="stat-info">
              <div class="stat-number">{{ logStats.todayCount }}</div>
              <div class="stat-label">今日新增</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 日志筛选和搜索 -->
    <el-card class="filter-card">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-select v-model="filters.service" placeholder="选择服务" clearable>
            <el-option label="全部服务" value="" />
            <el-option 
              v-for="service in serviceList" 
              :key="service.value" 
              :label="service.label" 
              :value="service.value" 
            />
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-select v-model="filters.level" placeholder="日志级别" clearable>
            <el-option label="全部级别" value="" />
            <el-option label="错误" value="error" />
            <el-option label="警告" value="warn" />
            <el-option label="信息" value="info" />
            <el-option label="调试" value="debug" />
          </el-select>
        </el-col>
        <el-col :span="8">
          <el-date-picker
            v-model="filters.dateRange"
            type="datetimerange"
            start-placeholder="开始时间"
            end-placeholder="结束时间"
            format="YYYY-MM-DD HH:mm:ss"
            value-format="YYYY-MM-DD HH:mm:ss"
          />
        </el-col>
        <el-col :span="6">
          <el-input
            v-model="filters.keyword"
            placeholder="搜索日志内容"
            prefix-icon="Search"
            clearable
          />
        </el-col>
      </el-row>
      <el-row style="margin-top: 15px;">
        <el-col :span="24">
          <el-button type="primary" icon="Search" @click="searchLogs">搜索</el-button>
          <el-button icon="Refresh" @click="resetFilters">重置</el-button>
          <el-button icon="Filter" @click="toggleAdvancedFilter">高级筛选</el-button>
          <div style="float: right;">
            <el-switch
              v-model="autoRefresh"
              inline-prompt
              active-text="自动刷新"
              inactive-text="手动刷新"
              @change="toggleAutoRefresh"
            />
          </div>
        </el-col>
      </el-row>
    </el-card>

    <!-- 高级筛选面板 -->
    <el-card v-show="showAdvancedFilter" class="advanced-filter">
      <template #header>
        <span>高级筛选条件</span>
      </template>
      <el-row :gutter="20">
        <el-col :span="6">
          <el-form-item label="IP地址">
            <el-input v-model="advancedFilters.ip" placeholder="IP地址" />
          </el-form-item>
        </el-col>
        <el-col :span="6">
          <el-form-item label="用户ID">
            <el-input v-model="advancedFilters.userId" placeholder="用户ID" />
          </el-form-item>
        </el-col>
        <el-col :span="6">
          <el-form-item label="请求路径">
            <el-input v-model="advancedFilters.path" placeholder="API路径" />
          </el-form-item>
        </el-col>
        <el-col :span="6">
          <el-form-item label="状态码">
            <el-select v-model="advancedFilters.statusCode" placeholder="HTTP状态码">
              <el-option label="200" value="200" />
              <el-option label="400" value="400" />
              <el-option label="401" value="401" />
              <el-option label="403" value="403" />
              <el-option label="404" value="404" />
              <el-option label="500" value="500" />
            </el-select>
          </el-form-item>
        </el-col>
      </el-row>
    </el-card>

    <!-- 日志列表 -->
    <el-card class="logs-card">
      <template #header>
        <div class="logs-header">
          <span>日志列表 ({{ pagination.total }} 条)</span>
          <div class="header-actions">
            <el-radio-group v-model="viewMode" size="small">
              <el-radio-button label="table">表格视图</el-radio-button>
              <el-radio-button label="raw">原始日志</el-radio-button>
            </el-radio-group>
          </div>
        </div>
      </template>

      <!-- 表格视图 -->
      <div v-if="viewMode === 'table'">
        <el-table 
          :data="logList" 
          v-loading="loading" 
          row-key="id"
          :row-class-name="getRowClassName"
          @row-click="viewLogDetail"
        >
          <el-table-column prop="timestamp" label="时间" width="180" sortable>
            <template #default="scope">
              <span class="timestamp">{{ formatTime(scope.row.timestamp) }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="level" label="级别" width="80">
            <template #default="scope">
              <el-tag :type="getLevelTagType(scope.row.level)" size="small">
                {{ scope.row.level.toUpperCase() }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="service" label="服务" width="120" />
          <el-table-column prop="message" label="消息" min-width="300">
            <template #default="scope">
              <div class="log-message" :title="scope.row.message">
                {{ truncateMessage(scope.row.message) }}
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="ip" label="IP地址" width="120" />
          <el-table-column prop="userId" label="用户" width="100" />
          <el-table-column label="操作" width="120" fixed="right">
            <template #default="scope">
              <el-button type="primary" text size="small" @click.stop="viewLogDetail(scope.row)">
                详情
              </el-button>
              <el-button type="warning" text size="small" @click.stop="copyLog(scope.row)">
                复制
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 原始日志视图 -->
      <div v-else class="raw-logs">
        <div class="log-controls">
          <el-button size="small" @click="copyAllLogs">复制全部</el-button>
          <el-button size="small" @click="clearLogDisplay">清空显示</el-button>
        </div>
        <div class="raw-log-content" ref="rawLogRef">
          <div 
            v-for="(log, index) in logList" 
            :key="index" 
            :class="['raw-log-line', `level-${log.level}`]"
          >
            <span class="log-time">{{ log.timestamp }}</span>
            <span class="log-level">[{{ log.level.toUpperCase() }}]</span>
            <span class="log-service">[{{ log.service }}]</span>
            <span class="log-msg">{{ log.message }}</span>
            <span v-if="log.details" class="log-details">{{ JSON.stringify(log.details) }}</span>
          </div>
        </div>
      </div>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.currentPage"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[50, 100, 200, 500]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 日志详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="日志详情"
      width="800px"
    >
      <div v-if="selectedLog" class="log-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="时间">{{ selectedLog.timestamp }}</el-descriptions-item>
          <el-descriptions-item label="级别">
            <el-tag :type="getLevelTagType(selectedLog.level)">
              {{ selectedLog.level.toUpperCase() }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="服务">{{ selectedLog.service }}</el-descriptions-item>
          <el-descriptions-item label="IP地址">{{ selectedLog.ip }}</el-descriptions-item>
          <el-descriptions-item label="用户ID">{{ selectedLog.userId || '-' }}</el-descriptions-item>
          <el-descriptions-item label="请求ID">{{ selectedLog.requestId || '-' }}</el-descriptions-item>
        </el-descriptions>

        <h4 style="margin-top: 20px;">消息内容</h4>
        <div class="message-content">
          {{ selectedLog.message }}
        </div>

        <h4 v-if="selectedLog.details" style="margin-top: 20px;">详细信息</h4>
        <div v-if="selectedLog.details" class="details-content">
          <pre>{{ JSON.stringify(selectedLog.details, null, 2) }}</pre>
        </div>

        <h4 v-if="selectedLog.stackTrace" style="margin-top: 20px;">堆栈跟踪</h4>
        <div v-if="selectedLog.stackTrace" class="stack-trace">
          <pre>{{ selectedLog.stackTrace }}</pre>
        </div>
      </div>
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
        <el-button type="primary" @click="copyLogDetail">复制详情</el-button>
      </template>
    </el-dialog>

    <!-- 日志分析图表 -->
    <el-row :gutter="20" class="analysis-row">
      <el-col :span="12">
        <el-card class="analysis-card">
          <template #header>
            <span>日志级别分布</span>
          </template>
          <div class="chart-container" ref="levelChartRef"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="analysis-card">
          <template #header>
            <span>24小时日志趋势</span>
          </template>
          <div class="chart-container" ref="trendChartRef"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Document, CircleClose, Warning, Clock, Refresh, Download, Setting,
  Search, Filter
} from '@element-plus/icons-vue'

// 响应式数据
const loading = ref(false)
const autoRefresh = ref(false)
const viewMode = ref('table')
const showAdvancedFilter = ref(false)
const detailDialogVisible = ref(false)
const selectedLog = ref(null)

// 日志统计
const logStats = reactive({
  total: 125847,
  errors: 342,
  warnings: 1205,
  todayCount: 8934
})

// 筛选条件
const filters = reactive({
  service: '',
  level: '',
  dateRange: [],
  keyword: ''
})

const advancedFilters = reactive({
  ip: '',
  userId: '',
  path: '',
  statusCode: ''
})

// 分页
const pagination = reactive({
  currentPage: 1,
  pageSize: 50,
  total: 125847
})

// 服务列表
const serviceList = [
  { label: '北冥智学服务器', value: 'main-server' },
  { label: '管理员认证服务', value: 'admin-auth' },
  { label: 'AI代理服务', value: 'ai-proxy' },
  { label: '语音识别服务', value: 'stt-service' },
  { label: '语音合成服务', value: 'tts-service' },
  { label: '数据库服务', value: 'database' },
  { label: 'Redis缓存', value: 'redis' }
]

// 模拟日志数据
const logList = ref([
  {
    id: 1,
    timestamp: '2024-01-15 14:30:15.123',
    level: 'info',
    service: 'main-server',
    message: '用户登录成功',
    ip: '192.168.1.100',
    userId: 'user123',
    requestId: 'req-abc123',
    details: { action: 'login', result: 'success' }
  },
  {
    id: 2,
    timestamp: '2024-01-15 14:30:16.456',
    level: 'warn',
    service: 'ai-proxy',
    message: 'API调用超时，正在重试',
    ip: '192.168.1.101',
    userId: 'user456',
    requestId: 'req-def456',
    details: { timeout: 5000, retryCount: 1 }
  },
  {
    id: 3,
    timestamp: '2024-01-15 14:30:17.789',
    level: 'error',
    service: 'database',
    message: '数据库连接失败',
    ip: '192.168.1.102',
    userId: null,
    requestId: 'req-ghi789',
    details: { error: 'Connection timeout' },
    stackTrace: 'Error: Connection timeout\n    at Database.connect()\n    at ...'
  }
])

// 计算属性
const getLevelTagType = (level: string) => {
  const types = {
    error: 'danger',
    warn: 'warning',
    info: 'primary',
    debug: 'info'
  }
  return types[level] || 'info'
}

const getRowClassName = ({ row }: { row: any }) => {
  return `log-row-${row.level}`
}

// 方法
const formatTime = (timestamp: string) => {
  return timestamp
}

const truncateMessage = (message: string, length = 100) => {
  return message.length > length ? message.substring(0, length) + '...' : message
}

const searchLogs = () => {
  loading.value = true
  // 模拟搜索
  setTimeout(() => {
    loading.value = false
    ElMessage.success('搜索完成')
  }, 1000)
}

const resetFilters = () => {
  Object.assign(filters, {
    service: '',
    level: '',
    dateRange: [],
    keyword: ''
  })
  Object.assign(advancedFilters, {
    ip: '',
    userId: '',
    path: '',
    statusCode: ''
  })
  searchLogs()
}

const toggleAdvancedFilter = () => {
  showAdvancedFilter.value = !showAdvancedFilter.value
}

const refreshLogs = () => {
  loading.value = true
  setTimeout(() => {
    loading.value = false
    ElMessage.success('日志刷新成功')
  }, 800)
}

const exportLogs = () => {
  ElMessage.success('日志导出成功')
}

const showSettings = () => {
  ElMessage.info('日志设置功能开发中')
}

const viewLogDetail = (log: any) => {
  selectedLog.value = log
  detailDialogVisible.value = true
}

const copyLog = (log: any) => {
  const logText = `${log.timestamp} [${log.level.toUpperCase()}] [${log.service}] ${log.message}`
  navigator.clipboard.writeText(logText)
  ElMessage.success('日志已复制到剪贴板')
}

const copyLogDetail = () => {
  if (selectedLog.value) {
    const details = JSON.stringify(selectedLog.value, null, 2)
    navigator.clipboard.writeText(details)
    ElMessage.success('日志详情已复制到剪贴板')
  }
}

const copyAllLogs = () => {
  const allLogs = logList.value.map(log => 
    `${log.timestamp} [${log.level.toUpperCase()}] [${log.service}] ${log.message}`
  ).join('\n')
  navigator.clipboard.writeText(allLogs)
  ElMessage.success('所有日志已复制到剪贴板')
}

const clearLogDisplay = () => {
  ElMessageBox.confirm('确定要清空当前显示的日志吗？', '清空日志', {
    type: 'warning'
  }).then(() => {
    logList.value = []
    ElMessage.success('日志显示已清空')
  })
}

const handleSizeChange = (size: number) => {
  pagination.pageSize = size
  searchLogs()
}

const handleCurrentChange = (page: number) => {
  pagination.currentPage = page
  searchLogs()
}

// 自动刷新
let refreshTimer: NodeJS.Timeout | null = null

const toggleAutoRefresh = (enabled: boolean) => {
  if (enabled) {
    startAutoRefresh()
  } else {
    stopAutoRefresh()
  }
}

const startAutoRefresh = () => {
  refreshTimer = setInterval(() => {
    refreshLogs()
  }, 10000) // 10秒刷新一次
}

const stopAutoRefresh = () => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
    refreshTimer = null
  }
}

// 图表初始化
const initCharts = () => {
  // 这里可以集成ECharts或其他图表库
  console.log('初始化日志分析图表')
}

// 生命周期
onMounted(() => {
  searchLogs()
  initCharts()
})

onUnmounted(() => {
  stopAutoRefresh()
})
</script>

<style scoped>
.log-management {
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

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  font-size: 32px;
}

.stat-icon.total {
  color: #409EFF;
}

.stat-icon.error {
  color: #F56C6C;
}

.stat-icon.warning {
  color: #E6A23C;
}

.stat-icon.today {
  color: #67C23A;
}

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 24px;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #7f8c8d;
}

.filter-card,
.advanced-filter,
.logs-card {
  margin-bottom: 20px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.logs-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.timestamp {
  font-family: 'Courier New', monospace;
  font-size: 12px;
}

.log-message {
  word-break: break-all;
}

/* 表格行颜色 */
:deep(.log-row-error) {
  background-color: #fef0f0;
}

:deep(.log-row-warn) {
  background-color: #fdf6ec;
}

:deep(.log-row-info) {
  background-color: #f0f9ff;
}

:deep(.log-row-debug) {
  background-color: #f8f9fa;
}

/* 原始日志样式 */
.raw-logs {
  font-family: 'Courier New', monospace;
}

.log-controls {
  margin-bottom: 10px;
  padding: 10px;
  background: #f8f9fa;
  border-radius: 4px;
}

.raw-log-content {
  height: 500px;
  padding: 15px;
  background: #1e1e1e;
  color: #fff;
  font-size: 12px;
  overflow-y: auto;
  border-radius: 4px;
}

.raw-log-line {
  margin-bottom: 5px;
  padding: 2px 0;
}

.raw-log-line.level-error {
  color: #ff6b6b;
}

.raw-log-line.level-warn {
  color: #ffa726;
}

.raw-log-line.level-info {
  color: #42a5f5;
}

.raw-log-line.level-debug {
  color: #bdbdbd;
}

.log-time {
  color: #7f8c8d;
  margin-right: 10px;
}

.log-level {
  font-weight: 600;
  margin-right: 10px;
  min-width: 60px;
  display: inline-block;
}

.log-service {
  color: #67C23A;
  margin-right: 10px;
  min-width: 100px;
  display: inline-block;
}

.log-msg {
  flex: 1;
}

.log-details {
  color: #95a5a6;
  margin-left: 10px;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

/* 日志详情样式 */
.log-detail h4 {
  margin: 20px 0 10px 0;
  color: #2c3e50;
}

.message-content {
  padding: 10px;
  background: #f8f9fa;
  border-radius: 4px;
  word-break: break-all;
}

.details-content,
.stack-trace {
  padding: 10px;
  background: #1e1e1e;
  color: #fff;
  border-radius: 4px;
  font-family: 'Courier New', monospace;
  font-size: 12px;
  overflow-x: auto;
}

/* 分析图表 */
.analysis-row {
  margin-bottom: 20px;
}

.analysis-card {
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

/* 响应式设计 */
@media (max-width: 768px) {
  .log-management {
    padding: 12px;
  }
  
  .header-content {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }
  
  .stats-row .el-col {
    margin-bottom: 12px;
  }
  
  .raw-log-content {
    height: 300px;
  }
}
</style>