<template>
  <div class="admin-page-header">
    <div class="header-main">
      <div class="header-left">
        <!-- 返回按钮 -->
        <el-button 
          v-if="showBackButton"
          type="text" 
          @click="goBack"
          class="back-button"
        >
          <el-icon><ArrowLeft /></el-icon>
          返回{{ backText }}
        </el-button>
        
        <!-- 页面标题和描述 -->
        <div class="title-section">
          <h1>{{ title }}</h1>
          <p v-if="description">{{ description }}</p>
        </div>
      </div>
      
      <!-- 页面操作按钮 -->
      <div class="header-actions">
        <slot name="actions" />
      </div>
    </div>
    
    <!-- 额外内容插槽 -->
    <div v-if="$slots.extra" class="header-extra">
      <slot name="extra" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowLeft } from '@element-plus/icons-vue'

interface Props {
  title: string
  description?: string
  showBackButton?: boolean
  backTo?: string
  backText?: string
}

const props = withDefaults(defineProps<Props>(), {
  showBackButton: true,
  backTo: '/admin',
  backText: '管理中心'
})

const router = useRouter()
const route = useRoute()

const goBack = () => {
  if (props.backTo) {
    router.push(props.backTo)
  } else {
    router.back()
  }
}
</script>

<style scoped>
.admin-page-header {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.header-main {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
}

.header-left {
  display: flex;
  flex-direction: column;
  gap: 12px;
  flex: 1;
}

.back-button {
  align-self: flex-start;
  padding: 8px 12px;
  color: #666;
  font-size: 14px;
  transition: all 0.3s ease;
}

.back-button:hover {
  color: var(--el-color-primary);
  background: var(--el-color-primary-light-9);
}

.back-button .el-icon {
  margin-right: 4px;
}

.title-section h1 {
  margin: 0 0 8px 0;
  font-size: 24px;
  font-weight: 600;
  color: #2c3e50;
}

.title-section p {
  margin: 0;
  color: #7f8c8d;
  font-size: 14px;
  line-height: 1.5;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}

.header-extra {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #e8ecf0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .admin-page-header {
    padding: 16px;
    margin-bottom: 16px;
  }
  
  .header-main {
    flex-direction: column;
    align-items: stretch;
    gap: 16px;
  }
  
  .title-section h1 {
    font-size: 20px;
  }
  
  .header-actions {
    justify-content: flex-end;
  }
}
</style>