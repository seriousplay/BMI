<template>
  <div class="course-catalog-view">
    <div class="container">
      <h1>课程目录</h1>
      <div class="catalog-grid">
        <div class="course-card" v-for="course in courses" :key="course.id">
          <h3>{{ course.title }}</h3>
          <p>{{ course.description }}</p>
          <el-button type="primary" @click="viewCourse(course.id)">查看详情</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

interface Course {
  id: number
  title: string
  description: string
}

const courses = ref<Course[]>([
  { id: 1, title: '数学基础', description: '中学数学核心概念与应用' },
  { id: 2, title: '英语阅读', description: '提升英语阅读理解能力' },
  { id: 3, title: '科学探索', description: '物理、化学、生物综合学习' }
])

const viewCourse = (courseId: number) => {
  console.log('查看课程:', courseId)
}

onMounted(() => {
  console.log('Course catalog view mounted')
})
</script>

<style scoped>
.course-catalog-view {
  min-height: 100vh;
  padding: 2rem;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
}

h1 {
  text-align: center;
  margin-bottom: 2rem;
}

.catalog-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.course-card {
  padding: 1.5rem;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  background: white;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.course-card h3 {
  margin-bottom: 1rem;
  color: #333;
}

.course-card p {
  color: #666;
  margin-bottom: 1rem;
}
</style>