<template>
  <div class="subject-integration-step">
    <!-- 进度指示器 -->
    <div class="integration-progress">
      <el-steps :active="currentSubStep" align-center>
        <el-step title="选择学科" description="选择参与项目的学科"/>
        <el-step title="配置整合" description="设置学科角色和整合程度"/>
        <el-step title="建立连接" description="设计知识连接和协作活动"/>
        <el-step title="预览效果" description="查看整合方案预览"/>
      </el-steps>
    </div>

    <!-- 分步式内容区域 -->
    <div class="step-container">
      <!-- 步骤1: 学科选择 -->
      <div v-if="currentSubStep === 0" class="sub-step-content">
        <div class="section">
          <h4 class="section-title">
            📚 选择参与项目的学科
            <el-tooltip content="选择2-4个学科进行跨学科整合" placement="top">
              <el-icon><QuestionFilled /></el-icon>
            </el-tooltip>
          </h4>
          
          <div class="subjects-grid">
            <div 
              v-for="subject in availableSubjects" 
              :key="subject.id"
              class="subject-card"
              :class="{ 
                selected: isSubjectSelected(subject.id),
                primary: selectedSubjects.find(s => s.id === subject.id)?.role === 'primary'
              }"
              @click="toggleSubject(subject)"
            >
              <div class="subject-icon">{{ subject.icon }}</div>
              <div class="subject-info">
                <div class="subject-name">{{ subject.name }}</div>
                <div class="subject-concepts">
                  <el-tag 
                    v-for="concept in subject.concepts.slice(0, 2)" 
                    :key="concept"
                    size="small"
                    type="info"
                  >
                    {{ concept }}
                  </el-tag>
                </div>
              </div>
              
              <!-- 选中状态显示 -->
              <div v-if="isSubjectSelected(subject.id)" class="subject-status">
                <el-select 
                  v-model="selectedSubjects.find(s => s.id === subject.id)!.role"
                  @change="updateSubjectRole(subject.id, $event)"
                  size="small"
                  @click.stop
                >
                  <el-option label="主学科" value="primary" />
                  <el-option label="支撑学科" value="supporting" />
                  <el-option label="拓展学科" value="extension" />
                </el-select>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 选择提示和导航 -->
        <div class="step-navigation">
          <div class="selection-summary">
            <span class="summary-text">已选择 {{ selectedSubjects.length }} 个学科</span>
            <el-button 
              v-if="selectedSubjects.length >= 2" 
              type="primary" 
              @click="nextSubStep"
            >
              下一步：配置整合
              <el-icon><ArrowRight /></el-icon>
            </el-button>
          </div>
        </div>
      </div>

      <!-- 步骤2: 配置整合 -->
      <div v-else-if="currentSubStep === 1" class="sub-step-content">
        <div class="section">
          <h4 class="section-title">⚙️ 配置学科角色和整合程度</h4>
          
          <!-- 学科角色配置 -->
          <div class="subject-roles-config">
            <h5>学科角色配置</h5>
            <div class="selected-subjects-list">
              <div 
                v-for="subject in selectedSubjects" 
                :key="subject.id"
                class="subject-role-item"
              >
                <div class="subject-info">
                  <span class="subject-icon">{{ subject.icon }}</span>
                  <span class="subject-name">{{ subject.name }}</span>
                </div>
                <el-select 
                  v-model="subject.role"
                  @change="updateSubjectRole(subject.id, $event)"
                  size="default"
                  style="width: 120px"
                >
                  <el-option label="主学科" value="primary" />
                  <el-option label="支撑学科" value="supporting" />
                  <el-option label="拓展学科" value="extension" />
                </el-select>
              </div>
            </div>
          </div>
        </div>

        <div class="section">
          <h4 class="section-title">整合程度设置</h4>
          <div class="integration-levels">
            <div 
              v-for="level in integrationLevels" 
              :key="level.value"
              class="level-option"
              :class="{ active: selectedIntegrationLevel === level.value }"
              @click="selectedIntegrationLevel = level.value"
            >
              <div class="level-header">
                <div class="level-icon">{{ level.icon }}</div>
                <div class="level-info">
                  <div class="level-name">{{ level.name }}</div>
                  <div class="level-desc">{{ level.description }}</div>
                </div>
              </div>
              
              <div class="level-features">
                <el-tag 
                  v-for="feature in level.features" 
                  :key="feature"
                  size="small"
                  effect="plain"
                >
                  {{ feature }}
                </el-tag>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 导航按钮 -->
        <div class="step-navigation">
          <el-button @click="prevSubStep">
            <el-icon><ArrowLeft /></el-icon>
            上一步
          </el-button>
          <el-button 
            type="primary" 
            @click="nextSubStep"
            :disabled="!selectedSubjects.some(s => s.role === 'primary')"
          >
            下一步：建立连接
            <el-icon><ArrowRight /></el-icon>
          </el-button>
        </div>
      </div>

      <!-- 步骤3: 建立连接 -->
      <div v-else-if="currentSubStep === 2" class="sub-step-content">
        <!-- 知识连接图谱 -->
        <div class="section">
          <h4 class="section-title">
            🔗 设计学科间的知识连接
            <el-button 
              @click="generateConnections"
              type="primary"
              size="small"
              :loading="generatingConnections"
            >
              <el-icon><MagicStick /></el-icon>
              智能生成
            </el-button>
          </h4>
          
          <div class="connections-canvas">
            <div class="knowledge-nodes">
              <div 
                v-for="connection in knowledgeConnections" 
                :key="connection.id"
                class="connection-item"
              >
                <div class="connection-line">
                  <div class="from-concept">
                    <el-tag size="small" :color="getSubjectColor(connection.fromSubject)">
                      {{ connection.fromConcept }}
                    </el-tag>
                  </div>
                  
                  <div class="connection-arrow">
                    <div class="arrow-line"></div>
                    <div class="connection-type">{{ getConnectionTypeLabel(connection.type) }}</div>
                    <div class="connection-strength">
                      <el-rate 
                        v-model="connection.strength" 
                        :max="5" 
                        size="small"
                        @change="updateConnection(connection)"
                      />
                    </div>
                  </div>
                  
                  <div class="to-concept">
                    <el-tag size="small" :color="getSubjectColor(connection.toSubject)">
                      {{ connection.toConcept }}
                    </el-tag>
                  </div>
                </div>
                
                <!-- 连接示例 -->
                <div v-if="connection.examples.length > 0" class="connection-examples">
                  <div class="examples-label">实例:</div>
                  <div class="examples-list">
                    <span v-for="(example, index) in connection.examples" :key="example">
                      {{ example }}
                      <span v-if="index < connection.examples.length - 1">、</span>
                    </span>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 添加新连接 -->
            <el-button 
              @click="showConnectionDialog = true"
              type="primary" 
              :icon="Plus"
              class="add-connection-btn"
              block
              dashed
            >
              添加知识连接
            </el-button>
          </div>
        </div>

        <!-- 协作活动设计 -->
        <div class="section">
          <h4 class="section-title">🤝 设计协作活动</h4>
          <div class="collaborative-activities">
            <div 
              v-for="(activity, index) in collaborativeActivities" 
              :key="activity.id"
              class="activity-card"
            >
              <div class="activity-header">
                <div class="activity-type">
                  <el-tag :type="getActivityTypeColor(activity.type)">
                    {{ getActivityTypeLabel(activity.type) }}
                  </el-tag>
                </div>
                <el-button 
                  @click="removeActivity(index)"
                  type="danger"
                  link
                  size="small"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
              </div>
              
              <div class="activity-content">
                <el-input 
                  v-model="activity.title"
                  placeholder="活动标题"
                  class="activity-title"
                />
                
                <el-input 
                  v-model="activity.description"
                  type="textarea"
                  :rows="2"
                  placeholder="活动描述"
                />
                
                <div class="activity-meta">
                  <div class="meta-item">
                    <label>参与学科:</label>
                    <el-select 
                      v-model="activity.involvedSubjects"
                      multiple
                      collapse-tags
                      collapse-tags-tooltip
                      placeholder="选择学科"
                      style="width: 150px"
                    >
                      <el-option 
                        v-for="subject in selectedSubjects"
                        :key="subject.id"
                        :label="subject.name"
                        :value="subject.id"
                      />
                    </el-select>
                  </div>
                  
                  <div class="meta-item">
                    <label>时长:</label>
                    <el-input-number 
                      v-model="activity.duration"
                      :min="15"
                      :max="180"
                      :step="15"
                      size="small"
                      controls-position="right"
                      style="width: 100px"
                    />
                    <span>分钟</span>
                  </div>
                </div>
                
                <div class="activity-deliverables">
                  <label>预期成果:</label>
                  <el-select 
                    v-model="activity.deliverables"
                    multiple
                    filterable
                    allow-create
                    placeholder="添加预期成果"
                    style="width: 100%"
                  >
                    <el-option 
                      v-for="deliverable in commonDeliverables"
                      :key="deliverable"
                      :label="deliverable"
                      :value="deliverable"
                    />
                  </el-select>
                </div>
              </div>
            </div>
            
            <!-- 添加活动按钮 -->
            <el-button 
              @click="addCollaborativeActivity"
              type="primary" 
              :icon="Plus"
              class="add-activity-btn"
              block
              dashed
            >
              添加协作活动
            </el-button>
          </div>
        </div>

        <!-- 导航按钮 -->
        <div class="step-navigation">
          <el-button @click="prevSubStep">
            <el-icon><ArrowLeft /></el-icon>
            上一步
          </el-button>
          <el-button 
            type="primary" 
            @click="nextSubStep"
            :disabled="knowledgeConnections.length === 0 || collaborativeActivities.length === 0"
          >
            下一步：预览效果
            <el-icon><ArrowRight /></el-icon>
          </el-button>
        </div>
      </div>

      <!-- 步骤4: 预览效果 -->
      <div v-else-if="currentSubStep === 3" class="sub-step-content">
        <!-- 整合效果预览 -->
        <div class="section">
          <h4 class="section-title">📊 整合方案预览</h4>
          <div class="integration-preview">
            <div class="preview-metrics">
              <div class="metric-item">
                <div class="metric-label">学科覆盖度</div>
                <el-progress 
                  :percentage="subjectCoverage" 
                  :color="getMetricColor(subjectCoverage)"
                />
              </div>
              
              <div class="metric-item">
                <div class="metric-label">连接强度</div>
                <el-progress 
                  :percentage="connectionStrength" 
                  :color="getMetricColor(connectionStrength)"
                />
              </div>
              
              <div class="metric-item">
                <div class="metric-label">协作程度</div>
                <el-progress 
                  :percentage="collaborationLevel" 
                  :color="getMetricColor(collaborationLevel)"
                />
              </div>
            </div>
            
            <div class="preview-summary">
              <h6>整合特点</h6>
              <div class="integration-tags">
                <el-tag 
                  v-for="characteristic in integrationCharacteristics"
                  :key="characteristic"
                  type="success"
                  effect="light"
                >
                  {{ characteristic }}
                </el-tag>
              </div>
            </div>
          </div>
        </div>

        <!-- 导航按钮 -->
        <div class="step-navigation">
          <el-button @click="prevSubStep">
            <el-icon><ArrowLeft /></el-icon>
            上一步
          </el-button>
          <el-button 
            type="primary" 
            @click="completeIntegration"
          >
            完成配置
            <el-icon><Check /></el-icon>
          </el-button>
        </div>
      </div>
    </div>

    <!-- 整体进度显示（底部显示当前配置状态） -->
    <div class="integration-summary" v-if="selectedSubjects.length > 0">
      <el-alert
        :title="getProgressSummary()"
        type="info"
        :closable="false"
        show-icon
      >
        <template #default>
          <div class="progress-details">
            <span>学科: {{ selectedSubjects.map(s => s.name).join('、') }}</span>
            <span v-if="selectedIntegrationLevel">整合度: {{ integrationLevels.find(l => l.value === selectedIntegrationLevel)?.name }}</span>
            <span>连接: {{ knowledgeConnections.length }}个</span>
            <span>活动: {{ collaborativeActivities.length }}个</span>
          </div>
        </template>
      </el-alert>
    </div>

    <!-- 添加知识连接对话框 -->
    <el-dialog 
      v-model="showConnectionDialog"
      title="添加知识连接"
      width="600px"
    >
      <el-form :model="newConnection" label-width="120px">
        <el-form-item label="起始概念">
          <el-select 
            v-model="newConnection.fromSubject"
            placeholder="选择学科"
            style="width: 120px; margin-right: 8px"
            @change="newConnection.fromConcept = ''"
          >
            <el-option 
              v-for="subject in selectedSubjects"
              :key="subject.id"
              :label="subject.name"
              :value="subject.id"
            />
          </el-select>
          <el-select 
            v-model="newConnection.fromConcept"
            placeholder="选择概念"
            style="flex: 1"
            filterable
            allow-create
          >
            <el-option 
              v-for="concept in getSubjectConcepts(newConnection.fromSubject)"
              :key="concept"
              :label="concept"
              :value="concept"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="连接类型">
          <el-select v-model="newConnection.type" style="width: 100%">
            <el-option label="因果关系" value="causal" />
            <el-option label="类比关系" value="analogical" />
            <el-option label="顺序关系" value="sequential" />
            <el-option label="分类关系" value="categorical" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="目标概念">
          <el-select 
            v-model="newConnection.toSubject"
            placeholder="选择学科"
            style="width: 120px; margin-right: 8px"
            @change="newConnection.toConcept = ''"
          >
            <el-option 
              v-for="subject in selectedSubjects"
              :key="subject.id"
              :label="subject.name"
              :value="subject.id"
            />
          </el-select>
          <el-select 
            v-model="newConnection.toConcept"
            placeholder="选择概念"
            style="flex: 1"
            filterable
            allow-create
          >
            <el-option 
              v-for="concept in getSubjectConcepts(newConnection.toSubject)"
              :key="concept"
              :label="concept"
              :value="concept"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="连接强度">
          <el-rate v-model="newConnection.strength" :max="5" />
        </el-form-item>
        
        <el-form-item label="实际例子">
          <el-input 
            v-model="newConnection.exampleText"
            type="textarea"
            :rows="2"
            placeholder="提供具体的例子来说明这个连接..."
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showConnectionDialog = false">取消</el-button>
        <el-button type="primary" @click="addConnection">添加连接</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, watch } from 'vue'
