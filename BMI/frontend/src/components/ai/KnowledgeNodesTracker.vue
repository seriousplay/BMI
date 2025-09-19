<template>
  <div class="knowledge-tracker">
    <!-- Neural Network Background Animation -->
    <div class="neural-background">
      <div class="neural-node" v-for="(node, index) in backgroundNodes" :key="`bg-${index}`" 
           :style="{ left: node.x + '%', top: node.y + '%', animationDelay: node.delay + 's' }">
        <div class="node-pulse"></div>
      </div>
      <svg class="neural-connections" viewBox="0 0 100 100">
        <path v-for="(connection, index) in neuralConnections" :key="`conn-${index}`"
              :d="connection.path" 
              :class="['connection-line', { active: connection.active }]"
              :style="{ animationDelay: connection.delay + 's' }" />
      </svg>
    </div>
    
    <div class="tracker-header">
      <h3>
        <el-icon><Star /></el-icon>
        知识节点
      </h3>
      <div class="mastery-score">
        进度: {{ overallProgress }}%
      </div>
    </div>

    <div class="knowledge-nodes">
      <transition-group name="node" tag="div" class="nodes-list">
        <div
          v-for="node in knowledgeNodes"
          :key="node.id"
          class="knowledge-node"
          :class="[
            `mastery-${node.masteryLevel}`,
            { 'active': node.isActive, 'just-learned': node.justLearned }
          ]"
        >
          <div class="node-header">
            <div class="node-icon">
              <el-icon>
                <component :is="getNodeIcon(node.type)" />
              </el-icon>
            </div>
            <div class="node-info">
              <div class="node-name">{{ node.name }}</div>
              <div class="node-subject">{{ node.subject }}</div>
            </div>
            <div class="mastery-indicator">
              <el-progress
                :percentage="node.masteryPercentage"
                :status="getMasteryStatus(node.masteryLevel)"
                :stroke-width="4"
                type="circle"
                :width="32"
              />
            </div>
          </div>

          <div class="node-details" v-if="node.isActive">
            <div class="learning-objectives">
              <h4>Learning Objectives:</h4>
              <ul>
                <li 
                  v-for="objective in node.objectives" 
                  :key="objective.id"
                  :class="{ 'completed': objective.completed }"
                >
                  <el-icon>
                    <Check v-if="objective.completed" />
                    <Loading v-else />
                  </el-icon>
                  {{ objective.text }}
                </li>
              </ul>
            </div>

            <div class="confidence-level">
              <span class="label">Confidence:</span>
              <el-rate
                v-model="node.confidenceLevel"
                :max="5"
                :colors="['#ff7875', '#ffc53d', '#52c41a']"
                show-score
                readonly
              />
            </div>
          </div>

          <div class="node-actions">
            <el-button 
              size="small" 
              type="text" 
              @click="toggleNodeDetails(node.id)"
            >
              {{ node.isActive ? 'Collapse' : 'Details' }}
            </el-button>
          </div>
        </div>
      </transition-group>
    </div>

    <!-- Learning Analytics -->
    <div class="learning-analytics" v-if="showAnalytics">
      <div class="analytics-header">
        <h4>Learning Analytics</h4>
      </div>
      <div class="analytics-content">
        <div class="stat-row">
          <span class="stat-label">Concepts Explored:</span>
          <span class="stat-value">{{ conceptsExplored }}</span>
        </div>
        <div class="stat-row">
          <span class="stat-label">Mastery Rate:</span>
          <span class="stat-value">{{ masteryRate }}%</span>
        </div>
        <div class="stat-row">
          <span class="stat-label">Learning Velocity:</span>
          <span class="stat-value">{{ learningVelocity }} nodes/session</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { Star, Check, Loading, Cpu, MagicStick, Document, Trophy } from '@element-plus/icons-vue'

interface LearningObjective {
  id: string
  text: string
  completed: boolean
}

interface KnowledgeNode {
  id: string
  name: string
  subject: string
  type: 'concept' | 'skill' | 'theorem' | 'application'
  masteryLevel: 'learning' | 'practicing' | 'mastered'
  masteryPercentage: number
  confidenceLevel: number
  isActive: boolean
  justLearned: boolean
  objectives: LearningObjective[]
  timestamp: Date
}

