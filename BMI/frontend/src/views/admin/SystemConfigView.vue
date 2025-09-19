<template>
  <div class="system-config">
    <!-- 页面头部 -->
    <AdminPageHeader
      title="系统配置"
      description="管理系统环境变量和基础配置"
    >
      <template #actions>
        <el-button @click="refreshConfigs" :loading="loading">
          <el-icon><Refresh /></el-icon>
          刷新配置
        </el-button>
        <el-button type="primary" @click="saveAllConfigs" :loading="saving">
          <el-icon><Check /></el-icon>
          保存所有更改
        </el-button>
      </template>
    </AdminPageHeader>

    <!-- 配置分类标签页 -->
    <el-tabs v-model="activeTab" type="border-card" class="config-tabs">
      <!-- 应用配置 -->
      <el-tab-pane label="应用配置" name="app">
        <template #label>
          <span class="tab-label">
            <el-icon><Setting /></el-icon>
            应用配置
          </span>
        </template>
        
        <div class="config-section">
          <el-form :model="configs.app" label-width="140px" class="config-form">
            <el-form-item label="应用名称">
              <el-input 
                v-model="configs.app.name" 
                placeholder="北冥智学"
                @change="markChanged('app')"
              />
            </el-form-item>
            
            <el-form-item label="应用版本">
              <el-input 
                v-model="configs.app.version" 
                placeholder="1.0.0"
                @change="markChanged('app')"
              />
            </el-form-item>
            
            <el-form-item label="应用描述">
              <el-input 
                v-model="configs.app.description" 
                type="textarea"
                :rows="3"
                placeholder="AI驱动的K12个性化学习平台"
                @change="markChanged('app')"
              />
            </el-form-item>
            
            <el-form-item label="开发模式">
              <el-switch 
                v-model="configs.app.devMode"
                @change="markChanged('app')"
              />
            </el-form-item>
            
            <el-form-item label="启用模拟数据">
              <el-switch 
                v-model="configs.app.enableMock"
                @change="markChanged('app')"
              />
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

      <!-- API配置 -->
      <el-tab-pane label="API配置" name="api">
        <template #label>
          <span class="tab-label">
            <el-icon><Connection /></el-icon>
            API配置
          </span>
        </template>
        
        <div class="config-section">
          <el-form :model="configs.api" label-width="140px" class="config-form">
            <el-form-item label="基础API地址">
              <el-input 
                v-model="configs.api.baseUrl" 
                placeholder="http://localhost:8003"
                @change="markChanged('api')"
              />
            </el-form-item>
            
            <el-form-item label="请求超时(ms)">
              <el-input-number 
                v-model="configs.api.timeout" 
                :min="1000"
                :max="60000"
                :step="1000"
                @change="markChanged('api')"
              />
            </el-form-item>
            
            <el-form-item label="重试次数">
              <el-input-number 
                v-model="configs.api.retryCount" 
                :min="0"
                :max="5"
                @change="markChanged('api')"
              />
            </el-form-item>
            
            <el-form-item label="启用HTTPS">
              <el-switch 
                v-model="configs.api.enableHttps"
                @change="markChanged('api')"
              />
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

      <!-- 数据库配置 -->
      <el-tab-pane label="数据库配置" name="database">
        <template #label>
          <span class="tab-label">
            <el-icon><Coin /></el-icon>
            数据库配置
          </span>
        </template>
        
        <div class="config-section">
          <el-form :model="configs.database" label-width="140px" class="config-form">
            <el-form-item label="Supabase URL">
              <el-input 
                v-model="configs.database.supabaseUrl" 
                placeholder="https://xxx.supabase.co"
                @change="markChanged('database')"
              />
            </el-form-item>
            
            <el-form-item label="匿名密钥">
              <el-input 
                v-model="configs.database.anonKey" 
                type="password"
                show-password
                placeholder="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
                @change="markChanged('database')"
              />
            </el-form-item>
            
            <el-form-item label="连接池大小">
              <el-input-number 
                v-model="configs.database.poolSize" 
                :min="10"
                :max="200"
                @change="markChanged('database')"
              />
            </el-form-item>
            
            <el-form-item label="查询超时(s)">
              <el-input-number 
                v-model="configs.database.queryTimeout" 
                :min="5"
                :max="300"
                @change="markChanged('database')"
              />
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

      <!-- 语音服务配置 -->
      <el-tab-pane label="语音服务" name="voice">
        <template #label>
          <span class="tab-label">
            <el-icon><Microphone /></el-icon>
            语音服务
          </span>
        </template>
        
        <div class="config-section">
          <el-form :model="configs.voice" label-width="140px" class="config-form">
            <el-form-item label="STT服务地址">
              <el-input 
                v-model="configs.voice.sttUrl" 
                placeholder="http://localhost:8011"
                @change="markChanged('voice')"
              />
            </el-form-item>
            
            <el-form-item label="TTS服务地址">
              <el-input 
                v-model="configs.voice.ttsUrl" 
                placeholder="http://localhost:8012"
                @change="markChanged('voice')"
              />
            </el-form-item>
            
            <el-form-item label="启用语音功能">
              <el-switch 
                v-model="configs.voice.enabled"
                @change="markChanged('voice')"
              />
            </el-form-item>
            
            <el-form-item label="默认语言">
              <el-select 
                v-model="configs.voice.defaultLanguage" 
                placeholder="选择默认语言"
                @change="markChanged('voice')"
              >
                <el-option label="中文(简体)" value="zh-CN" />
                <el-option label="中文(繁体)" value="zh-TW" />
                <el-option label="English" value="en-US" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="默认声音">
              <el-select 
                v-model="configs.voice.defaultVoice" 
                placeholder="选择默认声音"
                @change="markChanged('voice')"
              >
                <el-option label="女声" value="female" />
                <el-option label="男声" value="male" />
                <el-option label="儿童声" value="child" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="语音速度">
              <el-slider 
                v-model="configs.voice.speed" 
                :min="0.5"
                :max="2.0"
                :step="0.1"
                show-input
                @change="markChanged('voice')"
              />
            </el-form-item>
            
            <el-form-item label="最大录音时长(s)">
              <el-input-number 
                v-model="configs.voice.maxDuration" 
                :min="10"
                :max="300"
                @change="markChanged('voice')"
              />
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

      <!-- 安全配置 -->
      <el-tab-pane label="安全配置" name="security">
        <template #label>
          <span class="tab-label">
            <el-icon><Lock /></el-icon>
            安全配置
          </span>
        </template>
        
        <div class="config-section">
          <el-form :model="configs.security" label-width="140px" class="config-form">
            <el-form-item label="JWT密钥">
              <el-input 
                v-model="configs.security.jwtSecret" 
                type="password"
                show-password
                placeholder="your-secret-key"
                @change="markChanged('security')"
              />
            </el-form-item>
            
            <el-form-item label="Token过期时间(h)">
              <el-input-number 
                v-model="configs.security.tokenExpiry" 
                :min="1"
                :max="168"
                @change="markChanged('security')"
              />
            </el-form-item>
            
            <el-form-item label="启用CORS">
              <el-switch 
                v-model="configs.security.enableCors"
                @change="markChanged('security')"
              />
            </el-form-item>
            
            <el-form-item label="允许的域名" v-if="configs.security.enableCors">
              <el-input 
                v-model="configs.security.allowedOrigins" 
                type="textarea"
                :rows="3"
                placeholder="http://localhost:5175&#10;http://localhost:5173"
                @change="markChanged('security')"
              />
            </el-form-item>
            
            <el-form-item label="启用速率限制">
              <el-switch 
                v-model="configs.security.enableRateLimit"
                @change="markChanged('security')"
              />
            </el-form-item>
            
            <el-form-item label="速率限制(请求/分钟)" v-if="configs.security.enableRateLimit">
              <el-input-number 
                v-model="configs.security.rateLimit" 
                :min="10"
                :max="1000"
                @change="markChanged('security')"
              />
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 底部操作区 -->
    <div class="footer-actions">
      <el-alert 
        v-if="hasChanges"
        type="warning" 
        :closable="false"
        show-icon
      >
        <template #title>
          有未保存的更改，请点击"保存所有更改"按钮保存配置
        </template>
      </el-alert>
      
      <div class="action-buttons">
        <el-button @click="resetAllConfigs" :disabled="!hasChanges">
          <el-icon><RefreshLeft /></el-icon>
          重置更改
        </el-button>
        
        <el-button type="success" @click="exportConfigs">
          <el-icon><Download /></el-icon>
          导出配置
        </el-button>
        
        <el-button type="warning" @click="importConfigs">
          <el-icon><Upload /></el-icon>
          导入配置
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Setting, Connection, Coin, Microphone, Lock, Refresh, Check,
  RefreshLeft, Download, Upload
} from '@element-plus/icons-vue'
import AdminPageHeader from '@/components/admin/AdminPageHeader.vue'