import { QuestionFilled, Delete, Plus, MagicStick, ArrowLeft, ArrowRight, Check } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import type { SubjectIntegration, Subject, KnowledgeConnection, Activity } from '@/types'
import { pblAIService } from '@/services/pblAIService'

// Props和Emits
const modelValue = defineModel<SubjectIntegration[]>()
const props = defineProps<{
  objectives?: any[]
}>()

const emit = defineEmits<{
  validate: [valid: boolean]
}>()

// 响应式数据
const currentSubStep = ref(0)  // 当前子步骤
const selectedSubjects = ref<(Subject & { role: 'primary' | 'supporting' | 'extension' })[]>([])
const selectedIntegrationLevel = ref<'surface' | 'moderate' | 'deep'>('moderate')
const knowledgeConnections = ref<(KnowledgeConnection & { fromSubject: string; toSubject: string })[]>([])
const collaborativeActivities = ref<(Activity & { involvedSubjects: string[] })[]>([])
const showConnectionDialog = ref(false)
const generatingConnections = ref(false)

// 可选学科
const availableSubjects: Subject[] = [
  {
    id: 'math',
    name: '数学',
    code: 'MATH',
    concepts: ['代数运算', '几何图形', '统计分析', '概率计算', '函数关系'],
    skills: ['逻辑推理', '问题解决', '数据分析'],
    icon: '📐'
  },
  {
    id: 'science',
    name: '科学',
    code: 'SCI',
    concepts: ['物质性质', '能量转换', '生态系统', '化学反应', '生物多样性'],
    skills: ['观察实验', '科学推理', '假设验证'],
    icon: '🔬'
  },
  {
    id: 'language',
    name: '语文',
    code: 'LANG',
    concepts: ['文学鉴赏', '语言表达', '阅读理解', '写作技巧', '传统文化'],
    skills: ['批判思维', '创意表达', '信息筛选'],
    icon: '📚'
  },
  {
    id: 'social',
    name: '社会',
    code: 'SOC',
    concepts: ['历史发展', '地理环境', '社会制度', '文化传承', '公民责任'],
    skills: ['历史分析', '地理思维', '公民素养'],
    icon: '🌍'
  },
  {
    id: 'art',
    name: '艺术',
    code: 'ART',
    concepts: ['美学欣赏', '创作技法', '文化内涵', '情感表达', '视觉设计'],
    skills: ['审美能力', '创新思维', '表现技巧'],
    icon: '🎨'
  },
  {
    id: 'tech',
    name: '技术',
    code: 'TECH',
    concepts: ['工程设计', '数字技术', '创新思维', '工具使用', '系统思考'],
    skills: ['技术运用', '设计思维', '问题解决'],
    icon: '💻'
  }
]