const props = defineProps<{
  showAnalytics?: boolean
}>()

const knowledgeNodes = ref<KnowledgeNode[]>([])

// 神经网络背景动画数据
const backgroundNodes = ref<Array<{x: number, y: number, delay: number}>>([])
const neuralConnections = ref<Array<{path: string, active: boolean, delay: number}>>([])

// 计算属性
const overallProgress = computed(() => {
  if (knowledgeNodes.value.length === 0) return 0
  const totalMastery = knowledgeNodes.value.reduce((sum, node) => sum + node.masteryPercentage, 0)
  return Math.round(totalMastery / knowledgeNodes.value.length)
})

const conceptsExplored = computed(() => knowledgeNodes.value.length)

const masteryRate = computed(() => {
  const masteredNodes = knowledgeNodes.value.filter(node => node.masteryLevel === 'mastered')
  return knowledgeNodes.value.length > 0 ? Math.round((masteredNodes.length / knowledgeNodes.value.length) * 100) : 0
})

const learningVelocity = computed(() => {
  const recentNodes = knowledgeNodes.value.filter(node => {
    const hourAgo = new Date(Date.now() - 60 * 60 * 1000)
    return node.timestamp > hourAgo
  })
  return recentNodes.length
})

// 方法
const getNodeIcon = (type: string) => {
  switch (type) {
    case 'concept': return Document
    case 'skill': return MagicStick
    case 'theorem': return Cpu
    case 'application': return Trophy
    default: return Document
  }
}

const getMasteryStatus = (level: string) => {
  switch (level) {
    case 'learning': return ''
    case 'practicing': return 'warning'
    case 'mastered': return 'success'
    default: return ''
  }
}

const toggleNodeDetails = (nodeId: string) => {
  const node = knowledgeNodes.value.find(n => n.id === nodeId)
  if (node) {
    node.isActive = !node.isActive
  }
}

