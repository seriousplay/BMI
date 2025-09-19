<template>
  <div class="achievements-view">
    <!-- 页面头部 -->
    <div class="page-header">
      <h1 class="page-title">
        <el-icon><Trophy /></el-icon>
        我的成就
      </h1>
      <p class="page-description">
        记录你的学习成长足迹，见证每一个进步瞬间
      </p>
    </div>

    <!-- 成就统计 -->
    <div class="achievement-stats">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <el-icon class="stat-icon total"><Medal /></el-icon>
              <div class="stat-info">
                <div class="stat-number">{{ totalAchievements }}</div>
                <div class="stat-label">总成就数</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <el-icon class="stat-icon unlocked"><Star /></el-icon>
              <div class="stat-info">
                <div class="stat-number">{{ unlockedAchievements }}</div>
                <div class="stat-label">已解锁</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <el-icon class="stat-icon points"><Coin /></el-icon>
              <div class="stat-info">
                <div class="stat-number">{{ totalPoints }}</div>
                <div class="stat-label">积分</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <el-icon class="stat-icon rank"><Flag /></el-icon>
              <div class="stat-info">
                <div class="stat-number">{{ userRank }}</div>
                <div class="stat-label">排名</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 成就分类 -->
    <div class="achievement-categories">
      <el-tabs v-model="activeCategory" class="category-tabs">
        <el-tab-pane label="全部" name="all">
          <AchievementGrid :achievements="filteredAchievements" />
        </el-tab-pane>
        <el-tab-pane label="学习成就" name="learning">
          <AchievementGrid :achievements="learningAchievements" />
        </el-tab-pane>
        <el-tab-pane label="社交成就" name="social">
          <AchievementGrid :achievements="socialAchievements" />
        </el-tab-pane>
        <el-tab-pane label="特殊成就" name="special">
          <AchievementGrid :achievements="specialAchievements" />
        </el-tab-pane>
      </el-tabs>
    </div>

    <!-- 最近解锁 -->
    <div class="recent-achievements" v-if="recentAchievements.length > 0">
      <h2 class="section-title">
        <el-icon><Clock /></el-icon>
        最近解锁
      </h2>
      <div class="recent-list">
        <el-card
          v-for="achievement in recentAchievements"
          :key="achievement.id"
          class="recent-item"
        >
          <div class="recent-content">
            <div class="achievement-icon">
              <el-icon :style="{ color: achievement.color }">
                <component :is="achievement.icon" />
              </el-icon>
            </div>
            <div class="achievement-info">
              <h3 class="achievement-name">{{ achievement.name }}</h3>
              <p class="achievement-description">{{ achievement.description }}</p>
              <div class="achievement-meta">
                <span class="points">+{{ achievement.points }} 积分</span>
                <span class="unlock-time">{{ formatTime(achievement.unlockedAt) }}</span>
              </div>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import {
  Trophy,
  Medal,
  Star,
  Coin,
  Flag,
  Clock,
  Reading,
  User,
  Present
} from '@element-plus/icons-vue'
import AchievementGrid from '@/components/achievement/AchievementGrid.vue'

// 类型定义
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

// 响应式数据
const activeCategory = ref('all')
const achievements = ref<Achievement[]>([])

// 计算属性
const totalAchievements = computed(() => achievements.value.length)
const unlockedAchievements = computed(() => achievements.value.filter(a => a.unlocked).length)
const totalPoints = computed(() => 
  achievements.value.filter(a => a.unlocked).reduce((sum, a) => sum + a.points, 0)
)
const userRank = computed(() => '#42') // 模拟排名

const filteredAchievements = computed(() => {
  if (activeCategory.value === 'all') {
    return achievements.value
  }
  return achievements.value.filter(a => a.category === activeCategory.value)
})

const learningAchievements = computed(() => 
  achievements.value.filter(a => a.category === 'learning')
)

const socialAchievements = computed(() => 
  achievements.value.filter(a => a.category === 'social')
)

const specialAchievements = computed(() => 
  achievements.value.filter(a => a.category === 'special')
)

const recentAchievements = computed(() => 
  achievements.value
    .filter(a => a.unlocked && a.unlockedAt)
    .sort((a, b) => (b.unlockedAt?.getTime() || 0) - (a.unlockedAt?.getTime() || 0))
    .slice(0, 3)
)

