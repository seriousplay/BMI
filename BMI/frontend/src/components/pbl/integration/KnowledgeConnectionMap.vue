<template>
  <div class="knowledge-connection-map" ref="mapContainer">
    <div class="map-controls">
      <el-button-group size="small">
        <el-button @click="addNode" :icon="Plus">添加节点</el-button>
        <el-button @click="toggleEditMode" :type="editMode ? 'primary' : 'default'">
          {{ editMode ? '退出编辑' : '编辑模式' }}
        </el-button>
        <el-button @click="autoLayout" :icon="Refresh">自动布局</el-button>
        <el-button @click="resetView" :icon="View">重置视图</el-button>
      </el-button-group>
    </div>
    
    <div class="map-canvas" :id="canvasId"></div>
    
    <div class="map-legend">
      <div class="legend-title">图例</div>
      <div class="legend-items">
        <div 
          v-for="subject in subjects"
          :key="subject.id"
          class="legend-item"
        >
          <div 
            class="legend-color"
            :style="{ backgroundColor: subject.color }"
          ></div>
          <span>{{ subject.name }}</span>
        </div>
      </div>
    </div>
    
    <!-- 连接编辑对话框 -->
    <el-dialog
      v-model="showConnectionDialog"
      title="编辑知识连接"
      width="500px"
    >
      <el-form :model="connectionForm" label-width="80px">
        <el-form-item label="连接类型">
          <el-select v-model="connectionForm.type">
            <el-option label="因果关系" value="causal" />
            <el-option label="包含关系" value="containment" />
            <el-option label="对比关系" value="comparison" />
            <el-option label="应用关系" value="application" />
            <el-option label="相似关系" value="similarity" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="连接强度">
          <el-slider
            v-model="connectionForm.strength"
            :min="1"
            :max="10"
            :step="1"
            show-stops
            show-tooltip
          />
        </el-form-item>
        
        <el-form-item label="描述">
          <el-input
            v-model="connectionForm.description"
            type="textarea"
            :rows="3"
            placeholder="描述这个知识连接的具体关系..."
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showConnectionDialog = false">取消</el-button>
        <el-button type="primary" @click="saveConnection">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, watch } from 'vue'
import { Plus, Refresh, View } from '@element-plus/icons-vue'
import * as d3 from 'd3'

// Props
const props = defineProps<{
  subjects: any[]
  connections: any[]
}>()

// Emits
const emit = defineEmits<{
  'connection-created': [connection: any]
  'connection-removed': [connectionId: string]
}>()

// 响应式数据
const mapContainer = ref()
const canvasId = ref(`map-canvas-${Date.now()}`)
const editMode = ref(false)
const showConnectionDialog = ref(false)
const connectionForm = ref({
  type: 'causal',
  strength: 5,
  description: '',
  source: null,
  target: null
})

// D3图表相关
let svg: any = null
let simulation: any = null
let nodes: any[] = []
let links: any[] = []

// 方法
const initializeMap = () => {
  const container = d3.select(`#${canvasId.value}`)
  const width = 800
  const height = 400
  
  // 清除现有内容
  container.selectAll('*').remove()
  
  // 创建SVG
  svg = container
    .append('svg')
    .attr('width', width)
    .attr('height', height)
    .style('background', '#fafafa')
    .style('border-radius', '8px')
  
  // 添加缩放和拖拽行为
  const zoom = d3.zoom()
    .scaleExtent([0.5, 5])
    .on('zoom', (event) => {
      svg.select('g').attr('transform', event.transform)
    })
  
  svg.call(zoom)
  
  // 创建主容器组
  const g = svg.append('g')
  
  // 创建箭头标记
  svg.append('defs').selectAll('marker')
    .data(['end'])
    .enter().append('marker')
    .attr('id', d => d)
    .attr('viewBox', '0 -5 10 10')
    .attr('refX', 15)
    .attr('refY', -1.5)
    .attr('markerWidth', 6)
    .attr('markerHeight', 6)
    .attr('orient', 'auto')
    .append('path')
    .attr('d', 'M0,-5L10,0L0,5')
    .attr('fill', '#666')
  
  // 初始化节点和连接
  updateMapData()
  
  // 创建力导向布局
  simulation = d3.forceSimulation(nodes)
    .force('link', d3.forceLink(links).id((d: any) => d.id).distance(100))
    .force('charge', d3.forceManyBody().strength(-300))
    .force('center', d3.forceCenter(width / 2, height / 2))
    .force('collision', d3.forceCollide().radius(30))
  
  // 渲染图形
  renderMap()
}

