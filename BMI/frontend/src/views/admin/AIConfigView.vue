<template>
  <div class="ai-config">
    <!-- 页面头部 -->
    <AdminPageHeader
      title="AI配置管理"
      description="管理AI模型、API密钥和智能服务配置"
    >
      <template #actions>
        <el-button @click="testAllProviders" :loading="testing">
          <el-icon><Connection /></el-icon>
          测试所有连接
        </el-button>
        <el-button type="primary" @click="saveConfigs" :loading="saving">
          <el-icon><Check /></el-icon>
          保存配置
        </el-button>
      </template>
    </AdminPageHeader>

    <!-- AI提供商配置 -->
    <el-card class="config-card">
      <template #header>
        <div class="card-header">
          <h3>
            <el-icon><Lightning /></el-icon>
            AI服务提供商配置
          </h3>
          <el-tag type="info">当前默认: {{ defaultProvider }}</el-tag>
        </div>
      </template>

      <div class="providers-grid">
        <div 
          v-for="(provider, key) in providers" 
          :key="key"
          class="provider-card"
          :class="{ 
            active: provider.enabled,
            'is-default': key === defaultProvider 
          }"
        >
          <div class="provider-header">
            <div class="provider-info">
              <el-avatar :src="provider.avatar" :size="40">
                {{ provider.name.charAt(0) }}
              </el-avatar>
              <div class="provider-details">
                <h4>{{ provider.name }}</h4>
                <p>{{ provider.description }}</p>
              </div>
            </div>
            
            <div class="provider-actions">
              <el-switch 
                v-model="provider.enabled"
                @change="onProviderToggle(key, provider.enabled)"
              />
              <el-button 
                v-if="provider.enabled && key !== defaultProvider"
                type="primary" 
                text 
                @click="setDefaultProvider(key)"
              >
                设为默认
              </el-button>
              <el-tag v-if="key === defaultProvider" type="success" size="small">
                默认
              </el-tag>
            </div>
          </div>

          <div v-if="provider.enabled" class="provider-config">
            <el-form :model="provider" label-width="100px" size="small">
              <el-form-item label="API密钥">
                <el-input 
                  v-model="provider.apiKey" 
                  type="password"
                  show-password
                  :placeholder="`输入${provider.name}的API密钥`"
                />
              </el-form-item>

              <el-form-item label="模型名称">
                <el-select v-model="provider.model" placeholder="选择模型">
                  <el-option 
                    v-for="model in provider.models" 
                    :key="model"
                    :label="model" 
                    :value="model"
                  />
                </el-select>
              </el-form-item>

              <el-form-item v-if="provider.baseUrl" label="API地址">
                <el-input v-model="provider.baseUrl" />
              </el-form-item>

              <el-form-item label="温度">
                <el-slider 
                  v-model="provider.temperature" 
                  :min="0" 
                  :max="2" 
                  :step="0.1"
                  show-input
                  :input-size="'small'"
                />
              </el-form-item>

              <el-form-item label="最大Token">
                <el-input-number 
                  v-model="provider.maxTokens" 
                  :min="100" 
                  :max="32000"
                  :step="100"
                />
              </el-form-item>
            </el-form>

            <!-- 连接测试 -->
            <div class="provider-test">
              <el-button 
                @click="testProvider(key)" 
                :loading="provider.testing"
                size="small"
              >
                <el-icon><Connection /></el-icon>
                测试连接
              </el-button>
              
              <div v-if="provider.lastTest" class="test-result">
                <el-tag 
                  :type="provider.lastTest.success ? 'success' : 'danger'" 
                  size="small"
                >
                  {{ provider.lastTest.success ? '连接正常' : '连接失败' }}
                </el-tag>
                <span class="test-time">
                  {{ formatTime(provider.lastTest.timestamp) }}
                </span>
                <p v-if="!provider.lastTest.success" class="error-msg">
                  {{ provider.lastTest.error }}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </el-card>

    <!-- AI服务配置 -->
    <el-card class="config-card">
      <template #header>
        <h3>
          <el-icon><Setting /></el-icon>
          AI服务全局配置
        </h3>
      </template>

      <div class="global-config">
        <el-row :gutter="24">
          <el-col :span="12">
            <el-form :model="globalConfig" label-width="120px">
              <el-form-item label="代理服务地址">
                <el-input v-model="globalConfig.proxyUrl" />
              </el-form-item>

              <el-form-item label="启用代理">
                <el-switch v-model="globalConfig.useProxy" />
              </el-form-item>

              <el-form-item label="请求超时(s)">
                <el-input-number 
                  v-model="globalConfig.timeout" 
                  :min="5" 
                  :max="120"
                />
              </el-form-item>

              <el-form-item label="重试次数">
                <el-input-number 
                  v-model="globalConfig.retryCount" 
                  :min="0" 
                  :max="5"
                />
              </el-form-item>

              <el-form-item label="启用自动切换">
                <el-switch v-model="globalConfig.autoFallback" />
                <el-text size="small" type="info">
                  当主提供商失败时自动切换到备用提供商
                </el-text>
              </el-form-item>
            </el-form>
          </el-col>
          
          <el-col :span="12">
            <el-form :model="globalConfig" label-width="120px">
              <el-form-item label="启用缓存">
                <el-switch v-model="globalConfig.enableCache" />
              </el-form-item>

              <el-form-item label="缓存过期(min)">
                <el-input-number 
                  v-model="globalConfig.cacheExpiry" 
                  :min="1" 
                  :max="1440"
                  :disabled="!globalConfig.enableCache"
                />
              </el-form-item>

              <el-form-item label="启用监控">
                <el-switch v-model="globalConfig.enableMonitoring" />
              </el-form-item>

              <el-form-item label="日志级别">
                <el-select v-model="globalConfig.logLevel">
                  <el-option label="调试" value="debug" />
                  <el-option label="信息" value="info" />
                  <el-option label="警告" value="warn" />
                  <el-option label="错误" value="error" />
                </el-select>
              </el-form-item>

              <el-form-item label="启用限流">
                <el-switch v-model="globalConfig.enableRateLimit" />
              </el-form-item>

              <el-form-item label="限流次数(/min)">
                <el-input-number 
                  v-model="globalConfig.rateLimit" 
                  :min="10" 
                  :max="1000"
                  :disabled="!globalConfig.enableRateLimit"
                />
              </el-form-item>
            </el-form>
          </el-col>
        </el-row>
      </div>
    </el-card>

    <!-- 使用统计 -->
    <el-card class="config-card">
      <template #header>
        <div class="card-header">
          <h3>
            <el-icon><DataBoard /></el-icon>
            使用统计
          </h3>
          <el-button @click="refreshStats" size="small">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </template>

      <div class="usage-stats">
        <el-row :gutter="20">
          <el-col :span="6" v-for="stat in usageStats" :key="stat.provider">
            <el-statistic 
              :title="stat.provider"
              :value="stat.requests"
              suffix="次调用"
            >
              <template #prefix>
                <el-icon style="vertical-align: -0.125em">
                  <Lightning />
                </el-icon>
              </template>
            </el-statistic>
            <div class="stat-details">
              <el-text size="small">成功率: {{ stat.successRate }}%</el-text>
              <el-text size="small">平均延迟: {{ stat.avgLatency }}ms</el-text>
            </div>
          </el-col>
        </el-row>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Lightning, Setting, Connection, Check, DataBoard, Refresh
} from '@element-plus/icons-vue'
import AdminPageHeader from '@/components/admin/AdminPageHeader.vue'

