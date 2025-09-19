<template>
  <div class="mobile-quick-actions">
    <div class="actions-header">
      <h4>快捷操作</h4>
      <p class="header-desc">选择您需要执行的操作</p>
    </div>

    <div class="actions-grid">
      <!-- 主要操作 -->
      <div class="action-section">
        <h5 class="section-title">主要操作</h5>
        <div class="action-row">
          <div 
            v-for="action in primaryActions"
            :key="action.key"
            class="action-card primary"
            @click="handleActionClick(action)"
          >
            <div class="action-icon" :style="{ backgroundColor: action.color }">
              <el-icon :size="24">
                <component :is="action.icon" />
              </el-icon>
            </div>
            <div class="action-content">
              <h6>{{ action.title }}</h6>
              <p>{{ action.description }}</p>
            </div>
            <div class="action-arrow">
              <el-icon><ArrowRight /></el-icon>
            </div>
          </div>
        </div>
      </div>

      <!-- 学习工具 -->
      <div class="action-section">
        <h5 class="section-title">学习工具</h5>
        <div class="action-grid-layout">
          <div 
            v-for="tool in learningTools"
            :key="tool.key"
            class="action-card compact"
            @click="handleActionClick(tool)"
          >
            <div class="action-icon" :style="{ backgroundColor: tool.color }">
              <el-icon :size="20">
                <component :is="tool.icon" />
              </el-icon>
            </div>
            <span class="action-label">{{ tool.title }}</span>
          </div>
        </div>
      </div>

      <!-- AI助手 -->
      <div class="action-section">
        <h5 class="section-title">AI助手</h5>
        <div class="action-row">
          <div 
            v-for="ai in aiActions"
            :key="ai.key"
            class="action-card ai-card"
            @click="handleActionClick(ai)"
          >
            <div class="ai-gradient">
              <div class="action-icon ai">
                <el-icon :size="22">
                  <component :is="ai.icon" />
                </el-icon>
              </div>
              <div class="action-content">
                <h6>{{ ai.title }}</h6>
                <p>{{ ai.description }}</p>
              </div>
              <div class="ai-badge">
                <span>AI</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 快捷功能 -->
      <div class="action-section">
        <h5 class="section-title">快捷功能</h5>
        <div class="quick-shortcuts">
          <div 
            v-for="shortcut in shortcuts"
            :key="shortcut.key"
            class="shortcut-item"
            @click="handleActionClick(shortcut)"
          >
            <el-icon :size="16" :color="shortcut.color">
              <component :is="shortcut.icon" />
            </el-icon>
            <span>{{ shortcut.title }}</span>
            <el-icon size="12" color="#999">
              <ArrowRight />
            </el-icon>
          </div>
        </div>
      </div>
    </div>

    <!-- 最近使用 -->
    <div v-if="recentActions.length > 0" class="recent-section">
      <h5 class="section-title">最近使用</h5>
      <div class="recent-actions">
        <div 
          v-for="recent in recentActions"
          :key="recent.key"
          class="recent-item"
          @click="handleActionClick(recent)"
        >
          <div class="recent-icon">
            <el-icon :size="18" :color="recent.color">
              <component :is="recent.icon" />
            </el-icon>
          </div>
          <div class="recent-content">
            <span class="recent-title">{{ recent.title }}</span>
            <span class="recent-time">{{ formatTime(recent.lastUsed) }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 自定义操作 -->
    <div class="custom-section">
      <el-button 
        type="text" 
        @click="showCustomizeDialog = true"
        class="customize-button"
      >
        <el-icon><Setting /></el-icon>
        自定义快捷操作
      </el-button>
    </div>

    <!-- 自定义对话框 -->
    <el-dialog 
      v-model="showCustomizeDialog" 
      title="自定义快捷操作" 
      width="90%"
    >
      <div class="customize-content">
        <p class="customize-desc">选择您常用的操作，最多可添加8个到快捷区域</p>
        
        <div class="available-actions">
          <h6>可用操作</h6>
          <div class="action-list">
            <div 
              v-for="action in allActions"
              :key="action.key"
              class="action-option"
              :class="{ selected: selectedActions.includes(action.key) }"
              @click="toggleAction(action.key)"
            >
              <el-icon :size="18" :color="action.color">
                <component :is="action.icon" />
              </el-icon>
              <span>{{ action.title }}</span>
              <el-icon v-if="selectedActions.includes(action.key)" color="#409eff">
                <Check />
              </el-icon>
            </div>
          </div>
        </div>
        
        <div class="selected-preview">
          <h6>已选择 ({{ selectedActions.length }}/8)</h6>
          <div class="preview-grid">
            <div 
              v-for="actionKey in selectedActions"
              :key="actionKey"
              class="preview-item"
            >
              <el-icon :size="16">
                <component :is="getActionByKey(actionKey)?.icon" />
              </el-icon>
              <span>{{ getActionByKey(actionKey)?.title }}</span>
            </div>
          </div>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="resetCustomization">重置</el-button>
        <el-button @click="showCustomizeDialog = false">取消</el-button>
        <el-button type="primary" @click="saveCustomization">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  Plus, Document, TrendCharts, User, Setting, 
  ArrowRight, Cpu, CollectionTag, Edit, Camera, 
  VideoCamera, Microphone, Calendar, Clock, 
  Search, Download, Upload, Share, Check,
  ChatDotRound, QuestionFilled, PictureRounded,
  Files, FolderOpened, Star, Bell
} from '@element-plus/icons-vue'