// 外部接口方法
const addKnowledgeNode = (nodeData: Omit<KnowledgeNode, 'id' | 'timestamp' | 'isActive' | 'justLearned'>) => {
  const newNode: KnowledgeNode = {
    ...nodeData,
    id: `node-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
    timestamp: new Date(),
    isActive: false,
    justLearned: true
  }
  
  knowledgeNodes.value.unshift(newNode)
  
  // 移除justLearned标记
  setTimeout(() => {
    newNode.justLearned = false
  }, 3000)
  
  return newNode.id
}

const updateNodeMastery = (nodeId: string, masteryData: { masteryLevel?: string, masteryPercentage?: number, confidenceLevel?: number }) => {
  const node = knowledgeNodes.value.find(n => n.id === nodeId)
  if (node) {
    if (masteryData.masteryLevel) node.masteryLevel = masteryData.masteryLevel as any
    if (masteryData.masteryPercentage !== undefined) node.masteryPercentage = masteryData.masteryPercentage
    if (masteryData.confidenceLevel !== undefined) node.confidenceLevel = masteryData.confidenceLevel
  }
}

const completeObjective = (nodeId: string, objectiveId: string) => {
  const node = knowledgeNodes.value.find(n => n.id === nodeId)
  if (node) {
    const objective = node.objectives.find(o => o.id === objectiveId)
    if (objective) {
      objective.completed = true
    }
  }
}

// 暴露方法给父组件
defineExpose({
  addKnowledgeNode,
  updateNodeMastery,
  completeObjective
})

// 初始化一些示例数据
const initializeDemo = () => {
  addKnowledgeNode({
    name: '二次函数',
    subject: '数学',
    type: 'concept',
    masteryLevel: 'practicing',
    masteryPercentage: 75,
    confidenceLevel: 4,
    objectives: [
      { id: 'obj1', text: '理解二次函数的定义', completed: true },
      { id: 'obj2', text: '掌握一般形式 y=ax²+bx+c', completed: true },
      { id: 'obj3', text: '分析图像特征', completed: false },
      { id: 'obj4', text: '应用到实际问题', completed: false }
    ]
  })
  
  addKnowledgeNode({
    name: '抛物线性质',
    subject: '数学', 
    type: 'theorem',
    masteryLevel: 'learning',
    masteryPercentage: 45,
    confidenceLevel: 3,
    objectives: [
      { id: 'obj1', text: '理解开口方向', completed: true },
      { id: 'obj2', text: '找出对称轴', completed: false },
      { id: 'obj3', text: '确定顶点坐标', completed: false }
    ]
  })
}

// 初始化神经网络背景动画
const initializeNeuralBackground = () => {
  // 生成背景节点
  const nodeCount = 15
  const nodes = []
  for (let i = 0; i < nodeCount; i++) {
    nodes.push({
      x: Math.random() * 90 + 5, // 5% - 95%
      y: Math.random() * 90 + 5, // 5% - 95%
      delay: Math.random() * 4    // 0 - 4s delay
    })
  }
  backgroundNodes.value = nodes
  
  // 生成连接线
  const connections = []
  for (let i = 0; i < nodes.length; i++) {
    for (let j = i + 1; j < nodes.length; j++) {
      const distance = Math.sqrt(
        Math.pow(nodes[i].x - nodes[j].x, 2) + 
        Math.pow(nodes[i].y - nodes[j].y, 2)
      )
      
      // 只连接距离较近的节点
      if (distance < 25) {
        connections.push({
          path: `M${nodes[i].x},${nodes[i].y} L${nodes[j].x},${nodes[j].y}`,
          active: Math.random() > 0.3,
          delay: Math.random() * 6
        })
      }
    }
  }
  neuralConnections.value = connections
  
  // 定期激活连接
  setInterval(() => {
    neuralConnections.value.forEach(conn => {
      if (Math.random() > 0.8) {
        conn.active = !conn.active
      }
    })
  }, 2000)
}

// 组件挂载时初始化演示数据和动画
import { onMounted } from 'vue'
onMounted(() => {
  initializeNeuralBackground()
  setTimeout(initializeDemo, 1000)
})
</script>

<style scoped>
.knowledge-tracker {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  padding: 20px;
  border: 1px solid rgba(102, 126, 234, 0.1);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  max-height: 80vh;
  overflow-y: auto;
}

.tracker-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 2px solid #f0f2f5;
}

.tracker-header h3 {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0;
  color: #1f2937;
  font-size: 1.2rem;
  font-weight: 600;
}

.mastery-score {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  padding: 6px 12px;
  border-radius: 12px;
  font-size: 0.9rem;
  font-weight: 500;
}

.knowledge-nodes {
  max-height: 400px;
  overflow-y: auto;
}

.knowledge-node {
  border: 2px solid #e5e7eb;
  border-radius: 12px;
  margin-bottom: 12px;
  transition: all 0.3s ease;
  background: white;
}

.knowledge-node.just-learned {
  border-color: #10b981;
  background: linear-gradient(135deg, #ecfdf5, #f0fdf4);
  animation: glow 2s ease-out;
}

.knowledge-node.active {
  border-color: #667eea;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15);
}

.knowledge-node.mastery-learning {
  border-left: 4px solid #fbbf24;
}

.knowledge-node.mastery-practicing {
  border-left: 4px solid #3b82f6;
}

.knowledge-node.mastery-mastered {
  border-left: 4px solid #10b981;
}

.node-header {
  display: flex;
  align-items: center;
  padding: 15px;
  gap: 12px;
}

.node-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1.2rem;
}

.node-info {
  flex: 1;
}

.node-name {
  font-weight: 600;
  color: #1f2937;
  font-size: 1rem;
  margin-bottom: 4px;
}

.node-subject {
  color: #6b7280;
  font-size: 0.85rem;
}

.mastery-indicator {
  min-width: 40px;
}

.node-details {
  padding: 0 15px 15px 15px;
  border-top: 1px solid #f3f4f6;
  background: #fafbfc;
}

.learning-objectives {
  margin-bottom: 15px;
}

.learning-objectives h4 {
  margin: 10px 0 8px 0;
  color: #374151;
  font-size: 0.9rem;
}

.learning-objectives ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.learning-objectives li {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 4px 0;
  font-size: 0.85rem;
  color: #6b7280;
}

.learning-objectives li.completed {
  color: #10b981;
}

.confidence-level {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 0.85rem;
  color: #6b7280;
}

.node-actions {
  padding: 8px 15px;
  border-top: 1px solid #f3f4f6;
  background: #fafbfc;
}

.learning-analytics {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 2px solid #f0f2f5;
}

.analytics-header h4 {
  margin: 0 0 15px 0;
  color: #374151;
  font-size: 1rem;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  font-size: 0.9rem;
}

.stat-label {
  color: #6b7280;
}

.stat-value {
  color: #1f2937;
  font-weight: 500;
}

/* 动画 */
@keyframes glow {
  0% { box-shadow: 0 0 5px rgba(16, 185, 129, 0.5); }
  50% { box-shadow: 0 0 20px rgba(16, 185, 129, 0.8); }
  100% { box-shadow: 0 0 5px rgba(16, 185, 129, 0.5); }
}

.node-enter-active, .node-leave-active {
  transition: all 0.3s ease;
}

.node-enter-from {
  opacity: 0;
  transform: translateX(30px);
}

.node-leave-to {
  opacity: 0;
  transform: translateX(-30px);
}

/* 滚动条样式 */
.knowledge-nodes::-webkit-scrollbar {
  width: 6px;
}

.knowledge-nodes::-webkit-scrollbar-track {
  background: #f1f5f9;
  border-radius: 3px;
}

.knowledge-nodes::-webkit-scrollbar-thumb {
  background: linear-gradient(135deg, #667eea, #764ba2);
  border-radius: 3px;
}

/* 神经网络背景动画 */
.neural-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  opacity: 0.15;
  z-index: 0;
}

.neural-node {
  position: absolute;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea, #764ba2);
  animation: neuralPulse 3s infinite;
  transform: translate(-50%, -50%);
}

.node-pulse {
  position: absolute;
  top: -4px;
  left: -4px;
  right: -4px;
  bottom: -4px;
  border: 2px solid rgba(102, 126, 234, 0.3);
  border-radius: 50%;
  animation: pulseExpand 3s infinite;
}

.neural-connections {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.connection-line {
  fill: none;
  stroke: rgba(102, 126, 234, 0.3);
  stroke-width: 1;
  stroke-dasharray: 4 4;
  animation: neuralFlow 4s linear infinite;
  opacity: 0.5;
  transition: opacity 0.3s ease;
}

.connection-line.active {
  stroke: rgba(16, 185, 129, 0.6);
  opacity: 0.8;
  stroke-width: 1.5;
  animation: neuralFlowActive 2s linear infinite;
}

/* 动画关键帧 */
@keyframes neuralPulse {
  0%, 100% { 
    transform: translate(-50%, -50%) scale(1);
    opacity: 0.8;
  }
  50% { 
    transform: translate(-50%, -50%) scale(1.2);
    opacity: 1;
  }
}

@keyframes pulseExpand {
  0% { 
    transform: scale(0.8);
    opacity: 0.8;
  }
  50% { 
    transform: scale(1.5);
    opacity: 0.4;
  }
  100% { 
    transform: scale(2);
    opacity: 0;
  }
}

@keyframes neuralFlow {
  0% { stroke-dashoffset: 0; }
  100% { stroke-dashoffset: 16; }
}

@keyframes neuralFlowActive {
  0% { 
    stroke-dashoffset: 0;
    stroke: rgba(16, 185, 129, 0.6);
  }
  50% { 
    stroke-dashoffset: 8;
    stroke: rgba(102, 126, 234, 0.8);
  }
  100% { 
    stroke-dashoffset: 16;
    stroke: rgba(16, 185, 129, 0.6);
  }
}

/* 确保内容层在背景之上 */
.tracker-header,
.knowledge-nodes,
.learning-analytics {
  position: relative;
  z-index: 10;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(5px);
  border-radius: 8px;
  margin-bottom: 10px;
  padding: 15px;
}

.tracker-header {
  margin-bottom: 10px;
  padding-bottom: 15px;
  border-bottom: 2px solid rgba(240, 242, 245, 0.8);
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.98), rgba(250, 251, 252, 0.95));
}
</style>