const updateMapData = () => {
  // 根据选中学科创建节点
  nodes = props.subjects.map(subject => ({
    id: subject.id,
    name: subject.name,
    color: subject.color,
    role: subject.role,
    x: Math.random() * 400 + 200,
    y: Math.random() * 200 + 100
  }))
  
  // 根据连接创建边
  links = props.connections.map(conn => ({
    id: conn.id,
    source: conn.source,
    target: conn.target,
    type: conn.type,
    strength: conn.strength,
    description: conn.description
  }))
}

const renderMap = () => {
  if (!svg) return
  
  const g = svg.select('g')
  
  // 渲染连接线
  const link = g.selectAll('.link')
    .data(links, (d: any) => d.id)
  
  link.exit().remove()
  
  const linkEnter = link.enter()
    .append('line')
    .attr('class', 'link')
    .attr('stroke', '#999')
    .attr('stroke-opacity', 0.6)
    .attr('stroke-width', (d: any) => Math.sqrt(d.strength))
    .attr('marker-end', 'url(#end)')
  
  if (editMode.value) {
    linkEnter
      .style('cursor', 'pointer')
      .on('click', (event: any, d: any) => {
        event.stopPropagation()
        editConnection(d)
      })
      .on('dblclick', (event: any, d: any) => {
        event.stopPropagation()
        removeConnection(d.id)
      })
  }
  
  // 渲染节点
  const node = g.selectAll('.node')
    .data(nodes, (d: any) => d.id)
  
  node.exit().remove()
  
  const nodeEnter = node.enter()
    .append('g')
    .attr('class', 'node')
  
  // 添加节点圆圈
  nodeEnter.append('circle')
    .attr('r', (d: any) => d.role === 'primary' ? 25 : d.role === 'supporting' ? 20 : 15)
    .attr('fill', (d: any) => d.color)
    .attr('stroke', '#fff')
    .attr('stroke-width', 3)
  
  // 添加节点文本
  nodeEnter.append('text')
    .attr('dy', '.35em')
    .attr('text-anchor', 'middle')
    .attr('fill', 'white')
    .attr('font-size', '12px')
    .attr('font-weight', 'bold')
    .text((d: any) => d.name)
  
  // 添加拖拽行为
  const drag = d3.drag()
    .on('start', dragstarted)
    .on('drag', dragged)
    .on('end', dragended)
  
  nodeEnter.call(drag)
  
  // 添加双击创建连接的行为
  if (editMode.value) {
    nodeEnter
      .style('cursor', 'pointer')
      .on('click', (event: any, d: any) => {
        event.stopPropagation()
        handleNodeClick(d)
      })
  }
  
  // 更新仿真
  simulation.nodes(nodes)
  simulation.force('link').links(links)
  simulation.alpha(1).restart()
  
  simulation.on('tick', () => {
    g.selectAll('.link')
      .attr('x1', (d: any) => d.source.x)
      .attr('y1', (d: any) => d.source.y)
      .attr('x2', (d: any) => d.target.x)
      .attr('y2', (d: any) => d.target.y)
    
    g.selectAll('.node')
      .attr('transform', (d: any) => `translate(${d.x},${d.y})`)
  })
}

let selectedNode: any = null