// 时间格式化
const formatTime = (date: Date | undefined) => {
  if (!date) return ''
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  
  if (days === 0) return '今天'
  if (days === 1) return '昨天'
  if (days < 7) return `${days}天前`
  return date.toLocaleDateString()
}

// 加载成就数据
const loadAchievements = () => {
  // 模拟不同维度的学习目标成就数据
  achievements.value = [
    // 基础学习成就
    {
      id: '1',
      name: '初来乍到',
      description: '完成第一次登录，开启学习之旅',
      icon: 'Star',
      color: '#FFD700',
      points: 10,
      category: 'learning',
      unlocked: true,
      unlockedAt: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000)
    },
    {
      id: '2',
      name: '勤奋学习者',
      description: '连续学习7天，养成良好习惯',
      icon: 'Reading',
      color: '#4CAF50',
      points: 50,
      category: 'learning',
      unlocked: true,
      unlockedAt: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000)
    },
    {
      id: '3',
      name: '数学天才',
      description: '数学测验连续3次满分',
      icon: 'Medal',
      color: '#2196F3',
      points: 100,
      category: 'learning',
      unlocked: false,
      progress: 2,
      maxProgress: 3
    },
    {
      id: '4',
      name: '语文大师',
      description: '完成50篇阅读理解，提升语文素养',
      icon: 'Guide',
      color: '#FF5722',
      points: 80,
      category: 'learning',
      unlocked: false,
      progress: 32,
      maxProgress: 50
    },
    {
      id: '5',
      name: '英语达人',
      description: '掌握1000个英语单词',
      icon: 'DataBoard',
      color: '#9C27B0',
      points: 120,
      category: 'learning',
      unlocked: true,
      unlockedAt: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000)
    },
    {
      id: '6',
      name: '科学探索者',
      description: '完成20个科学实验',
      icon: 'Cpu',
      color: '#00BCD4',
      points: 90,
      category: 'learning',
      unlocked: false,
      progress: 8,
      maxProgress: 20
    },
    
    // 学习行为成就
    {
      id: '7',
      name: '时间管理专家',
      description: '连续一月每天按时完成学习计划',
      icon: 'Timer',
      color: '#795548',
      points: 150,
      category: 'learning',
      unlocked: false,
      progress: 18,
      maxProgress: 30
    },
    {
      id: '8',
      name: '思维导图高手',
      description: '制作30个思维导图整理知识',
      icon: 'TrendCharts',
      color: '#607D8B',
      points: 75,
      category: 'learning',
      unlocked: false,
      progress: 12,
      maxProgress: 30
    },
    {
      id: '9',
      name: '错题本专家',
      description: '整理并复习100道错题',
      icon: 'Medal',
      color: '#E91E63',
      points: 85,
      category: 'learning',
      unlocked: true,
      unlockedAt: new Date(Date.now() - 8 * 24 * 60 * 60 * 1000)
    },
    
    // 社交互动成就
    {
      id: '10',
      name: '互助之星',
      description: '帮助同学解答50个问题',
      icon: 'User',
      color: '#FF9800',
      points: 100,
      category: 'social',
      unlocked: false,
      progress: 23,
      maxProgress: 50
    },
    {
      id: '11',
      name: '讨论积极分子',
      description: '参与课堂讨论30次',
      icon: 'Guide',
      color: '#8BC34A',
      points: 60,
      category: 'social',
      unlocked: false,
      progress: 15,
      maxProgress: 30
    },
    {
      id: '12',
      name: '团队合作者',
      description: '完成10个小组项目',
      icon: 'User',
      color: '#673AB7',
      points: 120,
      category: 'social',
      unlocked: true,
      unlockedAt: new Date(Date.now() - 12 * 24 * 60 * 60 * 1000)
    },
    
    // 特殊挑战成就
    {
      id: '13',
      name: '完美一周',
      description: '一周内所有作业和测验满分',
      icon: 'Flag',
      color: '#9C27B0',
      points: 200,
      category: 'special',
      unlocked: true,
      unlockedAt: new Date(Date.now() - 3 * 60 * 60 * 1000)
    },
    {
      id: '14',
      name: '早起鸟儿',
      description: '连续15天早于8点开始学习',
      icon: 'Timer',
      color: '#FF5722',
      points: 80,
      category: 'special',
      unlocked: false,
      progress: 8,
      maxProgress: 15
    },
    {
      id: '15',
      name: '夜猫子学者',
      description: '深夜学习累计100小时（限制在合理范围内）',
      icon: 'Star',
      color: '#3F51B5',
      points: 90,
      category: 'special',
      unlocked: false,
      progress: 45,
      maxProgress: 100
    },
    {
      id: '16',
      name: '创新思维者',
      description: '提出5个创新性解题方法被老师采纳',
      icon: 'MagicStick',
      color: '#E91E63',
      points: 180,
      category: 'special',
      unlocked: false,
      progress: 2,
      maxProgress: 5
    },
    {
      id: '17',
      name: '效率之王',
      description: '单日完成学习任务效率达到95%以上，持续7天',
      icon: 'Lightning',
      color: '#FFC107',
      points: 140,
      category: 'special',
      unlocked: false,
      progress: 3,
      maxProgress: 7
    },
    {
      id: '18',
      name: '全能学霸',
      description: '各科成绩均进入班级前10%',
      icon: 'Trophy',
      color: '#FFD700',
      points: 300,
      category: 'special',
      unlocked: false,
      progress: 4,
      maxProgress: 6
    },
    
    // 自我提升成就
    {
      id: '19',
      name: '反思达人',
      description: '写30篇学习反思日记',
      icon: 'Reading',
      color: '#795548',
      points: 70,
      category: 'learning',
      unlocked: false,
      progress: 12,
      maxProgress: 30
    },
    {
      id: '20',
      name: '目标设定专家',
      description: '制定并达成15个学习目标',
      icon: 'Trophy',
      color: '#009688',
      points: 110,
      category: 'learning',
      unlocked: true,
      unlockedAt: new Date(Date.now() - 20 * 24 * 60 * 60 * 1000)
    }
  ]
}