// 整合程度选项
const integrationLevels = [
  {
    value: 'surface',
    name: '表层整合',
    description: '学科间存在主题联系',
    icon: '🌊',
    features: ['共同主题', '并行教学', '概念关联']
  },
  {
    value: 'moderate',
    name: '中度整合',
    description: '学科间有方法和技能共享',
    icon: '🌉',
    features: ['技能迁移', '方法共享', '协作活动', '交叉评估']
  },
  {
    value: 'deep',
    name: '深度整合',
    description: '学科间形成有机统一',
    icon: '🌀',
    features: ['概念融合', '综合探究', '整体评价', '真实情境']
  }
]

// 常见交付成果
const commonDeliverables = [
  '研究报告', '展示演讲', '创意作品', '数据分析', '解决方案', 
  '模型制作', '艺术创作', '技术产品', '社会调研', '反思日志'
]

// 新连接表单
const newConnection = reactive({
  fromSubject: '',
  fromConcept: '',
  type: 'conceptual' as const,
  toSubject: '',
  toConcept: '',
  strength: 3,
  exampleText: ''
})

// 计算属性
const isValid = computed(() => {
  return selectedSubjects.value.length >= 2 &&
         selectedSubjects.value.some(s => s.role === 'primary') &&
         knowledgeConnections.value.length > 0 &&
         collaborativeActivities.value.length > 0
})

