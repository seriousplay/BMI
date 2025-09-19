<template>
  <div class="knowledge-graph" ref="graphContainer">
    <svg 
      :width="width" 
      :height="height"
      class="graph-svg"
    >
      <!-- 渲染边 -->
      <g class="edges">
        <line
          v-for="edge in edges"
          :key="`${edge.source}-${edge.target}`"
          :x1="getNodePosition(edge.source).x"
          :y1="getNodePosition(edge.source).y"
          :x2="getNodePosition(edge.target).x"
          :y2="getNodePosition(edge.target).y"
          stroke="rgba(255, 255, 255, 0.3)"
          stroke-width="2"
          class="edge-line"
        />
      </g>
      
      <!-- 渲染节点 -->
      <g class="nodes">
        <g
          v-for="node in nodes"
          :key="node.id"
          :transform="`translate(${getNodePosition(node.id).x}, ${getNodePosition(node.id).y})`"
          class="node-group"
          @click="onNodeClick(node)"
        >
          <circle
            :r="getNodeRadius(node)"
            :fill="getNodeColor(node.type)"
            stroke="white"
            stroke-width="2"
            class="node-circle"
          />
          <text
            :dy="5"
            text-anchor="middle"
            fill="white"
            font-size="12"
            font-weight="500"
            class="node-label"
          >
            {{ truncateLabel(node.label) }}
          </text>
        </g>
      </g>
    </svg>
    
    <!-- 节点详情弹窗 -->
    <div 
      v-if="selectedNode" 
      class="node-tooltip"
      :style="tooltipStyle"
    >
      <div class="tooltip-content">
        <h4>{{ selectedNode.label }}</h4>
        <p v-if="selectedNode.description">{{ selectedNode.description }}</p>
        <div class="node-meta">
          <span class="node-type">{{ selectedNode.type }}</span>
          <span class="node-level">级别: {{ selectedNode.level }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'

interface Node {
  id: string
  label: string
  type: string
  level: number
  description?: string
}

interface Edge {
  source: string
  target: string
  relationship: string
}

interface Props {
  nodes: Node[]
  edges: Edge[]
  width: number
  height: number
}

interface Emits {
  (e: 'nodeClick', node: Node): void
}

const props = withDefaults(defineProps<Props>(), {
  width: 600,
  height: 400
})

const emit = defineEmits<Emits>()

const selectedNode = ref<Node | null>(null)
const tooltipPosition = ref({ x: 0, y: 0 })

// 计算节点位置（简单的圆形布局）
const getNodePosition = (nodeId: string) => {
  const nodeIndex = props.nodes.findIndex(n => n.id === nodeId)
  if (nodeIndex === -1) return { x: 0, y: 0 }
  
  const totalNodes = props.nodes.length
  if (totalNodes === 1) {
    return { x: props.width / 2, y: props.height / 2 }
  }
  
  const angle = (2 * Math.PI * nodeIndex) / totalNodes
  const radius = Math.min(props.width, props.height) * 0.3
  const centerX = props.width / 2
  const centerY = props.height / 2
  
  return {
    x: centerX + radius * Math.cos(angle),
    y: centerY + radius * Math.sin(angle)
  }
}

// 根据节点级别计算半径
const getNodeRadius = (node: Node) => {
  return 20 + node.level * 5
}

// 根据节点类型获取颜色
const getNodeColor = (type: string) => {
  const colors: Record<string, string> = {
    'concept': '#4caf50',
    'formula': '#2196f3', 
    'theorem': '#ff9800',
    'example': '#9c27b0',
    'default': '#607d8b'
  }
  return colors[type] || colors.default
}

// 截断过长的标签
const truncateLabel = (label: string, maxLength = 8) => {
  return label.length > maxLength ? label.substring(0, maxLength) + '...' : label
}

// 处理节点点击
const onNodeClick = (node: Node) => {
  selectedNode.value = selectedNode.value?.id === node.id ? null : node
  emit('nodeClick', node)
}

// 计算提示框样式
const tooltipStyle = computed(() => {
  if (!selectedNode.value) return {}
  
  const nodePos = getNodePosition(selectedNode.value.id)
  return {
    left: Math.min(nodePos.x + 30, props.width - 200) + 'px',
    top: Math.max(nodePos.y - 50, 10) + 'px'
  }
})
</script>

<style scoped>
.knowledge-graph {
  position: relative;
  width: 100%;
  height: 100%;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  overflow: hidden;
}

.graph-svg {
  width: 100%;
  height: 100%;
  cursor: grab;
}

.node-group {
  cursor: pointer;
  transition: all 0.3s ease;
}

.node-group:hover .node-circle {
  stroke-width: 3;
  filter: brightness(1.2);
}

.node-circle {
  transition: all 0.3s ease;
}

.node-label {
  pointer-events: none;
  user-select: none;
}

.edge-line {
  transition: all 0.3s ease;
}

.node-tooltip {
  position: absolute;
  background: rgba(0, 0, 0, 0.9);
  color: white;
  padding: 1rem;
  border-radius: 8px;
  max-width: 200px;
  z-index: 1000;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
  animation: fadeIn 0.3s ease;
}

.tooltip-content h4 {
  margin: 0 0 0.5rem 0;
  font-size: 1rem;
  color: white;
}

.tooltip-content p {
  margin: 0 0 0.5rem 0;
  font-size: 0.9rem;
  color: rgba(255, 255, 255, 0.8);
  line-height: 1.4;
}

.node-meta {
  display: flex;
  gap: 0.5rem;
  font-size: 0.8rem;
}

.node-type {
  background: rgba(76, 175, 80, 0.3);
  color: #4caf50;
  padding: 0.2rem 0.5rem;
  border-radius: 12px;
}

.node-level {
  background: rgba(33, 150, 243, 0.3);
  color: #2196f3;
  padding: 0.2rem 0.5rem;
  border-radius: 12px;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 响应式调整 */
@media (max-width: 768px) {
  .node-tooltip {
    max-width: 150px;
    padding: 0.8rem;
  }
  
  .tooltip-content h4 {
    font-size: 0.9rem;
  }
  
  .tooltip-content p {
    font-size: 0.8rem;
  }
}
</style>