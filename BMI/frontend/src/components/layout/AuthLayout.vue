<template>
  <div class="auth-layout">
    <!-- Background animation -->
    <div class="background-animation">
      <div class="floating-shape shape-1"></div>
      <div class="floating-shape shape-2"></div>
      <div class="floating-shape shape-3"></div>
      <div class="floating-shape shape-4"></div>
    </div>
    
    <!-- Main content -->
    <div class="auth-container">
      <div class="auth-brand">
        <h1 class="brand-title gradient-text-enhanced">北冥智学</h1>
        <p class="brand-subtitle">Bei Ming Intelligence</p>
        <p class="brand-tagline">AI-Powered Personalized Learning for International Schools</p>
        <div class="brand-features">
          <div class="feature-item">🌍 Global Education Excellence</div>
          <div class="feature-item">🎯 Personalized Learning Paths</div>
          <div class="feature-item">🤖 AI-Powered Tutoring</div>
        </div>
      </div>
      
      <div class="auth-card glass-white">
        <router-view />
      </div>
    </div>
    
    <!-- Language selector -->
    <div class="language-selector">
      <el-select v-model="selectedLanguage" @change="handleLanguageChange">
        <el-option label="English" value="en" />
        <el-option label="中文" value="zh" />
      </el-select>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const selectedLanguage = ref('en')

const handleLanguageChange = (lang: string) => {
  // TODO: Implement i18n language switching
  console.log('Language changed to:', lang)
}
</script>

<style scoped>
.auth-layout {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem;
  position: relative;
  overflow: hidden;
}

.background-animation {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  z-index: 0;
}

.floating-shape {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  animation: float 6s ease-in-out infinite;
}

.shape-1 {
  width: 120px;
  height: 120px;
  top: 10%;
  left: 10%;
  animation-delay: 0s;
}

.shape-2 {
  width: 80px;
  height: 80px;
  top: 60%;
  left: 85%;
  animation-delay: -2s;
}

.shape-3 {
  width: 100px;
  height: 100px;
  top: 20%;
  left: 75%;
  animation-delay: -4s;
}

.shape-4 {
  width: 60px;
  height: 60px;
  top: 70%;
  left: 15%;
  animation-delay: -1s;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0px) rotate(0deg);
  }
  25% {
    transform: translateY(-20px) rotate(90deg);
  }
  50% {
    transform: translateY(-40px) rotate(180deg);
  }
  75% {
    transform: translateY(-20px) rotate(270deg);
  }
}

.auth-container {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 900px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 3rem;
  align-items: center;
}

.auth-brand {
  text-align: center;
  color: white;
}

.brand-title {
  font-size: 3.5rem;
  font-weight: bold;
  margin-bottom: 0.5rem;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
}

.brand-subtitle {
  font-size: 1.5rem;
  font-weight: 500;
  margin-bottom: 1rem;
  color: var(--bmi-text-light);
  text-shadow: 0 1px 4px rgba(0, 0, 0, 0.2);
}

.brand-tagline {
  font-size: 1.1rem;
  color: var(--bmi-text-light-secondary);
  max-width: 350px;
  margin: 0 auto 1.5rem;
  line-height: 1.5;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.15);
}

.brand-features {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  max-width: 300px;
  margin: 0 auto;
}

.feature-item {
  font-size: 0.9rem;
  color: var(--bmi-text-light-secondary);
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
  padding: 0.25rem 0;
  text-align: center;
}

.auth-card {
  padding: 3rem;
  border-radius: 24px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.1);
  min-height: 500px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.language-selector {
  position: absolute;
  top: 2rem;
  right: 2rem;
  z-index: 10;
}

.language-selector :deep(.el-select) {
  width: 120px;
}

.language-selector :deep(.el-input__inner) {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: white;
}

.language-selector :deep(.el-input__inner::placeholder) {
  color: rgba(255, 255, 255, 0.7);
}

/* Responsive design */
@media (max-width: 768px) {
  .auth-container {
    grid-template-columns: 1fr;
    gap: 2rem;
    max-width: 400px;
  }
  
  .brand-title {
    font-size: 2.5rem;
  }
  
  .auth-card {
    padding: 2rem;
    min-height: auto;
  }
}

@media (max-width: 480px) {
  .auth-layout {
    padding: 1rem;
  }
  
  .brand-title {
    font-size: 2rem;
  }
  
  .auth-card {
    padding: 1.5rem;
  }
}
</style>