const subjectCoverage = computed(() => {
  return Math.round((selectedSubjects.value.length / availableSubjects.length) * 100)
})

const connectionStrength = computed(() => {
  if (knowledgeConnections.value.length === 0) return 0
  const avgStrength = knowledgeConnections.value.reduce((sum, conn) => sum + conn.strength, 0) / knowledgeConnections.value.length
  return Math.round((avgStrength / 5) * 100)
})

const collaborationLevel = computed(() => {
  const totalActivities = collaborativeActivities.value.length
  const crossSubjectActivities = collaborativeActivities.value.filter(a => a.involvedSubjects.length > 1).length
  return totalActivities > 0 ? Math.round((crossSubjectActivities / totalActivities) * 100) : 0
})

const integrationCharacteristics = computed(() => {
  const characteristics = []
  
  if (selectedSubjects.value.length >= 4) characteristics.push('多学科协作')
  if (selectedIntegrationLevel.value === 'deep') characteristics.push('深度融合')
  if (connectionStrength.value >= 80) characteristics.push('强连接')
  if (collaborationLevel.value >= 70) characteristics.push('高协作度')
  if (knowledgeConnections.value.length >= 5) characteristics.push('丰富关联')
  
  return characteristics.length > 0 ? characteristics : ['基础整合']
})

