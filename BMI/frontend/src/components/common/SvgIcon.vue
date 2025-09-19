<template>
  <span class="svg-icon" :class="`icon-${name}`">
    <!-- For now, using text placeholders. In production, replace with actual SVG icons -->
    <span v-if="name === 'google'" class="icon-text">G</span>
    <span v-else-if="name === 'microsoft'" class="icon-text">M</span>
    <span v-else class="icon-text">{{ name.charAt(0).toUpperCase() }}</span>
  </span>
</template>

<script setup lang="ts">
interface Props {
  name: string
}

defineProps<Props>()
</script>

<style scoped>
.svg-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 1.2em;
  height: 1.2em;
}

.icon-text {
  font-weight: bold;
  font-size: 0.9em;
}

.icon-google .icon-text {
  color: #4285f4;
}

.icon-microsoft .icon-text {
  color: #0078d4;
}
</style>