<template>
  <div class="courses-view">
    <h1>我的课程</h1>
    <div class="courses-grid">
      <div class="course-card" v-for="course in courses" :key="course.id">
        <div class="course-header">
          <h3>{{ course.name }}</h3>
          <span class="progress">{{ course.progress }}%</span>
        </div>
        <p>{{ course.description }}</p>
        <div class="course-actions">
          <el-button type="primary" @click="continueCourse(course.id)">继续学习</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const courses = ref([
  { id: 1, name: '数学基础', description: '代数与几何', progress: 75 },
  { id: 2, name: '英语阅读', description: '提升阅读理解', progress: 60 },
  { id: 3, name: '科学探索', description: '物理化学基础', progress: 40 }
])

const continueCourse = (courseId: number) => {
  console.log('继续学习课程:', courseId)
}
</script>

<style scoped>
.courses-view {
  padding: 1.5rem;
}

.courses-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
  margin-top: 1.5rem;
}

.course-card {
  padding: 1.5rem;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  background: white;
}

.course-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.progress {
  color: #667eea;
  font-weight: bold;
}
</style>