// 导航方法
const nextSubStep = () => {
  if (currentSubStep.value < 3) {
    currentSubStep.value++
  }
}

const prevSubStep = () => {
  if (currentSubStep.value > 0) {
    currentSubStep.value--
  }
}

const completeIntegration = () => {
  emit('validate', true)
  // 触发完成事件
}

const getProgressSummary = () => {
  const stepNames = ['选择学科', '配置整合', '建立连接', '预览效果']
  return `当前步骤：${stepNames[currentSubStep.value]} (${currentSubStep.value + 1}/4)`
}

// 方法
const isSubjectSelected = (subjectId: string) => {
  return selectedSubjects.value.some(s => s.id === subjectId)
}

const getSubjectRole = (subjectId: string) => {
  return selectedSubjects.value.find(s => s.id === subjectId)?.role || 'supporting'
}

const toggleSubject = (subject: Subject) => {
  const index = selectedSubjects.value.findIndex(s => s.id === subject.id)
  if (index > -1) {
    selectedSubjects.value.splice(index, 1)
  } else {
    const role = selectedSubjects.value.length === 0 ? 'primary' : 'supporting'
    selectedSubjects.value.push({ ...subject, role })
  }
  validateStep()
}

const updateSubjectRole = (subjectId: string, role: string) => {
  // 如果设置为主学科，先将其他所有主学科降为支撑学科
  if (role === 'primary') {
    selectedSubjects.value.forEach(s => {
      if (s.id !== subjectId && s.role === 'primary') {
        s.role = 'supporting'
      }
    })
  }
  
  // 确保目标学科存在并更新其角色
  const subject = selectedSubjects.value.find(s => s.id === subjectId)
  if (subject) {
    subject.role = role as 'primary' | 'supporting' | 'extension'
  }
  
  validateStep()
}