// Props
const props = defineProps<{
  actions: any[]
}>()

// Emits
const emit = defineEmits<{
  'action-clicked': [actionKey: string]
}>()

// 响应式数据
const showCustomizeDialog = ref(false)
const selectedActions = ref<string[]>([])

// 主要操作
const primaryActions = ref([
  {
    key: 'new-project',
    title: '新建项目',
    description: '创建新的PBL学习项目',
    icon: 'Plus',
    color: '#409eff'
  },
  {
    key: 'ai-tutor',
    title: 'AI导师',
    description: '获取智能学习指导',
    icon: 'Cpu',
    color: '#f56c6c'
  },
  {
    key: 'join-collaboration',
    title: '加入协作',
    description: '参与团队项目协作',
    icon: 'User',
    color: '#67c23a'
  }
])

// 学习工具
const learningTools = ref([
  { key: 'note-taking', title: '笔记', icon: 'Edit', color: '#e6a23c' },
  { key: 'voice-memo', title: '语音', icon: 'Microphone', color: '#909399' },
  { key: 'photo-scan', title: '拍照', icon: 'Camera', color: '#f56c6c' },
  { key: 'video-record', title: '录像', icon: 'VideoCamera', color: '#409eff' },
  { key: 'calendar', title: '日程', icon: 'Calendar', color: '#67c23a' },
  { key: 'timer', title: '计时', icon: 'Clock', color: '#e6a23c' }
])

// AI助手操作
const aiActions = ref([
  {
    key: 'ai-chat',
    title: 'AI对话',
    description: '与AI助手实时交流',
    icon: 'ChatDotRound',
    color: '#409eff'
  },
  {
    key: 'ai-analyze',
    title: 'AI分析',
    description: '智能分析学习数据',
    icon: 'TrendCharts',
    color: '#67c23a'
  },
  {
    key: 'ai-recommend',
    title: 'AI推荐',
    description: '获取个性化推荐',
    icon: 'CollectionTag',
    color: '#e6a23c'
  }
])

// 快捷功能
const shortcuts = ref([
  { key: 'search', title: '搜索资源', icon: 'Search', color: '#409eff' },
  { key: 'favorites', title: '我的收藏', icon: 'Star', color: '#f56c6c' },
  { key: 'downloads', title: '下载管理', icon: 'Download', color: '#67c23a' },
  { key: 'share', title: '分享内容', icon: 'Share', color: '#e6a23c' },
  { key: 'help', title: '帮助中心', icon: 'QuestionFilled', color: '#909399' }
])

// 最近使用
const recentActions = ref([
  { 
    key: 'ai-chat', 
    title: 'AI对话', 
    icon: 'ChatDotRound', 
    color: '#409eff',
    lastUsed: '2024-01-15T10:30:00Z'
  },
  { 
    key: 'note-taking', 
    title: '笔记', 
    icon: 'Edit', 
    color: '#e6a23c',
    lastUsed: '2024-01-15T09:15:00Z'
  },
  { 
    key: 'photo-scan', 
    title: '拍照', 
    icon: 'Camera', 
    color: '#f56c6c',
    lastUsed: '2024-01-14T16:45:00Z'
  }
])