// 响应式数据
const testing = ref(false)
const saving = ref(false)
const defaultProvider = ref('qianwen')

// AI提供商配置
const providers = reactive({
  qianwen: {
    name: '阿里通义千问',
    description: '阿里云大语言模型服务',
    enabled: true,
    apiKey: 'sk-f10b8c11c8dc4b57a1942285944608ee',
    baseUrl: 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation',
    models: ['qwen-turbo', 'qwen-plus', 'qwen-max'],
    model: 'qwen-turbo',
    temperature: 0.7,
    maxTokens: 2048,
    testing: false,
    lastTest: null,
    avatar: ''
  },
  deepseek: {
    name: 'DeepSeek',
    description: 'DeepSeek AI语言模型',
    enabled: true,
    apiKey: 'sk-db384454793f4282be3ebd0201f89a30',
    baseUrl: 'https://api.deepseek.com/v1/chat/completions',
    models: ['deepseek-chat', 'deepseek-coder'],
    model: 'deepseek-chat',
    temperature: 0.7,
    maxTokens: 2048,
    testing: false,
    lastTest: null,
    avatar: ''
  },
  openai: {
    name: 'OpenAI GPT',
    description: 'OpenAI GPT系列模型',
    enabled: false,
    apiKey: '',
    baseUrl: 'https://api.openai.com/v1/chat/completions',
    models: ['gpt-4', 'gpt-4-turbo', 'gpt-3.5-turbo'],
    model: 'gpt-4',
    temperature: 0.7,
    maxTokens: 2048,
    testing: false,
    lastTest: null,
    avatar: ''
  },
  claude: {
    name: 'Anthropic Claude',
    description: 'Anthropic Claude AI助手',
    enabled: false,
    apiKey: '',
    baseUrl: 'https://api.anthropic.com/v1/messages',
    models: ['claude-3-opus', 'claude-3-sonnet', 'claude-3-haiku'],
    model: 'claude-3-sonnet',
    temperature: 0.7,
    maxTokens: 2048,
    testing: false,
    lastTest: null,
    avatar: ''
  }
})