const getSubjectColor = (subjectId: string) => {
  const colors = {
    math: '#1890ff',
    science: '#52c41a', 
    language: '#722ed1',
    social: '#fa8c16',
    art: '#eb2f96',
    tech: '#13c2c2'
  }
  return colors[subjectId as keyof typeof colors] || '#666'
}

const getConnectionTypeLabel = (type: string) => {
  const labels = {
    causal: '因果',
    analogical: '类比',
    sequential: '顺序',
    categorical: '分类'
  }
  return labels[type as keyof typeof labels] || type
}

const getActivityTypeLabel = (type: string) => {
  const labels = {
    research: '研究探索',
    experiment: '实验验证',
    discussion: '讨论交流', 
    creation: '创作制作',
    presentation: '展示汇报',
    reflection: '反思总结'
  }
  return labels[type as keyof typeof labels] || type
}

const getActivityTypeColor = (type: string) => {
  const colors = {
    research: '',
    experiment: 'success',
    discussion: 'warning',
    creation: 'danger',
    presentation: 'info',
    reflection: ''
  }
  return colors[type as keyof typeof colors] || ''
}

const getMetricColor = (value: number) => {
  if (value >= 80) return '#67c23a'
  if (value >= 60) return '#e6a23c'
  return '#f56c6c'
}

const getSubjectConcepts = (subjectId: string) => {
  const subject = availableSubjects.find(s => s.id === subjectId)
  return subject?.concepts || []
}

const generateConnections = async () => {
  if (selectedSubjects.value.length < 2) return
  
  generatingConnections.value = true
  
  try {
    // 使用AI服务生成学科整合建议
    ElMessage.info('🤖 AI正在分析学科连接，生成整合方案...')
    
    const subjects = selectedSubjects.value.map(s => s.name)
    const theme = '项目制学习' // 这里可以从父组件传入实际的项目主题
    
    const suggestions = await pblAIService.suggestCrossCurricularConnections(subjects, theme)
    
    ElMessage.success(`🎉 AI已生成${suggestions.length}条学科整合建议`)
    
    // 基于AI建议生成连接
    const newConnections = suggestions.map((suggestion, index) => ({
      id: `conn-${Date.now()}-${index}`,
      fromConcept: subjects[0],
      fromSubject: selectedSubjects.value[0].id,
      toConcept: subjects[1] || subjects[0],
      toSubject: selectedSubjects.value[1]?.id || selectedSubjects.value[0].id,
      connectionType: 'thematic' as const,
      type: 'thematic' as const,
      strength: 4,
      description: suggestion,
      examples: [suggestion]
    }))
    
    knowledgeConnections.value.push(...newConnections)
    
  } catch (error) {
    console.error('生成学科连接失败:', error)
    ElMessage.error('AI服务暂时不可用，请稍后重试或手动设置连接')
  } finally {
    generatingConnections.value = false
  }
}

