<template>
  <div class="home-view">
    <div class="hero-section">
      <h1 class="hero-title">欢迎来到北冥智学</h1>
      <p class="hero-subtitle">AI赋能的K12个性化学习平台</p>
      <div class="hero-actions">
        <el-button type="primary" size="large" @click="$router.push('/login')">
          开始学习
        </el-button>
        <el-button size="large" @click="$router.push('/about')">
          了解更多
        </el-button>
      </div>
    </div>
    
    <div class="features-section">
      <h2>为什么选择北冥智学？</h2>
      <div class="features-grid">
        <div class="feature-card">
          <h3>AI个性化辅导</h3>
          <p>智能分析学习习惯，提供个性化学习方案</p>
        </div>
        <div class="feature-card">
          <h3>实时学习支持</h3>
          <p>24/7在线AI导师，随时解答学习疑问</p>
        </div>
        <div class="feature-card">
          <h3>进度可视化</h3>
          <p>详细的学习报告和进度跟踪</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'

onMounted(() => {
  console.log('Home view mounted')
})
</script>

<style scoped>
.home-view {
  min-height: 100vh;
  padding: 2rem;
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  background-attachment: fixed;
}

.hero-section {
  text-align: center;
  padding: 4rem 0;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
  border-radius: 20px;
  margin-bottom: 2rem;
}

.hero-title {
  font-size: 3.2rem;
  font-weight: 800;
  margin-bottom: 1rem;
  color: #2d3748;
  text-shadow: 0 2px 4px rgba(102, 126, 234, 0.15);
  position: relative;
}

.hero-title::before {
  content: '';
  position: absolute;
  bottom: -8px;
  left: 50%;
  transform: translateX(-50%);
  width: 120px;
  height: 4px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 2px;
}

.hero-subtitle {
  font-size: 1.3rem;
  color: #4a5568;
  margin-bottom: 2rem;
  font-weight: 500;
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
}

.hero-actions {
  gap: 1rem;
  display: flex;
  justify-content: center;
}

.features-section {
  max-width: 1200px;
  margin: 4rem auto;
  padding: 2rem;
}

.features-section h2 {
  text-align: center;
  margin-bottom: 3rem;
  font-size: 2.2rem;
  color: #2d3748;
  font-weight: 700;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 2.5rem;
}

.feature-card {
  padding: 2.5rem 2rem;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.08);
  text-align: center;
  background: white;
  border: 1px solid rgba(102, 126, 234, 0.1);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.feature-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.feature-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 8px 30px rgba(102, 126, 234, 0.15);
}

.feature-card h3 {
  color: #2d3748;
  font-size: 1.4rem;
  font-weight: 600;
  margin-bottom: 1rem;
}

.feature-card p {
  color: #4a5568;
  font-size: 1rem;
  line-height: 1.6;
  margin: 0;
}

/* 响应式设计和增强对比度 */
@media (max-width: 768px) {
  .home-view {
    padding: 1rem;
  }
  
  .hero-section {
    padding: 2rem 1rem;
  }
  
  .hero-title {
    font-size: 2.4rem;
    color: #1a202c; /* 更深的颜色在小屏设备上 */
  }
  
  .hero-subtitle {
    font-size: 1.1rem;
    color: #2d3748; /* 增强对比度 */
  }
  
  .features-section {
    padding: 1rem;
  }
  
  .features-section h2 {
    font-size: 1.8rem;
  }
  
  .features-grid {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }
}

/* 高对比度模式支持 */
@media (prefers-contrast: high) {
  .hero-title {
    color: #000000 !important;
    text-shadow: none;
  }
  
  .hero-subtitle {
    color: #1a202c !important;
  }
  
  .features-section h2 {
    color: #000000 !important;
  }
  
  .feature-card h3 {
    color: #000000 !important;
  }
  
  .feature-card p {
    color: #1a202c !important;
  }
}
</style>