// 全局配置
const globalConfig = reactive({
  proxyUrl: 'http://localhost:8002',
  useProxy: true,
  timeout: 30,
  retryCount: 3,
  autoFallback: true,
  enableCache: true,
  cacheExpiry: 60,
  enableMonitoring: true,
  logLevel: 'info',
  enableRateLimit: true,
  rateLimit: 100
})

// 使用统计
const usageStats = ref([
  {
    provider: '通义千问',
    requests: 1248,
    successRate: 98.5,
    avgLatency: 1200
  },
  {
    provider: 'DeepSeek',
    requests: 856,
    successRate: 97.2,
    avgLatency: 980
  },
  {
    provider: 'OpenAI',
    requests: 0,
    successRate: 0,
    avgLatency: 0
  },
  {
    provider: 'Claude',
    requests: 0,
    successRate: 0,
    avgLatency: 0
  }
])

// 提供商开关切换
const onProviderToggle = (key: string, enabled: boolean) => {
  if (!enabled && key === defaultProvider.value) {
    // 如果关闭默认提供商，需要切换到其他启用的提供商
    const enabledProviders = Object.keys(providers).filter(k => 
      k !== key && providers[k as keyof typeof providers].enabled
    )
    
    if (enabledProviders.length > 0) {
      defaultProvider.value = enabledProviders[0]
      ElMessage.info(`已自动切换默认提供商为: ${providers[defaultProvider.value as keyof typeof providers].name}`)
    } else {
      ElMessage.warning('至少需要启用一个AI提供商')
      providers[key as keyof typeof providers].enabled = true
      return
    }
  }
}

// 设置默认提供商
const setDefaultProvider = (key: string) => {
  defaultProvider.value = key
  ElMessage.success(`已设置${providers[key as keyof typeof providers].name}为默认提供商`)
}