const addConnection = () => {
  if (!newConnection.fromConcept || !newConnection.toConcept) return
  
  const connection = {
    id: `conn-${Date.now()}`,
    fromConcept: newConnection.fromConcept,
    fromSubject: newConnection.fromSubject,
    toConcept: newConnection.toConcept,
    toSubject: newConnection.toSubject,
    connectionType: newConnection.type,
    type: newConnection.type,
    strength: newConnection.strength,
    examples: newConnection.exampleText ? [newConnection.exampleText] : []
  }
  
  knowledgeConnections.value.push(connection)
  resetNewConnection()
  showConnectionDialog.value = false
  validateStep()
}

const updateConnection = (connection: any) => {
  // 连接更新逻辑
  validateStep()
}

const resetNewConnection = () => {
  Object.assign(newConnection, {
    fromSubject: '',
    fromConcept: '',
    type: 'conceptual' as const,
    toSubject: '',
    toConcept: '',
    strength: 3,
    exampleText: ''
  })
}

const addCollaborativeActivity = () => {
  const activity = {
    id: `activity-${Date.now()}`,
    title: '',
    description: '',
    type: 'research' as const,
    format: 'group' as const,
    duration: 45,
    resources: [],
    instructions: [],
    deliverables: [],
    assessmentPoints: [],
    involvedSubjects: selectedSubjects.value.slice(0, 2).map(s => s.id)
  }
  
  collaborativeActivities.value.push(activity)
}

const removeActivity = (index: number) => {
  collaborativeActivities.value.splice(index, 1)
  validateStep()
}

const validateStep = () => {
  emit('validate', isValid.value)
}

// 监听变化
watch(() => [selectedSubjects.value, knowledgeConnections.value, collaborativeActivities.value], () => {
  // 更新模型值
  const integrations: SubjectIntegration[] = [{
    id: `integration-${Date.now()}`,
    subjects: selectedSubjects.value,
    integrationLevel: selectedIntegrationLevel.value,
    integrationType: 'thematic',
    knowledgeConnections: knowledgeConnections.value,
    collaborativeActivities: collaborativeActivities.value,
    sharedAssessments: []
  }]
  
  modelValue.value = integrations
  validateStep()
}, { deep: true })

watch(isValid, (valid) => {
  emit('validate', valid)
}, { immediate: true })
</script>

<style scoped>
.subject-integration-step {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;
}

.integration-progress {
  margin-bottom: 32px;
  padding: 24px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.step-container {
  min-height: 600px;
}

.sub-step-content {
  background: white;
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  min-height: 500px;
}

.step-navigation {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 32px;
  margin-top: 32px;
  border-top: 1px solid #f0f0f0;
}

.selection-summary {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.summary-text {
  font-size: 14px;
  color: #666;
  font-weight: 500;
}

.integration-summary {
  margin-top: 24px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
}

.progress-details {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  font-size: 13px;
  color: #666;
}

.progress-details span {
  padding: 4px 8px;
  background: white;
  border-radius: 6px;
  border: 1px solid #e8e8e8;
}

.section {
  margin-bottom: 32px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.subjects-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.subject-card {
  padding: 16px;
  border: 2px solid #f0f0f0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.subject-card:hover {
  border-color: var(--el-color-primary);
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(102, 126, 234, 0.15);
}

.subject-card.selected {
  border-color: var(--el-color-primary);
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05), rgba(118, 75, 162, 0.05));
}

.subject-card.primary {
  border-color: var(--el-color-primary);
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1), rgba(118, 75, 162, 0.1));
}

.subject-icon {
  font-size: 32px;
  text-align: center;
  margin-bottom: 8px;
}

.subject-info {
  text-align: center;
}