onMounted(() => {
  console.log('Achievements view mounted')
  loadAchievements()
})
</script>

<style scoped>
.achievements-view {
  padding: 24px;
  background: #f8fafc;
  min-height: calc(100vh - 64px);
}

.page-header {
  text-align: center;
  margin-bottom: 32px;
}

.page-title {
  font-size: 2.5rem;
  font-weight: 700;
  color: #1a202c;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

.page-title .el-icon {
  font-size: 2.5rem;
  color: #f59e0b;
}

.page-description {
  font-size: 1.1rem;
  color: #64748b;
  margin: 0;
}

.achievement-stats {
  margin-bottom: 32px;
}

.stat-card {
  border: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  font-size: 2.5rem;
  padding: 12px;
  border-radius: 12px;
}

.stat-icon.total {
  background: linear-gradient(135deg, #f59e0b, #f97316);
  color: white;
}

.stat-icon.unlocked {
  background: linear-gradient(135deg, #10b981, #059669);
  color: white;
}

.stat-icon.points {
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: white;
}

.stat-icon.rank {
  background: linear-gradient(135deg, #8b5cf6, #7c3aed);
  color: white;
}

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 2rem;
  font-weight: 700;
  color: #1a202c;
  line-height: 1;
}

.stat-label {
  font-size: 0.875rem;
  color: #64748b;
  margin-top: 4px;
}

.achievement-categories {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 32px;
}

.category-tabs {
  --el-tabs-header-height: 48px;
}

.recent-achievements {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.section-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: #1a202c;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-title .el-icon {
  color: #6366f1;
}

.recent-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.recent-item {
  border: none;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.recent-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.recent-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.achievement-icon {
  flex-shrink: 0;
}

.achievement-icon .el-icon {
  font-size: 2rem;
  padding: 12px;
  background: #f8fafc;
  border-radius: 8px;
}

.achievement-info {
  flex: 1;
}

.achievement-name {
  font-size: 1.125rem;
  font-weight: 600;
  color: #1a202c;
  margin: 0 0 4px 0;
}

.achievement-description {
  font-size: 0.875rem;
  color: #64748b;
  margin: 0 0 8px 0;
}

.achievement-meta {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 0.75rem;
}

.points {
  color: #10b981;
  font-weight: 600;
}

.unlock-time {
  color: #9ca3af;
}
</style>