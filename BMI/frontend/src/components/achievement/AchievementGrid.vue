<template>
  <div class="achievement-grid">
    <div 
      v-for="achievement in achievements" 
      :key="achievement.id"
      class="achievement-card"
      :class="{ 'unlocked': achievement.unlocked, 'locked': !achievement.unlocked }"
      @click="showAchievementDetail(achievement)"
    >
      <!-- 成就图标 -->
      <div class="achievement-badge">
        <el-icon 
          :class="['badge-icon', { 'unlocked': achievement.unlocked }]"
          :style="{ color: achievement.unlocked ? achievement.color : '#d1d5db' }"
        >
          <component :is="getIconComponent(achievement.icon)" />
        </el-icon>
        
        <!-- 解锁状态指示器 -->
        <div v-if="achievement.unlocked" class="unlock-indicator">
          <el-icon><Check /></el-icon>
        </div>
        
        <!-- 进度指示器 -->
        <div v-else-if="achievement.progress !== undefined" class="progress-ring">
          <el-progress 
            type="circle" 
            :percentage="getProgressPercentage(achievement)"
            :width="60"
            :stroke-width="4"
            :show-text="false"
            :color="achievement.color"
          />
          <span class="progress-text">
            {{ achievement.progress }}/{{ achievement.maxProgress }}
          </span>
        </div>
      </div>

      <!-- 成就信息 -->
      <div class="achievement-info">
        <h3 class="achievement-title" :class="{ 'unlocked': achievement.unlocked }">
          {{ achievement.name }}
        </h3>
        <p class="achievement-desc" :class="{ 'unlocked': achievement.unlocked }">
          {{ achievement.description }}
        </p>
        
        <!-- 成就元数据 -->
        <div class="achievement-meta">
          <div class="achievement-points">
            <el-icon><Coin /></el-icon>
            {{ achievement.points }} 积分
          </div>
          <div class="achievement-category">
            <el-tag 
              :type="getCategoryType(achievement.category)" 
              size="small"
            >
              {{ getCategoryName(achievement.category) }}
            </el-tag>
          </div>
        </div>

        <!-- 解锁时间 -->
        <div v-if="achievement.unlocked && achievement.unlockedAt" class="unlock-time">
          <el-icon><Clock /></el-icon>
          {{ formatUnlockTime(achievement.unlockedAt) }}
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-if="achievements.length === 0" class="empty-state">
      <el-icon class="empty-icon"><Medal /></el-icon>
      <p>暂无成就</p>
    </div>
  </div>

  <!-- 成就详情弹窗 -->
  <el-dialog
    v-model="showDetailDialog"
    :title="selectedAchievement?.name"
    width="400px"
    :show-close="true"
  >
    <div v-if="selectedAchievement" class="achievement-detail">
      <div class="detail-badge">
        <el-icon 
          :style="{ color: selectedAchievement.unlocked ? selectedAchievement.color : '#d1d5db' }"
          class="detail-icon"
        >
          <component :is="getIconComponent(selectedAchievement.icon)" />
        </el-icon>
      </div>
      
      <div class="detail-info">
        <h2 class="detail-title">{{ selectedAchievement.name }}</h2>
        <p class="detail-description">{{ selectedAchievement.description }}</p>
        
        <div class="detail-stats">
          <div class="stat-item">
            <span class="stat-label">积分奖励:</span>
            <span class="stat-value">{{ selectedAchievement.points }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">类别:</span>
            <span class="stat-value">{{ getCategoryName(selectedAchievement.category) }}</span>
          </div>
          <div v-if="selectedAchievement.unlocked && selectedAchievement.unlockedAt" class="stat-item">
            <span class="stat-label">解锁时间:</span>
            <span class="stat-value">{{ formatDetailTime(selectedAchievement.unlockedAt) }}</span>
          </div>
          <div v-else-if="selectedAchievement.progress !== undefined" class="stat-item">
            <span class="stat-label">进度:</span>
            <span class="stat-value">
              {{ selectedAchievement.progress }}/{{ selectedAchievement.maxProgress }}
              ({{ getProgressPercentage(selectedAchievement) }}%)
            </span>
          </div>
        </div>
      </div>
    </div>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import {
  Check,
  Clock,
  Coin,
  Medal,
  Star,
  Reading,
  User,
  Present,
  Trophy,
  Flag,
  Aim,
  Timer,
  TrendCharts,
  Lightning,
  MagicStick,
  Cpu,
  DataBoard,
  Guide,
  Connection,
  Stopwatch
} from '@element-plus/icons-vue'

// Props
interface Achievement {
  id: string
  name: string
  description: string
  icon: string
  color: string
  points: number
  category: 'learning' | 'social' | 'special'
  unlocked: boolean
  unlockedAt?: Date
  progress?: number
  maxProgress?: number
}

const props = defineProps<{
  achievements: Achievement[]
}>()

// 响应式数据
const showDetailDialog = ref(false)
const selectedAchievement = ref<Achievement | null>(null)

// 图标组件映射
const iconComponents = {
  Check,
  Clock,
  Coin,
  Medal,
  Star,
  Reading,
  BookOpen: Reading, // 别名映射
  User,
  Users: User, // 别名映射
  Present,
  Gift: Present, // 别名映射
  Trophy,
  Flag,
  Crown: Flag, // 别名映射
  Aim,
  Target: Aim, // 别名映射
  Timer,
  Stopwatch,
  TrendCharts,
  Lightning,
  MagicStick,
  Cpu,
  DataBoard,
  Guide,
  Connection
}

// 方法
const getIconComponent = (iconName: string) => {
  return iconComponents[iconName as keyof typeof iconComponents] || Medal
}

const getProgressPercentage = (achievement: Achievement) => {
  if (!achievement.progress || !achievement.maxProgress) return 0
  return Math.round((achievement.progress / achievement.maxProgress) * 100)
}

const getCategoryType = (category: string) => {
  const types = {
    learning: 'primary',
    social: 'success',
    special: 'warning'
  }
  return types[category as keyof typeof types] || 'info'
}

const getCategoryName = (category: string) => {
  const names = {
    learning: '学习成就',
    social: '社交成就',
    special: '特殊成就'
  }
  return names[category as keyof typeof names] || category
}

const formatUnlockTime = (date: Date) => {
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  
  if (days === 0) return '今天解锁'
  if (days === 1) return '昨天解锁'
  if (days < 7) return `${days}天前解锁`
  return date.toLocaleDateString() + ' 解锁'
}

const formatDetailTime = (date: Date) => {
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const showAchievementDetail = (achievement: Achievement) => {
  selectedAchievement.value = achievement
  showDetailDialog.value = true
}
</script>

<style scoped>
.achievement-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
  padding: 16px 0;
}

.achievement-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  border: 2px solid #f1f5f9;
  transition: all 0.3s ease;
  cursor: pointer;
  position: relative;
  overflow: hidden;
}

