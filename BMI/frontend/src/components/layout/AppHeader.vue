<template>
  <header class="app-header glass-white">
    <div class="container">
      <div class="header-left">
        <router-link to="/" class="logo">
          <span class="logo-text gradient-text">北冥智学</span>
          <span class="logo-subtitle">Bei Ming Intelligence</span>
        </router-link>
      </div>
      
      <nav class="header-nav">
        <router-link to="/catalog" class="nav-link">Course Catalog</router-link>
        <router-link to="/about" class="nav-link">About</router-link>
      </nav>
      
      <div class="header-right">
        <template v-if="!authStore.isAuthenticated">
          <router-link to="/auth/login" class="btn btn-outline">Login</router-link>
          <router-link to="/auth/register" class="btn btn-primary">Get Started</router-link>
        </template>
        <template v-else>
          <router-link :to="`/${authStore.userRole}`" class="btn btn-primary">
            Dashboard
          </router-link>
        </template>
      </div>
    </div>
  </header>
</template>

<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
</script>

<style scoped>
.app-header {
  position: sticky;
  top: 0;
  z-index: 100;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 1rem 2rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-left {
  display: flex;
  align-items: center;
}

.logo {
  text-decoration: none;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.logo-text {
  font-size: 1.5rem;
  font-weight: 700;
}

.logo-subtitle {
  font-size: 0.8rem;
  color: #666;
  margin-top: -0.25rem;
}

.header-nav {
  display: flex;
  gap: 2rem;
}

.nav-link {
  text-decoration: none;
  color: #333;
  font-weight: 500;
  transition: color 0.2s ease;
}

.nav-link:hover {
  color: var(--bmi-blue);
}

.header-right {
  display: flex;
  gap: 1rem;
}

.btn {
  padding: 0.5rem 1.5rem;
  border-radius: 8px;
  text-decoration: none;
  font-weight: 500;
  transition: all 0.2s ease;
  border: 2px solid transparent;
}

.btn-outline {
  color: var(--bmi-blue);
  border-color: var(--bmi-blue);
}

.btn-outline:hover {
  background: var(--bmi-blue);
  color: white;
}

.btn-primary {
  background: linear-gradient(135deg, var(--bmi-blue), var(--bmi-purple));
  color: white;
}

.btn-primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
}

@media (max-width: 768px) {
  .container {
    padding: 1rem;
  }
  
  .header-nav {
    display: none;
  }
  
  .logo-text {
    font-size: 1.25rem;
  }
}
</style>