// 响应式数据
const activeTab = ref('app')
const loading = ref(false)
const saving = ref(false)
const changedSections = ref(new Set<string>())

// 配置数据
const configs = reactive({
  app: {
    name: '北冥智学',
    version: '1.0.0',
    description: 'AI驱动的K12个性化学习平台',
    devMode: true,
    enableMock: false
  },
  api: {
    baseUrl: 'http://localhost:8003',
    timeout: 10000,
    retryCount: 3,
    enableHttps: false
  },
  database: {
    supabaseUrl: 'https://cedbpohshlpcvkuuikwt.supabase.co',
    anonKey: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNlZGJwb2hzaGxwY3ZrdXVpa3d0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgwMjk2MDcsImV4cCI6MjA3MzYwNTYwN30.foeyZf69aTxkEkOIxRmGBTt-f53f5zfXqb0PbZ8yKZY',
    poolSize: 100,
    queryTimeout: 30
  },
  voice: {
    sttUrl: 'http://localhost:8011',
    ttsUrl: 'http://localhost:8012',
    enabled: true,
    defaultLanguage: 'zh-CN',
    defaultVoice: 'female',
    speed: 1.0,
    maxDuration: 30
  },
  security: {
    jwtSecret: 'bmi-secret-key-2024',
    tokenExpiry: 24,
    enableCors: true,
    allowedOrigins: 'http://localhost:5175\nhttp://localhost:5173\nhttp://localhost:5174',
    enableRateLimit: true,
    rateLimit: 100
  }
})