const handleNodeClick = (node: any) => {
  if (!selectedNode) {
    // 选择第一个节点
    selectedNode = node
    d3.select(`#${canvasId.value}`).select(`[data-id="${node.id}"]`)
      .select('circle')
      .attr('stroke', '#ff6b6b')
      .attr('stroke-width', 4)
  } else if (selectedNode.id !== node.id) {
    // 选择第二个节点，创建连接
    createConnection(selectedNode, node)
    selectedNode = null
    // 重置所有节点样式
    resetNodeStyles()
  } else {
    // 取消选择
    selectedNode = null
    resetNodeStyles()
  }
}

const resetNodeStyles = () => {
  d3.select(`#${canvasId.value}`).selectAll('circle')
    .attr('stroke', '#fff')
    .attr('stroke-width', 3)
}

const createConnection = (source: any, target: any) => {
  connectionForm.value = {
    type: 'causal',
    strength: 5,
    description: '',
    source: source.id,
    target: target.id
  }
  showConnectionDialog.value = true
}

const saveConnection = () => {
  const newConnection = {
    id: Date.now().toString(),
    source: connectionForm.value.source,
    target: connectionForm.value.target,
    type: connectionForm.value.type,
    strength: connectionForm.value.strength,
    description: connectionForm.value.description
  }
  
  emit('connection-created', newConnection)
  showConnectionDialog.value = false
}

const editConnection = (connection: any) => {
  connectionForm.value = { ...connection }
  showConnectionDialog.value = true
}

const removeConnection = (connectionId: string) => {
  emit('connection-removed', connectionId)
}

const dragstarted = (event: any, d: any) => {
  if (!event.active) simulation.alphaTarget(0.3).restart()
  d.fx = d.x
  d.fy = d.y
}

const dragged = (event: any, d: any) => {
  d.fx = event.x
  d.fy = event.y
}

const dragended = (event: any, d: any) => {
  if (!event.active) simulation.alphaTarget(0)
  d.fx = null
  d.fy = null
}

const addNode = () => {
  // 添加自定义知识节点
  console.log('添加节点')
}

const toggleEditMode = () => {
  editMode.value = !editMode.value
  selectedNode = null
  resetNodeStyles()
  renderMap()
}

const autoLayout = () => {
  simulation.alpha(1).restart()
}

const resetView = () => {
  svg.transition().duration(750).call(
    d3.zoom().transform,
    d3.zoomIdentity
  )
}

// 监听数据变化
watch(() => [props.subjects, props.connections], () => {
  updateMapData()
  if (svg) {
    renderMap()
  }
}, { deep: true })

// 生命周期
onMounted(() => {
  nextTick(() => {
    initializeMap()
  })
})
</script>

<style scoped>
.knowledge-connection-map {
  position: relative;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.map-controls {
  padding: 16px;
  background: white;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.map-canvas {
  flex: 1;
  position: relative;
  overflow: hidden;
}

.map-legend {
  position: absolute;
  top: 60px;
  right: 16px;
  background: rgba(255, 255, 255, 0.95);
  padding: 12px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  min-width: 120px;
}

.legend-title {
  font-size: 12px;
  font-weight: 600;
  color: #666;
  margin-bottom: 8px;
}

.legend-items {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 2px;
}

/* D3样式 */
.knowledge-connection-map :deep(.link) {
  transition: stroke-width 0.3s ease;
}

.knowledge-connection-map :deep(.link:hover) {
  stroke: #409eff !important;
  stroke-width: 3px !important;
}

.knowledge-connection-map :deep(.node) {
  transition: all 0.3s ease;
}

.knowledge-connection-map :deep(.node:hover) {
  transform: scale(1.1);
}

.knowledge-connection-map :deep(.node text) {
  pointer-events: none;
  user-select: none;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .map-controls {
    padding: 12px;
  }
  
  .map-legend {
    right: 8px;
    top: 50px;
  }
  
  .legend-item {
    font-size: 11px;
  }
}
</style>