<template>
  <div class="resource-grid">
    <div class="grid-container">
      <div 
        v-for="resource in resources" 
        :key="resource.id" 
        class="resource-card"
        :class="{ 'resource-unavailable': resource.status !== 'available' }"
      >
        <div class="card-header">
          <div class="resource-type">
            <el-tag :type="getResourceTypeColor(resource.type)" size="small">
              {{ getResourceTypeName(resource.type) }}
            </el-tag>
          </div>
          <div class="card-actions">
            <el-dropdown>
              <el-button type="text" :icon="MoreFilled" />
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item @click="$emit('edit', resource)">
                    <el-icon><Edit /></el-icon>
                    编辑
                  </el-dropdown-item>
                  <el-dropdown-item @click="$emit('delete', resource.id)">
                    <el-icon><Delete /></el-icon>
                    删除
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
        
        <div class="card-content">
          <h4 class="resource-name">{{ resource.name }}</h4>
          <p class="resource-description">{{ resource.description }}</p>
          
          <div class="resource-details">
            <div class="detail-item">
              <el-icon><Location /></el-icon>
              <span>{{ resource.location }}</span>
            </div>
            <div class="detail-item">
              <el-icon><User /></el-icon>
              <span>{{ resource.contact }}</span>
            </div>
            <div class="detail-item">
              <el-icon><Box /></el-icon>
              <span>数量: {{ resource.quantity }}</span>
            </div>
          </div>
          
          <div class="resource-status">
            <el-tag 
              :type="resource.status === 'available' ? 'success' : 'warning'" 
              size="small"
            >
              {{ resource.status === 'available' ? '可用' : '使用中' }}
            </el-tag>
          </div>
          
          <div class="resource-tags" v-if="resource.tags?.length">
            <el-tag 
              v-for="tag in resource.tags" 
              :key="tag" 
              size="small" 
              type="info"
            >
              {{ tag }}
            </el-tag>
          </div>
        </div>
        
        <div class="card-footer">
          <div class="availability-indicator">
            <span class="indicator-label">可用时间:</span>
            <div class="time-slots">
              <span 
                v-for="(times, day) in resource.availability" 
                :key="day"
                class="time-slot"
                :title="`${getDayName(day)}: ${times.join(', ')}`"
              >
                {{ getDayAbbr(day) }}
              </span>
            </div>
          </div>
          
          <el-button 
            type="primary" 
            size="small"
            :disabled="resource.status !== 'available'"
            @click="requestResource(resource)"
          >
            申请使用
          </el-button>
        </div>
      </div>
    </div>
    
    <!-- 空状态 -->
    <el-empty 
      v-if="resources.length === 0" 
      description="暂无资源"
      :image-size="120"
    />
  </div>
</template>

<script setup lang="ts">
import { MoreFilled, Edit, Delete, Location, User, Box } from '@element-plus/icons-vue'
import type { ProjectResource } from '@/types'
import { ElMessage } from 'element-plus'

// Props
const props = defineProps<{
  resources: ProjectResource[]
}>()

// Emits
const emit = defineEmits<{
  edit: [resource: ProjectResource]
  delete: [resourceId: string]
}>()

// 方法
const getResourceTypeColor = (type: string): string => {
  const colors = {
    learning: 'success',
    tools: 'primary',
    human: 'warning',
    space: 'info'
  }
  return colors[type] || 'default'
}

const getResourceTypeName = (type: string): string => {
  const names = {
    learning: '学习材料',
    tools: '工具软件',
    human: '人力资源',
    space: '物理空间'
  }
  return names[type] || type
}

const getDayName = (day: string): string => {
  const names = {
    monday: '周一',
    tuesday: '周二',
    wednesday: '周三',
    thursday: '周四',
    friday: '周五',
    saturday: '周六',
    sunday: '周日'
  }
  return names[day] || day
}

const getDayAbbr = (day: string): string => {
  const abbrs = {
    monday: '一',
    tuesday: '二',
    wednesday: '三',
    thursday: '四',
    friday: '五',
    saturday: '六',
    sunday: '日'
  }
  return abbrs[day] || day
}

const requestResource = (resource: ProjectResource) => {
  ElMessage.success(`已申请使用资源: ${resource.name}`)
  // 这里可以添加实际的资源申请逻辑
}
</script>

<style scoped>
.resource-grid {
  width: 100%;
}

.grid-container {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

.resource-card {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 12px;
  padding: 20px;
  transition: all 0.3s ease;
  cursor: pointer;
}

.resource-card:hover {
  border-color: #409eff;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.1);
}

.resource-unavailable {
  opacity: 0.7;
  background: #f5f7fa;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.resource-type {
  flex: 1;
}

.card-actions {
  margin-left: 12px;
}

.card-content {
  margin-bottom: 16px;
}

.resource-name {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
  line-height: 1.4;
}

.resource-description {
  margin: 0 0 16px 0;
  font-size: 14px;
  color: #666;
  line-height: 1.5;
}

.resource-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 16px;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #666;
}

.detail-item .el-icon {
  font-size: 14px;
  color: #909399;
}

.resource-status {
  margin-bottom: 12px;
}

.resource-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
  margin-top: 16px;
}

.availability-indicator {
  flex: 1;
  margin-right: 12px;
}

.indicator-label {
  font-size: 12px;
  color: #666;
  margin-right: 8px;
}

.time-slots {
  display: inline-flex;
  gap: 4px;
}

.time-slot {
  display: inline-block;
  width: 20px;
  height: 20px;
  line-height: 20px;
  text-align: center;
  font-size: 11px;
  background: #e4e7ed;
  color: #666;
  border-radius: 4px;
  cursor: help;
}

.time-slot:hover {
  background: #409eff;
  color: white;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .grid-container {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .resource-card {
    padding: 16px;
  }
  
  .card-footer {
    flex-direction: column;
    gap: 12px;
    align-items: stretch;
  }
  
  .availability-indicator {
    margin-right: 0;
    text-align: center;
  }
}
</style>