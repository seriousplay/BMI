<template>
  <div class="security-management">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h1>安全管理中心</h1>
          <p>系统安全策略配置和威胁监控</p>
        </div>
        <div class="header-right">
          <el-button type="primary" icon="Lock" @click="runSecurityScan">
            安全扫描
          </el-button>
          <el-button icon="Refresh" @click="refreshSecurityData">
            刷新数据
          </el-button>
          <el-button icon="Setting" @click="showSecuritySettings">
            安全设置
          </el-button>
        </div>
      </div>
    </div>

    <!-- 安全概览 -->
    <el-row :gutter="20" class="security-overview">
      <el-col :span="6">
        <el-card class="overview-card">
          <div class="overview-item">
            <el-icon class="overview-icon high" :class="{ danger: securityLevel === 'high' }">
              <Warning />
            </el-icon>
            <div class="overview-info">
              <div class="overview-value">{{ securityLevel === 'high' ? '高危' : securityLevel === 'medium' ? '中危' : '安全' }}</div>
              <div class="overview-label">安全等级</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="overview-card">
          <div class="overview-item">
            <el-icon class="overview-icon attacks"><Lock /></el-icon>
            <div class="overview-info">
              <div class="overview-value">{{ securityStats.attacksBlocked }}</div>
              <div class="overview-label">今日拦截攻击</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="overview-card">
          <div class="overview-item">
            <el-icon class="overview-icon vulnerabilities"><CircleClose /></el-icon>
            <div class="overview-info">
              <div class="overview-value">{{ securityStats.vulnerabilities }}</div>
              <div class="overview-label">安全漏洞</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="overview-card">
          <div class="overview-item">
            <el-icon class="overview-icon scan"><Search /></el-icon>
            <div class="overview-info">
              <div class="overview-value">{{ securityStats.lastScanTime }}</div>
              <div class="overview-label">最后扫描</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 安全策略配置 -->
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card class="policy-card">
          <template #header>
            <div class="card-header">
              <span>访问控制策略</span>
              <el-button type="primary" text @click="editAccessPolicy">编辑</el-button>
            </div>
          </template>
          
          <div class="policy-section">
            <h4>登录安全</h4>
            <div class="policy-item">
              <div class="policy-info">
                <span class="policy-name">密码复杂度要求</span>
                <span class="policy-desc">最少8位，包含大小写字母和数字</span>
              </div>
              <el-switch v-model="accessPolicy.passwordComplexity" />
            </div>
            <div class="policy-item">
              <div class="policy-info">
                <span class="policy-name">双因子认证</span>
                <span class="policy-desc">要求验证码或硬件令牌</span>
              </div>
              <el-switch v-model="accessPolicy.twoFactorAuth" />
            </div>
            <div class="policy-item">
              <div class="policy-info">
                <span class="policy-name">登录失败锁定</span>
                <span class="policy-desc">5次失败后锁定账户15分钟</span>
              </div>
              <el-switch v-model="accessPolicy.loginLockout" />
            </div>
          </div>

          <div class="policy-section">
            <h4>会话管理</h4>
            <div class="policy-item">
              <div class="policy-info">
                <span class="policy-name">会话超时</span>
                <span class="policy-desc">无操作30分钟后自动登出</span>
              </div>
              <el-input-number 
                v-model="accessPolicy.sessionTimeout" 
                :min="5" 
                :max="480" 
                :step="5" 
                size="small"
                style="width: 120px;"
              />
              <span style="margin-left: 8px;">分钟</span>
            </div>
            <div class="policy-item">
              <div class="policy-info">
                <span class="policy-name">单点登录</span>
                <span class="policy-desc">一个账户只能在一处登录</span>
              </div>
              <el-switch v-model="accessPolicy.singleSignOn" />
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card class="policy-card">
          <template #header>
            <div class="card-header">
              <span>网络安全策略</span>
              <el-button type="primary" text @click="editNetworkPolicy">编辑</el-button>
            </div>
          </template>

          <div class="policy-section">
            <h4>防火墙设置</h4>
            <div class="policy-item">
              <div class="policy-info">
                <span class="policy-name">启用防火墙</span>
                <span class="policy-desc">阻止未授权的网络访问</span>
              </div>
              <el-switch v-model="networkPolicy.firewall" />
            </div>
            <div class="policy-item">
              <div class="policy-info">
                <span class="policy-name">DDoS保护</span>
                <span class="policy-desc">检测和阻止分布式拒绝服务攻击</span>
              </div>
              <el-switch v-model="networkPolicy.ddosProtection" />
            </div>
            <div class="policy-item">
              <div class="policy-info">
                <span class="policy-name">IP白名单</span>
                <span class="policy-desc">只允许指定IP地址访问</span>
              </div>
              <el-switch v-model="networkPolicy.ipWhitelist" />
            </div>
          </div>

          <div class="policy-section">
            <h4>API安全</h4>
            <div class="policy-item">
              <div class="policy-info">
                <span class="policy-name">API限流</span>
                <span class="policy-desc">每分钟最大请求数限制</span>
              </div>
              <el-input-number 
                v-model="networkPolicy.rateLimit" 
                :min="10" 
                :max="10000" 
                :step="10" 
                size="small"
                style="width: 120px;"
              />
              <span style="margin-left: 8px;">次/分钟</span>
            </div>
            <div class="policy-item">
              <div class="policy-info">
                <span class="policy-name">CORS配置</span>
                <span class="policy-desc">跨域资源共享安全策略</span>
              </div>
              <el-switch v-model="networkPolicy.corsEnabled" />
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 威胁监控 -->
    <el-card class="threat-monitoring" style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>威胁监控</span>
          <div class="header-actions">
            <el-radio-group v-model="monitoringView" size="small">
              <el-radio-button label="realtime">实时监控</el-radio-button>
              <el-radio-button label="threats">威胁事件</el-radio-button>
              <el-radio-button label="blocked">拦截记录</el-radio-button>
            </el-radio-group>
          </div>
        </div>
      </template>

      <!-- 实时监控 -->
      <div v-if="monitoringView === 'realtime'" class="realtime-monitoring">
        <el-row :gutter="20">
          <el-col :span="8">
            <div class="monitor-metric">
              <h4>实时连接数</h4>
              <div class="metric-value">{{ realtimeStats.connections }}</div>
              <div class="metric-chart" ref="connectionsChartRef"></div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="monitor-metric">
              <h4>CPU使用率</h4>
              <div class="metric-value">{{ realtimeStats.cpuUsage }}%</div>
              <div class="metric-chart" ref="cpuChartRef"></div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="monitor-metric">
              <h4>内存使用率</h4>
              <div class="metric-value">{{ realtimeStats.memoryUsage }}%</div>
              <div class="metric-chart" ref="memoryChartRef"></div>
            </div>
          </el-col>
        </el-row>
      </div>

      <!-- 威胁事件 -->
      <div v-else-if="monitoringView === 'threats'" class="threat-events">
        <el-table :data="threatEvents" v-loading="loading">
          <el-table-column prop="timestamp" label="时间" width="180" />
          <el-table-column prop="type" label="威胁类型" width="120">
            <template #default="scope">
              <el-tag :type="getThreatTagType(scope.row.severity)">
                {{ scope.row.type }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="source" label="来源IP" width="150" />
          <el-table-column prop="target" label="目标" width="200" />
          <el-table-column prop="description" label="描述" min-width="300" />
          <el-table-column prop="severity" label="严重性" width="100">
            <template #default="scope">
              <el-tag :type="getSeverityTagType(scope.row.severity)">
                {{ scope.row.severity }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100">
            <template #default="scope">
              <el-tag :type="getStatusTagType(scope.row.status)">
                {{ scope.row.status }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="150">
            <template #default="scope">
              <el-button type="primary" text size="small" @click="handleThreat(scope.row)">
                处理
              </el-button>
              <el-button type="danger" text size="small" @click="blockSource(scope.row.source)">
                封禁
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 拦截记录 -->
      <div v-else class="blocked-records">
        <el-table :data="blockedRecords" v-loading="loading">
          <el-table-column prop="timestamp" label="时间" width="180" />
          <el-table-column prop="ip" label="IP地址" width="150" />
          <el-table-column prop="country" label="地区" width="100" />
          <el-table-column prop="reason" label="拦截原因" min-width="200" />
          <el-table-column prop="attempts" label="尝试次数" width="100" />
          <el-table-column prop="duration" label="封禁时长" width="120" />
          <el-table-column label="操作" width="120">
            <template #default="scope">
              <el-button type="warning" text size="small" @click="unblockIP(scope.row.ip)">
                解封
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>

    <!-- 安全日志 -->
    <el-card class="security-logs" style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>安全审计日志</span>
          <el-button type="primary" text @click="exportLogs">导出日志</el-button>
        </div>
      </template>

      <div class="log-filters" style="margin-bottom: 15px;">
        <el-row :gutter="15">
          <el-col :span="6">
            <el-select v-model="logFilters.level" placeholder="日志级别" size="small">
              <el-option label="全部" value="" />
              <el-option label="严重" value="critical" />
              <el-option label="警告" value="warning" />
              <el-option label="信息" value="info" />
            </el-select>
          </el-col>
          <el-col :span="8">
            <el-date-picker
              v-model="logFilters.dateRange"
              type="daterange"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              size="small"
            />
          </el-col>
          <el-col :span="6">
            <el-input 
              v-model="logFilters.keyword" 
              placeholder="搜索关键词" 
              size="small" 
              prefix-icon="Search"
            />
          </el-col>
          <el-col :span="4">
            <el-button type="primary" size="small" @click="searchLogs">搜索</el-button>
          </el-col>
        </el-row>
      </div>

      <div class="security-log-content">
        <div 
          v-for="(log, index) in securityLogs" 
          :key="index" 
          :class="['log-entry', `level-${log.level}`]"
        >
          <div class="log-header">
            <span class="log-time">{{ log.timestamp }}</span>
            <el-tag :type="getLogLevelType(log.level)" size="small">{{ log.level.toUpperCase() }}</el-tag>
            <span class="log-source">{{ log.source }}</span>
          </div>
          <div class="log-message">{{ log.message }}</div>
          <div v-if="log.details" class="log-details">
            <pre>{{ JSON.stringify(log.details, null, 2) }}</pre>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Warning, Lock, CircleClose, Search, Refresh, Setting
} from '@element-plus/icons-vue'

// 响应式数据
const loading = ref(false)
const securityLevel = ref('low') // low, medium, high
const monitoringView = ref('realtime')

// 安全统计数据
const securityStats = reactive({
  attacksBlocked: 127,
  vulnerabilities: 3,
  lastScanTime: '2小时前'
})

// 实时监控数据
const realtimeStats = reactive({
  connections: 245,
  cpuUsage: 67,
  memoryUsage: 84
})

// 访问控制策略
const accessPolicy = reactive({
  passwordComplexity: true,
  twoFactorAuth: false,
  loginLockout: true,
  sessionTimeout: 30,
  singleSignOn: false
})

// 网络安全策略
const networkPolicy = reactive({
  firewall: true,
  ddosProtection: true,
  ipWhitelist: false,
  rateLimit: 1000,
  corsEnabled: true
})

// 威胁事件数据
const threatEvents = ref([
  {
    id: 1,
    timestamp: '2024-01-15 14:30:15',
    type: 'SQL注入',
    source: '192.168.1.100',
    target: '/api/users',
    description: '检测到SQL注入攻击尝试',
    severity: 'high',
    status: 'blocked'
  },
  {
    id: 2,
    timestamp: '2024-01-15 14:25:32',
    type: 'XSS攻击',
    source: '10.0.0.55',
    target: '/api/search',
    description: '跨站脚本攻击尝试',
    severity: 'medium',
    status: 'blocked'
  },
  {
    id: 3,
    timestamp: '2024-01-15 14:20:18',
    type: '暴力破解',
    source: '203.0.113.45',
    target: '/auth/login',
    description: '密码暴力破解攻击',
    severity: 'high',
    status: 'investigating'
  }
])

// 拦截记录数据
const blockedRecords = ref([
  {
    id: 1,
    timestamp: '2024-01-15 14:30:15',
    ip: '192.168.1.100',
    country: '中国',
    reason: 'SQL注入攻击',
    attempts: 15,
    duration: '24小时'
  },
  {
    id: 2,
    timestamp: '2024-01-15 14:25:32',
    ip: '203.0.113.45',
    country: '美国',
    reason: '暴力破解',
    attempts: 50,
    duration: '1小时'
  }
])

// 日志过滤器
const logFilters = reactive({
  level: '',
  dateRange: [],
  keyword: ''
})

// 安全日志数据
const securityLogs = ref([
  {
    timestamp: '2024-01-15 14:30:15',
    level: 'critical',
    source: 'WAF',
    message: '检测到SQL注入攻击，已自动拦截',
    details: {
      attackType: 'SQLi',
      payload: 'UNION SELECT * FROM users',
      sourceIP: '192.168.1.100'
    }
  },
  {
    timestamp: '2024-01-15 14:25:32',
    level: 'warning',
    source: 'AUTH',
    message: '用户连续登录失败，账户已临时锁定',
    details: {
      username: 'admin',
      failedAttempts: 5,
      lockDuration: '15 minutes'
    }
  },
  {
    timestamp: '2024-01-15 14:20:18',
    level: 'info',
    source: 'SYSTEM',
    message: '安全策略更新成功',
    details: {
      policyType: 'access_control',
      changedBy: 'admin'
    }
  }
])

// 方法
const getThreatTagType = (severity: string) => {
  const types = {
    high: 'danger',
    medium: 'warning',
    low: 'info'
  }
  return types[severity] || 'info'
}

const getSeverityTagType = (severity: string) => {
  const types = {
    high: 'danger',
    medium: 'warning',
    low: 'success'
  }
  return types[severity] || 'info'
}

const getStatusTagType = (status: string) => {
  const types = {
    blocked: 'success',
    investigating: 'warning',
    resolved: 'info'
  }
  return types[status] || 'info'
}

const getLogLevelType = (level: string) => {
  const types = {
    critical: 'danger',
    warning: 'warning',
    info: 'primary'
  }
  return types[level] || 'info'
}

const runSecurityScan = () => {
  loading.value = true
  ElMessage.info('开始安全扫描...')
  
  setTimeout(() => {
    loading.value = false
    ElMessage.success('安全扫描完成，发现3个潜在漏洞')
    securityStats.vulnerabilities = 3
    securityStats.lastScanTime = '刚刚'
  }, 3000)
}

const refreshSecurityData = () => {
  loading.value = true
  setTimeout(() => {
    loading.value = false
    ElMessage.success('安全数据已刷新')
  }, 1000)
}

const showSecuritySettings = () => {
  ElMessage.info('安全设置功能开发中')
}

const editAccessPolicy = () => {
  ElMessage.success('访问控制策略已保存')
}

const editNetworkPolicy = () => {
  ElMessage.success('网络安全策略已保存')
}

const handleThreat = (threat: any) => {
  ElMessageBox.confirm(`确定要处理威胁事件 "${threat.type}" 吗？`, '处理威胁', {
    type: 'warning'
  }).then(() => {
    threat.status = 'resolved'
    ElMessage.success('威胁事件已处理')
  })
}

const blockSource = (ip: string) => {
  ElMessageBox.confirm(`确定要封禁IP地址 ${ip} 吗？`, '封禁IP', {
    type: 'error'
  }).then(() => {
    ElMessage.success(`IP地址 ${ip} 已被封禁`)
  })
}

const unblockIP = (ip: string) => {
  ElMessageBox.confirm(`确定要解封IP地址 ${ip} 吗？`, '解封IP', {
    type: 'warning'
  }).then(() => {
    ElMessage.success(`IP地址 ${ip} 已解封`)
  })
}

const searchLogs = () => {
  loading.value = true
  setTimeout(() => {
    loading.value = false
    ElMessage.success('日志搜索完成')
  }, 800)
}

const exportLogs = () => {
  ElMessage.success('安全日志导出成功')
}

// 实时数据更新
let dataUpdateTimer: NodeJS.Timeout | null = null

const startDataUpdate = () => {
  dataUpdateTimer = setInterval(() => {
    // 模拟实时数据更新
    realtimeStats.connections = Math.floor(Math.random() * 50) + 200
    realtimeStats.cpuUsage = Math.floor(Math.random() * 30) + 50
    realtimeStats.memoryUsage = Math.floor(Math.random() * 20) + 70
    
    // 随机更新攻击数量
    if (Math.random() > 0.7) {
      securityStats.attacksBlocked++
    }
  }, 5000)
}

const stopDataUpdate = () => {
  if (dataUpdateTimer) {
    clearInterval(dataUpdateTimer)
    dataUpdateTimer = null
  }
}

// 图表初始化
const initCharts = () => {
  // 这里可以集成ECharts或其他图表库
  console.log('初始化安全监控图表')
}

// 生命周期
onMounted(() => {
  initCharts()
  startDataUpdate()
})

onUnmounted(() => {
  stopDataUpdate()
})
</script>

<style scoped>
.security-management {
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

.security-overview {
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

.overview-icon.high {
  color: #67C23A;
}

.overview-icon.high.danger {
  color: #F56C6C;
}

.overview-icon.attacks {
  color: #409EFF;
}

.overview-icon.vulnerabilities {
  color: #E6A23C;
}

.overview-icon.scan {
  color: #909399;
}

.overview-info {
  flex: 1;
}

.overview-value {
  font-size: 20px;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 5px;
}

.overview-label {
  font-size: 14px;
  color: #7f8c8d;
}

.policy-card,
.threat-monitoring,
.security-logs {
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.policy-section {
  margin-bottom: 25px;
}

.policy-section h4 {
  margin: 0 0 15px 0;
  color: #2c3e50;
  font-size: 16px;
  font-weight: 600;
  border-bottom: 1px solid #e4e7ed;
  padding-bottom: 8px;
}

.policy-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f5f7fa;
}

.policy-info {
  flex: 1;
}

.policy-name {
  display: block;
  font-weight: 500;
  color: #2c3e50;
  margin-bottom: 4px;
}

.policy-desc {
  display: block;
  font-size: 13px;
  color: #7f8c8d;
}

.realtime-monitoring {
  padding: 20px 0;
}

.monitor-metric {
  text-align: center;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e4e7ed;
}

.monitor-metric h4 {
  margin: 0 0 10px 0;
  color: #2c3e50;
  font-size: 14px;
}

.metric-value {
  font-size: 32px;
  font-weight: 600;
  color: #409EFF;
  margin-bottom: 15px;
}

.metric-chart {
  height: 80px;
  background: #ffffff;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #7f8c8d;
  font-size: 12px;
}

.log-filters {
  padding: 15px;
  background: #f8f9fa;
  border-radius: 4px;
}

.security-log-content {
  max-height: 400px;
  overflow-y: auto;
  padding: 15px;
  background: #1e1e1e;
  border-radius: 4px;
  color: #fff;
  font-family: 'Courier New', monospace;
  font-size: 13px;
}

.log-entry {
  margin-bottom: 15px;
  padding: 10px;
  border-radius: 4px;
  border-left: 4px solid #409EFF;
}

.log-entry.level-critical {
  border-left-color: #F56C6C;
  background: rgba(245, 108, 108, 0.1);
}

.log-entry.level-warning {
  border-left-color: #E6A23C;
  background: rgba(230, 162, 60, 0.1);
}

.log-entry.level-info {
  border-left-color: #409EFF;
  background: rgba(64, 158, 255, 0.1);
}

.log-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 5px;
}

.log-time {
  color: #7f8c8d;
  font-weight: 600;
}

.log-source {
  color: #67C23A;
  font-weight: 600;
}

.log-message {
  margin-bottom: 8px;
  line-height: 1.4;
}

.log-details {
  background: rgba(0, 0, 0, 0.3);
  padding: 8px;
  border-radius: 4px;
  font-size: 11px;
  overflow-x: auto;
}

.log-details pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-all;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .security-management {
    padding: 12px;
  }
  
  .header-content {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }
  
  .security-overview .el-col {
    margin-bottom: 12px;
  }
  
  .policy-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .log-header {
    flex-wrap: wrap;
  }
}
</style>