.achievement-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
  border-color: #e2e8f0;
}

.achievement-card.unlocked {
  border-color: #10b981;
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.05), rgba(16, 185, 129, 0.02));
}

.achievement-card.unlocked:hover {
  border-color: #059669;
  box-shadow: 0 8px 25px rgba(16, 185, 129, 0.25);
}

.achievement-card.locked {
  opacity: 0.7;
}

.achievement-badge {
  position: relative;
  text-align: center;
  margin-bottom: 16px;
}

.badge-icon {
  font-size: 3rem;
  padding: 16px;
  background: #f8fafc;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.badge-icon.unlocked {
  background: rgba(16, 185, 129, 0.1);
  transform: scale(1.05);
}

.unlock-indicator {
  position: absolute;
  top: 0;
  right: 0;
  background: #10b981;
  color: white;
  border-radius: 50%;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  transform: translate(8px, -8px);
  box-shadow: 0 2px 8px rgba(16, 185, 129, 0.4);
}

.progress-ring {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
}

.progress-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 12px;
  font-weight: 600;
  color: #64748b;
}

.achievement-info {
  text-align: center;
}

.achievement-title {
  font-size: 1.125rem;
  font-weight: 600;
  color: #64748b;
  margin: 0 0 8px 0;
  transition: color 0.3s ease;
}

.achievement-title.unlocked {
  color: #1a202c;
}

.achievement-desc {
  font-size: 0.875rem;
  color: #9ca3af;
  margin: 0 0 16px 0;
  line-height: 1.5;
  transition: color 0.3s ease;
}

.achievement-desc.unlocked {
  color: #64748b;
}

.achievement-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.achievement-points {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 0.875rem;
  color: #10b981;
  font-weight: 600;
}

.achievement-category {
  flex-shrink: 0;
}

.unlock-time {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  font-size: 0.75rem;
  color: #9ca3af;
}

.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 40px 20px;
  color: #9ca3af;
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: 16px;
  opacity: 0.5;
}

/* 详情弹窗样式 */
.achievement-detail {
  text-align: center;
}

.detail-badge {
  margin-bottom: 24px;
}

.detail-icon {
  font-size: 4rem;
  padding: 20px;
  background: #f8fafc;
  border-radius: 50%;
}

.detail-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: #1a202c;
  margin: 0 0 12px 0;
}

.detail-description {
  font-size: 1rem;
  color: #64748b;
  margin: 0 0 24px 0;
  line-height: 1.6;
}

.detail-stats {
  text-align: left;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #f1f5f9;
}

.stat-item:last-child {
  border-bottom: none;
}

.stat-label {
  font-weight: 500;
  color: #64748b;
}

.stat-value {
  font-weight: 600;
  color: #1a202c;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .achievement-grid {
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 16px;
  }
  
  .achievement-card {
    padding: 16px;
  }
  
  .badge-icon {
    font-size: 2.5rem;
    padding: 12px;
  }
}
</style>