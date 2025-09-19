#!/bin/bash

# 创建简单的Vue组件模板
create_component() {
    local file_path="$1"
    local component_name="$2"
    local title="$3"
    
    cat > "$file_path" << COMPONENT_EOF
<template>
  <div class="${component_name,,}-view">
    <h1>$title</h1>
    <p>此页面正在开发中...</p>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'

onMounted(() => {
  console.log('$component_name view mounted')
})
</script>

<style scoped>
.${component_name,,}-view {
  padding: 1.5rem;
  min-height: 400px;
}

h1 {
  color: #333;
  margin-bottom: 1rem;
}
</style>
COMPONENT_EOF
}

# 创建学生页面
create_component "src/views/student/AssignmentsView.vue" "Assignments" "我的作业"
create_component "src/views/student/AchievementsView.vue" "Achievements" "我的成就"
create_component "src/views/student/CourseDetailView.vue" "CourseDetail" "课程详情"
create_component "src/views/student/ProgressView.vue" "Progress" "学习进度"

# 创建家长页面
create_component "src/views/parent/DashboardView.vue" "ParentDashboard" "家长仪表板"
create_component "src/views/parent/ChildrenView.vue" "Children" "孩子管理"
create_component "src/views/parent/CalendarView.vue" "Calendar" "学习日历"
create_component "src/views/parent/CommunicationView.vue" "Communication" "家校沟通"
create_component "src/views/parent/ReportsView.vue" "Reports" "学习报告"

echo "所有缺失的组件文件已创建完成"
