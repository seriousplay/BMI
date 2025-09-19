<template>
  <div class="progress-view">
    <div class="progress-header">
      <h1>📈 学习进度</h1>
      <p>查看你的学习成长和进步轨迹</p>
    </div>
    
    <div class="progress-cards">
      <div class="progress-card main-card">
        <div class="card-icon">📊</div>
        <div class="card-content">
          <h3>详细学习分析</h3>
          <p>查看完整的学习进展报告，包括知识图谱、技能树和个性化建议</p>
          <router-link to="/student/learning-progress" class="action-btn">
            查看详细分析 →
          </router-link>
        </div>
      </div>
      
      <div class="progress-card">
        <div class="card-icon">🎯</div>
        <div class="card-content">
          <h3>学习目标</h3>
          <p>设置和追踪你的学习目标</p>
          <button class="action-btn" disabled>即将推出</button>
        </div>
      </div>
      
      <div class="progress-card">
        <div class="card-icon">📚</div>
        <div class="card-content">
          <h3>学习统计</h3>
          <p>查看学习时间和活跃度统计</p>
          <button class="action-btn" disabled>即将推出</button>
        </div>
      </div>
      
      <div class="progress-card">
        <div class="card-icon">🏆</div>
        <div class="card-content">
          <h3>成就系统</h3>
          <p>解锁学习徽章和奖励</p>
          <router-link to="/student/achievements" class="action-btn">
            查看成就 →
          </router-link>
        </div>
      </div>
    </div>
    
    <div class="quick-stats">
      <h2>快速概览</h2>
      <div class="stats-grid">
        <div class="stat-item">
          <div class="stat-number">{{ quickStats.totalSessions }}</div>
          <div class="stat-label">学习会话</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ quickStats.averageLevel }}%</div>
          <div class="stat-label">平均掌握度</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ quickStats.streak }}</div>
          <div class="stat-label">连续学习天数</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ quickStats.subjects }}</div>
          <div class="stat-label">学习学科</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

const quickStats = ref({
  totalSessions: 12,
  averageLevel: 67,
  streak: 5,
  subjects: 3
})

onMounted(async () => {
  console.log('Progress view mounted')
  await loadLearningProgress()
})

// 加载学习进度数据
const loadLearningProgress = async () => {
  try {
    // 模拟从后端获取学习数据
    const response = await fetch('http://localhost:8001/api/v1/learning/dashboard', {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      }
    })
    
    if (response.ok) {
      const data = await response.json()
      console.log('学习进度数据:', data)
      
      // 更新快速统计数据
      if (data.quick_stats) {
        quickStats.value = {
          totalSessions: data.quick_stats.total_sessions || 0,
          averageLevel: Math.round(data.quick_stats.average_mastery || 0),
          streak: data.quick_stats.learning_streak || 0,
          subjects: data.quick_stats.active_subjects || 0
        }
      }
    } else {
      console.warn('无法加载学习进度数据，使用默认值')
    }
  } catch (error) {
    console.error('加载学习进度失败:', error)
    console.log('使用演示数据')
  }
}
</script>

<style scoped>
.progress-view {
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
}

.progress-header {
  text-align: center;
  margin-bottom: 40px;
  color: white;
}

.progress-header h1 {
  font-size: 2.5rem;
  margin-bottom: 10px;
}

.progress-header p {
  font-size: 1.1rem;
  opacity: 0.9;
}

.progress-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 25px;
  margin-bottom: 40px;
  max-width: 1200px;
  margin-left: auto;
  margin-right: auto;
}

.progress-card {
  background: white;
  padding: 30px;
  border-radius: 15px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.1);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  display: flex;
  align-items: flex-start;
  gap: 20px;
}

.progress-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 15px 40px rgba(0,0,0,0.2);
}

.progress-card.main-card {
  border: 3px solid #4299e1;
  background: linear-gradient(135deg, #ebf8ff 0%, #bee3f8 100%);
}

.card-icon {
  font-size: 3rem;
  flex-shrink: 0;
}

.card-content {
  flex: 1;
}

.card-content h3 {
  color: #2d3748;
  font-size: 1.3rem;
  margin-bottom: 10px;
}

.card-content p {
  color: #718096;
  margin-bottom: 15px;
  line-height: 1.5;
}

.action-btn {
  display: inline-block;
  padding: 10px 20px;
  background: #4299e1;
  color: white;
  text-decoration: none;
  border-radius: 8px;
  transition: background 0.3s ease;
  border: none;
  cursor: pointer;
  font-size: 0.9rem;
}

.action-btn:hover:not(:disabled) {
  background: #3182ce;
}

.action-btn:disabled {
  background: #cbd5e0;
  cursor: not-allowed;
}

.progress-card.main-card .action-btn {
  background: #2b6cb0;
  font-weight: 600;
}

.progress-card.main-card .action-btn:hover {
  background: #2c5282;
}

.quick-stats {
  background: white;
  padding: 30px;
  border-radius: 15px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.1);
  max-width: 800px;
  margin: 0 auto;
}

.quick-stats h2 {
  color: #2d3748;
  text-align: center;
  margin-bottom: 25px;
  font-size: 1.5rem;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 20px;
}

.stat-item {
  text-align: center;
  padding: 20px;
  background: #f7fafc;
  border-radius: 10px;
  border: 1px solid #e2e8f0;
}

.stat-number {
  font-size: 2.5rem;
  font-weight: bold;
  color: #4299e1;
  margin-bottom: 5px;
}

.stat-label {
  color: #718096;
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .progress-view {
    padding: 15px;
  }
  
  .progress-cards {
    grid-template-columns: 1fr;
  }
  
  .progress-card {
    padding: 20px;
  }
  
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .progress-header h1 {
    font-size: 2rem;
  }
}
</style>