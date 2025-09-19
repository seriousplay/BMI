<template>
  <div class="avatar-component" :class="[sizeClass, shapeClass]" :style="{ width: size, height: size }">
    <img
      v-if="src && !imageError"
      :src="src"
      :alt="alt"
      @error="handleImageError"
      class="avatar-image"
    />
    <div v-else class="avatar-placeholder">
      <el-icon class="avatar-icon" :class="iconSizeClass">
        <User />
      </el-icon>
      <span v-if="showInitials && initials" class="avatar-initials">{{ initials }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { User } from '@element-plus/icons-vue'

interface Props {
  src?: string
  alt?: string
  size?: string | number
  shape?: 'circle' | 'square'
  showInitials?: boolean
  name?: string
}

const props = withDefaults(defineProps<Props>(), {
  src: '',
  alt: '头像',
  size: '40px',
  shape: 'circle',
  showInitials: false,
  name: ''
})

const imageError = ref(false)

const handleImageError = () => {
  imageError.value = true
}

const sizeClass = computed(() => {
  const sizeNum = typeof props.size === 'string' ? parseInt(props.size) : props.size
  if (sizeNum <= 32) return 'avatar-small'
  if (sizeNum <= 48) return 'avatar-medium'
  return 'avatar-large'
})

const shapeClass = computed(() => {
  return props.shape === 'circle' ? 'avatar-circle' : 'avatar-square'
})

const iconSizeClass = computed(() => {
  const sizeNum = typeof props.size === 'string' ? parseInt(props.size) : props.size
  if (sizeNum <= 32) return 'icon-small'
  if (sizeNum <= 48) return 'icon-medium'
  return 'icon-large'
})

const initials = computed(() => {
  if (!props.name) return ''
  const names = props.name.split(' ')
  if (names.length >= 2) {
    return (names[0][0] + names[1][0]).toUpperCase()
  }
  return props.name.slice(0, 2).toUpperCase()
})
</script>

<style scoped>
.avatar-component {
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  position: relative;
  flex-shrink: 0;
}

.avatar-circle {
  border-radius: 50%;
}

.avatar-square {
  border-radius: 8px;
}

.avatar-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 600;
}

.avatar-initials {
  font-size: 0.8em;
}

/* 尺寸相关的样式 */
.avatar-small {
  min-width: 24px;
  min-height: 24px;
}

.avatar-medium {
  min-width: 32px;
  min-height: 32px;
}

.avatar-large {
  min-width: 48px;
  min-height: 48px;
}

.icon-small {
  font-size: 14px;
}

.icon-medium {
  font-size: 18px;
}

.icon-large {
  font-size: 24px;
}

/* 悬停效果 */
.avatar-component:hover {
  transform: scale(1.05);
  transition: transform 0.2s ease;
}
</style>