<template>
  <div class="assignments-view">
    <h1>My Assignments</h1>
    <div class="assignments-list">
      <div class="assignment-card" v-for="assignment in assignments" :key="assignment.id">
        <h3>{{ assignment.title }}</h3>
        <p>{{ assignment.description }}</p>
        <div class="assignment-meta">
          <span class="due-date">Due: {{ assignment.dueDate }}</span>
          <span class="status" :class="assignment.status">{{ assignment.statusText }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const assignments = ref([
  { id: 1, title: 'Math Exercise', description: 'Complete Chapter 5 exercises', dueDate: '2023-12-20', status: 'pending', statusText: 'Pending' },
  { id: 2, title: 'English Reading', description: 'Read and write report', dueDate: '2023-12-22', status: 'in-progress', statusText: 'In Progress' },
  { id: 3, title: 'Science Lab', description: 'Lab experiment report', dueDate: '2023-12-18', status: 'completed', statusText: 'Completed' }
])
</script>

<style scoped>
.assignments-view {
  padding: 1.5rem;
}

.assignments-list {
  margin-top: 1.5rem;
}

.assignment-card {
  padding: 1.5rem;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  background: white;
  margin-bottom: 1rem;
}

.assignment-meta {
  display: flex;
  justify-content: space-between;
  margin-top: 1rem;
}

.status.pending { color: #f39c12; }
.status.in-progress { color: #3498db; }
.status.completed { color: #27ae60; }
</style>