// 测试单个提供商
const testProvider = async (key: string) => {
  const provider = providers[key as keyof typeof providers]
  provider.testing = true
  
  try {
    // 模拟API测试
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    // 模拟测试结果
    const success = Math.random() > 0.2 // 80%成功率
    
    provider.lastTest = {
      success,
      timestamp: Date.now(),
      error: success ? null : '连接超时或API密钥无效'
    }
    
    ElMessage[success ? 'success' : 'error'](
      `${provider.name} ${success ? '连接成功' : '连接失败'}`
    )
  } catch (error) {
    provider.lastTest = {
      success: false,
      timestamp: Date.now(),
      error: '网络错误'
    }
    ElMessage.error(`${provider.name} 连接失败`)
  } finally {
    provider.testing = false
  }
}

// 测试所有提供商
const testAllProviders = async () => {
  testing.value = true
  
  const enabledProviders = Object.keys(providers).filter(
    key => providers[key as keyof typeof providers].enabled
  )
  
  try {
    await Promise.all(
      enabledProviders.map(key => testProvider(key))
    )
    ElMessage.success('所有提供商测试完成')
  } finally {
    testing.value = false
  }
}

// 保存配置
const saveConfigs = async () => {
  saving.value = true
  
  try {
    // TODO: 调用后端API保存配置
    await new Promise(resolve => setTimeout(resolve, 1500))
    
    ElMessage.success('AI配置已保存')
  } catch (error) {
    ElMessage.error('保存配置失败')
  } finally {
    saving.value = false
  }
}

// 刷新统计
const refreshStats = async () => {
  try {
    // TODO: 从后端获取最新统计数据
    await new Promise(resolve => setTimeout(resolve, 1000))
    ElMessage.success('统计数据已刷新')
  } catch (error) {
    ElMessage.error('刷新统计失败')
  }
}

// 格式化时间
const formatTime = (timestamp: number) => {
  return new Date(timestamp).toLocaleString()
}

// 页面挂载
onMounted(() => {
  // 初始化配置
})
</script>

<style scoped>
.ai-config {
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}

.page-header {
  margin-bottom: 24px;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.header-content h1 {
  margin: 0 0 8px 0;
  color: #2c3e50;
  font-size: 24px;
  font-weight: 600;
}

.header-content p {
  margin: 0;
  color: #7f8c8d;
  font-size: 14px;
}

.header-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.config-card {
  margin-bottom: 24px;
  border: none;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  margin: 0;
  color: #2c3e50;
  display: flex;
  align-items: center;
  gap: 8px;
}

.providers-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 20px;
}

.provider-card {
  border: 2px solid #e8ecf0;
  border-radius: 12px;
  padding: 20px;
  transition: all 0.3s ease;
}

.provider-card.active {
  border-color: #409EFF;
  background: #f0f7ff;
}

.provider-card.is-default {
  border-color: #67C23A;
  background: #f0f9ff;
}

.provider-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.provider-info {
  display: flex;
  gap: 12px;
  flex: 1;
}

.provider-details h4 {
  margin: 0 0 4px 0;
  color: #2c3e50;
  font-size: 16px;
  font-weight: 600;
}

.provider-details p {
  margin: 0;
  color: #7f8c8d;
  font-size: 13px;
}

.provider-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.provider-config {
  border-top: 1px solid #e8ecf0;
  padding-top: 16px;
}

.provider-test {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #e8ecf0;
}

.test-result {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
}

.test-time {
  font-size: 12px;
  color: #7f8c8d;
}

.error-msg {
  color: #F56C6C;
  font-size: 12px;
  margin: 4px 0 0 0;
}

.global-config {
  padding: 0 16px;
}

.usage-stats {
  padding: 0 16px;
}

.stat-details {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-top: 8px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .ai-config {
    padding: 12px;
  }
  
  .providers-grid {
    grid-template-columns: 1fr;
  }
  
  .provider-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .provider-actions {
    align-self: stretch;
    justify-content: space-between;
  }
  
  .global-config .el-row {
    flex-direction: column;
  }
}
</style>