// 原始配置备份
const originalConfigs = ref(JSON.parse(JSON.stringify(configs)))

// 计算属性
const hasChanges = computed(() => changedSections.value.size > 0)

// 标记配置已更改
const markChanged = (section: string) => {
  changedSections.value.add(section)
}

// 刷新配置
const refreshConfigs = async () => {
  loading.value = true
  try {
    // TODO: 从服务器加载配置
    await new Promise(resolve => setTimeout(resolve, 1000))
    ElMessage.success('配置已刷新')
  } catch (error) {
    ElMessage.error('刷新配置失败')
  } finally {
    loading.value = false
  }
}

// 保存所有配置
const saveAllConfigs = async () => {
  saving.value = true
  try {
    // TODO: 保存配置到服务器和.env文件
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    // 清除更改标记
    changedSections.value.clear()
    originalConfigs.value = JSON.parse(JSON.stringify(configs))
    
    ElMessage.success('所有配置已保存')
  } catch (error) {
    ElMessage.error('保存配置失败')
  } finally {
    saving.value = false
  }
}

// 重置所有更改
const resetAllConfigs = async () => {
  try {
    await ElMessageBox.confirm('确定要重置所有未保存的更改吗？', '确认重置', {
      type: 'warning'
    })
    
    // 恢复原始配置
    Object.assign(configs, JSON.parse(JSON.stringify(originalConfigs.value)))
    changedSections.value.clear()
    
    ElMessage.success('已重置所有更改')
  } catch (error) {
    // 用户取消
  }
}

// 导出配置
const exportConfigs = () => {
  const configData = JSON.stringify(configs, null, 2)
  const blob = new Blob([configData], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  
  const a = document.createElement('a')
  a.href = url
  a.download = `bmi-config-${new Date().toISOString().split('T')[0]}.json`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
  
  ElMessage.success('配置已导出')
}

// 导入配置
const importConfigs = () => {
  const input = document.createElement('input')
  input.type = 'file'
  input.accept = '.json'
  
  input.onchange = (e) => {
    const file = (e.target as HTMLInputElement).files?.[0]
    if (!file) return
    
    const reader = new FileReader()
    reader.onload = (e) => {
      try {
        const importedConfigs = JSON.parse(e.target?.result as string)
        Object.assign(configs, importedConfigs)
        
        // 标记所有sections为已更改
        Object.keys(configs).forEach(section => {
          changedSections.value.add(section)
        })
        
        ElMessage.success('配置已导入，请保存更改')
      } catch (error) {
        ElMessage.error('配置文件格式错误')
      }
    }
    reader.readAsText(file)
  }
  
  input.click()
}

// 页面挂载时加载配置
onMounted(() => {
  // TODO: 从服务器加载当前配置
})
</script>

<style scoped>
.system-config {
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}


.config-tabs {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  margin-bottom: 24px;
}

.tab-label {
  display: flex;
  align-items: center;
  gap: 6px;
}

.config-section {
  padding: 20px;
}

.config-form {
  max-width: 600px;
}

.config-form .el-form-item {
  margin-bottom: 20px;
}

.footer-actions {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.footer-actions .el-alert {
  margin-bottom: 16px;
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 12px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .system-config {
    padding: 12px;
  }
  
  .page-header .el-row {
    flex-direction: column;
    gap: 12px;
  }
  
  .header-actions {
    justify-content: flex-start;
  }
  
  .config-form {
    max-width: 100%;
  }
  
  .action-buttons {
    flex-direction: column;
  }
}
</style>