// 所有可用操作
const allActions = computed(() => {
  return [
    ...primaryActions.value,
    ...learningTools.value,
    ...aiActions.value,
    ...shortcuts.value,
    { key: 'files', title: '文件管理', icon: 'Files', color: '#909399' },
    { key: 'folders', title: '文件夹', icon: 'FolderOpened', color: '#67c23a' },
    { key: 'notifications', title: '通知', icon: 'Bell', color: '#e6a23c' },
    { key: 'gallery', title: '图库', icon: 'PictureRounded', color: '#f56c6c' }
  ]
})

// 方法
const handleActionClick = (action: any) => {
  console.log('Action clicked:', action.key)
  
  // 添加到最近使用
  addToRecent(action)
  
  // 发射事件
  emit('action-clicked', action.key)
  
  // 显示操作反馈
  ElMessage.success(`正在执行：${action.title}`)
}

const addToRecent = (action: any) => {
  const existingIndex = recentActions.value.findIndex(r => r.key === action.key)
  
  if (existingIndex > -1) {
    // 更新时间并移到最前
    recentActions.value.splice(existingIndex, 1)
  }
  
  recentActions.value.unshift({
    key: action.key,
    title: action.title,
    icon: action.icon,
    color: action.color,
    lastUsed: new Date().toISOString()
  })
  
  // 保持最多5个最近使用
  if (recentActions.value.length > 5) {
    recentActions.value = recentActions.value.slice(0, 5)
  }
  
  // 保存到本地存储
  localStorage.setItem('recentActions', JSON.stringify(recentActions.value))
}