.subject-name {
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.subject-concepts {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  justify-content: center;
}

.subject-status {
  position: absolute;
  top: 8px;
  right: 8px;
}

.integration-levels {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.level-option {
  padding: 20px;
  border: 2px solid #f0f0f0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.level-option:hover {
  border-color: var(--el-color-primary);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.1);
}

.level-option.active {
  border-color: var(--el-color-primary);
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05), rgba(118, 75, 162, 0.05));
}

.level-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.level-icon {
  font-size: 24px;
}

.level-info {
  flex: 1;
}

.level-name {
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.level-desc {
  color: #666;
  font-size: 14px;
}

.level-features {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.connections-canvas {
  max-height: 400px;
  overflow-y: auto;
  padding-right: 8px;
}

.knowledge-nodes {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 16px;
}

.connection-item {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
  border: 1px solid #e8e8e8;
}

.connection-line {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.connection-arrow {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  position: relative;
}

.arrow-line {
  width: 100%;
  height: 2px;
  background: linear-gradient(to right, var(--el-color-primary), rgba(102, 126, 234, 0.3));
  border-radius: 1px;
}

.arrow-line::after {
  content: '';
  position: absolute;
  right: -4px;
  top: 50%;
  transform: translateY(-50%);
  width: 0;
  height: 0;
  border-left: 8px solid var(--el-color-primary);
  border-top: 4px solid transparent;
  border-bottom: 4px solid transparent;
}

.connection-type {
  font-size: 12px;
  color: #666;
  background: white;
  padding: 2px 8px;
  border-radius: 4px;
  border: 1px solid #e8e8e8;
}

.connection-strength {
  margin-top: 4px;
}

.connection-examples {
  padding-top: 12px;
  border-top: 1px solid #e8e8e8;
}

.examples-label {
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.examples-list {
  font-size: 13px;
  color: #333;
  line-height: 1.4;
}

.add-connection-btn,
.add-activity-btn {
  height: 50px;
  border: 2px dashed #d9d9d9;
  background: transparent;
  color: #666;
  font-weight: 500;
}

.add-connection-btn:hover,
.add-activity-btn:hover {
  border-color: var(--el-color-primary);
  color: var(--el-color-primary);
}

.collaborative-activities {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.activity-card {
  padding: 20px;
  border: 1px solid #e8e8e8;
  border-radius: 12px;
  background: #fafafa;
}

.activity-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.activity-content {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.activity-title {
  font-weight: 600;
}

.activity-meta {
  display: flex;
  gap: 16px;
  align-items: center;
  flex-wrap: wrap;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.meta-item label {
  font-size: 14px;
  color: #666;
  white-space: nowrap;
}

.activity-deliverables {
  display: flex;
  align-items: center;
  gap: 8px;
}

.activity-deliverables label {
  font-size: 14px;
  color: #666;
  white-space: nowrap;
}

.integration-preview {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.preview-metrics {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 20px;
}

.metric-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.metric-label {
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.preview-summary h6 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 600;
  color: #333;
}

.integration-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.subject-roles-config h5 {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin: 0 0 16px 0;
}

.selected-subjects-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.subject-role-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 12px;
  border: 1px solid #e8e8e8;
}

.subject-role-item .subject-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.subject-role-item .subject-icon {
  font-size: 20px;
}

.subject-role-item .subject-name {
  font-weight: 500;
  color: #333;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .subject-integration-step {
    padding: 16px;
  }
  
  .sub-step-content {
    padding: 24px;
  }
  
  .subjects-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }
}

@media (max-width: 768px) {
  .subject-integration-step {
    padding: 12px;
  }
  
  .integration-progress {
    padding: 16px;
    margin-bottom: 20px;
  }
  
  .sub-step-content {
    padding: 20px;
    min-height: 400px;
  }
  
  .step-navigation {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .selection-summary {
    flex-direction: column;
    gap: 12px;
  }
  
  .subjects-grid {
    grid-template-columns: 1fr;
  }
  
  .connection-line {
    flex-direction: column;
    gap: 8px;
  }
  
  .activity-meta {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .progress-details {
    flex-direction: column;
    gap: 8px;
  }
  
  .selected-subjects-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  
  .subject-role-item {
    flex-direction: column;
    gap: 8px;
    align-items: flex-start;
  }
}
</style>