const formatTime = (time: string): string => {
  const now = new Date()
  const actionTime = new Date(time)
  const diff = now.getTime() - actionTime.getTime()
  
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  
  if (minutes < 1) return '刚刚使用'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`
  
  return new Intl.DateTimeFormat('zh-CN', {
    month: 'short',
    day: 'numeric'
  }).format(actionTime)
}

const getActionByKey = (key: string) => {
  return allActions.value.find(action => action.key === key)
}

const toggleAction = (actionKey: string) => {
  const index = selectedActions.value.indexOf(actionKey)
  if (index > -1) {
    selectedActions.value.splice(index, 1)
  } else if (selectedActions.value.length < 8) {
    selectedActions.value.push(actionKey)
  } else {
    ElMessage.warning('最多只能选择8个快捷操作')
  }
}

const saveCustomization = () => {
  localStorage.setItem('customQuickActions', JSON.stringify(selectedActions.value))
  showCustomizeDialog.value = false
  ElMessage.success('快捷操作设置已保存')
}

const resetCustomization = () => {
  selectedActions.value = ['new-project', 'ai-chat', 'note-taking', 'search']
}

// 生命周期
onMounted(() => {
  // 加载最近使用
  const savedRecent = localStorage.getItem('recentActions')
  if (savedRecent) {
    recentActions.value = JSON.parse(savedRecent)
  }
  
  // 加载自定义设置
  const savedCustom = localStorage.getItem('customQuickActions')
  if (savedCustom) {
    selectedActions.value = JSON.parse(savedCustom)
  } else {
    selectedActions.value = ['new-project', 'ai-chat', 'note-taking', 'search']
  }
})
</script>

<style scoped>
.mobile-quick-actions {
  padding: 20px 16px;
  background: #f8f9fa;
  min-height: 100%;
}

/* 头部 */
.actions-header {
  text-align: center;
  margin-bottom: 24px;
}

.actions-header h4 {
  margin: 0 0 8px 0;
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
}

.header-desc {
  margin: 0;
  font-size: 13px;
  color: #666;
}

/* 操作网格 */
.actions-grid {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.action-section {
  background: white;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.section-title {
  margin: 0 0 16px 0;
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
  padding-bottom: 8px;
  border-bottom: 1px solid #f0f0f0;
}

/* 操作卡片 */
.action-row {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.action-card {
  display: flex;
  align-items: center;
  padding: 16px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid #f0f0f0;
}

.action-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.action-card.primary {
  background: #fafbff;
  border-color: #e6f0ff;
}

.action-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin-right: 16px;
  flex-shrink: 0;
}

.action-content {
  flex: 1;
}

.action-content h6 {
  margin: 0 0 4px 0;
  font-size: 15px;
  font-weight: 600;
  color: #1a1a1a;
}

.action-content p {
  margin: 0;
  font-size: 12px;
  color: #666;
  line-height: 1.4;
}

.action-arrow {
  color: #ccc;
}

/* 网格布局 */
.action-grid-layout {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.action-card.compact {
  flex-direction: column;
  padding: 16px 12px;
  text-align: center;
  gap: 8px;
  min-height: 90px;
}

.action-card.compact .action-icon {
  width: 36px;
  height: 36px;
  margin: 0 0 8px 0;
}

.action-label {
  font-size: 12px;
  color: #1a1a1a;
  font-weight: 500;
}

/* AI卡片 */
.action-card.ai-card {
  padding: 0;
  border: none;
  overflow: hidden;
}

.ai-gradient {
  width: 100%;
  padding: 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  position: relative;
}

.ai-gradient .action-icon {
  background: rgba(255, 255, 255, 0.2);
  margin-right: 16px;
}

.ai-gradient .action-content h6 {
  color: white;
}

.ai-gradient .action-content p {
  color: rgba(255, 255, 255, 0.8);
}

.ai-badge {
  position: absolute;
  top: 8px;
  right: 8px;
  background: rgba(255, 255, 255, 0.2);
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 10px;
  font-weight: 600;
}

/* 快捷功能 */
.quick-shortcuts {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.shortcut-item {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  background: #f8f9fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  gap: 12px;
}

.shortcut-item:hover {
  background: #f0f0f0;
}

.shortcut-item span {
  flex: 1;
  font-size: 14px;
  color: #1a1a1a;
}

/* 最近使用 */
.recent-section {
  background: white;
  border-radius: 16px;
  padding: 20px;
  margin-top: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.recent-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.recent-item {
  display: flex;
  align-items: center;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.recent-item:hover {
  background: #f0f0f0;
}

.recent-icon {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
  margin-right: 12px;
}

.recent-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.recent-title {
  font-size: 13px;
  font-weight: 500;
  color: #1a1a1a;
}

.recent-time {
  font-size: 11px;
  color: #999;
}

/* 自定义操作 */
.custom-section {
  text-align: center;
  padding: 20px 0;
}

.customize-button {
  color: #666;
  font-size: 13px;
}

.customize-button .el-icon {
  margin-right: 4px;
}

/* 自定义对话框 */
.customize-content {
  max-height: 60vh;
  overflow-y: auto;
}

.customize-desc {
  margin: 0 0 20px 0;
  font-size: 13px;
  color: #666;
  text-align: center;
}

.available-actions,
.selected-preview {
  margin-bottom: 24px;
}

.available-actions h6,
.selected-preview h6 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
}

.action-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.action-option {
  display: flex;
  align-items: center;
  padding: 12px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  gap: 8px;
}

.action-option:hover {
  border-color: #409eff;
}

.action-option.selected {
  border-color: #409eff;
  background: #f0f9ff;
}

.action-option span {
  flex: 1;
  font-size: 13px;
  color: #1a1a1a;
}

.preview-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
}

.preview-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px 8px;
  background: #f0f9ff;
  border-radius: 8px;
  gap: 4px;
}

.preview-item span {
  font-size: 11px;
  color: #409eff;
  text-align: center;
}

/* 暗色模式 */
@media (prefers-color-scheme: dark) {
  .mobile-quick-actions {
    background: #1a1a1a;
  }
  
  .action-section,
  .recent-section {
    background: #2d2d2d;
  }
  
  .actions-header h4,
  .section-title,
  .action-content h6,
  .action-label,
  .shortcut-item span,
  .recent-title {
    color: #ffffff;
  }
  
  .header-desc,
  .action-content p {
    color: #cccccc;
  }
  
  .action-card {
    border-color: #404040;
    background: #2d2d2d;
  }
  
  .action-card.primary {
    background: #1a2332;
    border-color: #2a3f5f;
  }
  
  .shortcut-item,
  .recent-item {
    background: #404040;
  }
  
  .shortcut-item:hover,
  .recent-item:hover {
    background: #4a4a4a;
  }
  
  .recent-icon {
    background: #2d2d2d;
  }
}

/* 响应式设计 */
@media (max-width: 480px) {
  .mobile-quick-actions {
    padding: 16px 12px;
  }
  
  .action-section,
  .recent-section {
    padding: 16px;
  }
  
  .action-grid-layout {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .action-list {
    grid-template-columns: 1fr;
  }
  
  .preview-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .action-card {
    padding: 12px;
  }
  
  .action-icon {
    width: 40px;
    height: 40px;
    margin-right: 12px;
  }
  
  .action-card.compact .action-icon {
    width: 32px;
    height: 32px;
  }
}
</style>