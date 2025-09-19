<template>
  <div class="template-editor">
    <el-dialog
      v-model="visible"
      title="模板编辑"
      width="80%"
      :before-close="handleClose"
      destroy-on-close
    >
      <div v-if="editingTemplate" class="editor-content">
        <!-- 基础信息编辑 -->
        <el-card style="margin-bottom: 20px;">
          <template #header>
            <h4>基础信息</h4>
          </template>
          
          <el-form :model="editingTemplate" label-width="120px">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="项目标题">
                  <el-input 
                    v-model="editingTemplate.title" 
                    placeholder="输入项目标题"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="项目分类">
                  <el-select v-model="editingTemplate.category" placeholder="选择分类">
                    <el-option label="STEM项目" value="stem" />
                    <el-option label="人文社科" value="humanities" />
                    <el-option label="跨学科融合" value="interdisciplinary" />
                    <el-option label="社会实践" value="social-science" />
                    <el-option label="艺术创作" value="arts" />
                    <el-option label="环境科学" value="environmental" />
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>
            
            <el-row :gutter="20">
              <el-col :span="8">
                <el-form-item label="难度等级">
                  <el-select v-model="editingTemplate.difficulty" placeholder="选择难度">
                    <el-option label="入门" value="beginner" />
                    <el-option label="中级" value="intermediate" />
                    <el-option label="高级" value="advanced" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="项目周期">
                  <el-input-number 
                    v-model="editingTemplate.duration" 
                    :min="1" 
                    :max="52"
                    placeholder="周"
                  />
                  <span style="margin-left: 8px;">周</span>
                </el-form-item>
              </el-col>
              <el-col :span="8">
                <el-form-item label="适用年级">
                  <el-select v-model="editingTemplate.grades" multiple placeholder="选择年级">
                    <el-option 
                      v-for="grade in [6,7,8,9,10,11,12]" 
                      :key="grade"
                      :label="`${grade}年级`" 
                      :value="grade" 
                    />
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>
            
            <el-form-item label="项目描述">
              <el-input 
                v-model="editingTemplate.description"
                type="textarea"
                :rows="3"
                placeholder="输入项目描述"
              />
            </el-form-item>
            
            <el-form-item label="项目标签">
              <el-tag
                v-for="tag in editingTemplate.tags"
                :key="tag"
                closable
                @close="removeTag(tag)"
                style="margin-right: 8px; margin-bottom: 8px;"
              >
                {{ tag }}
              </el-tag>
              <el-input
                v-if="inputVisible"
                ref="inputRef"
                v-model="inputValue"
                size="small"
                style="width: 120px;"
                @keyup.enter="handleInputConfirm"
                @blur="handleInputConfirm"
              />
              <el-button 
                v-else 
                size="small" 
                @click="showInput"
              >
                + 添加标签
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <!-- 驱动问题编辑 -->
        <el-card style="margin-bottom: 20px;">
          <template #header>
            <h4>驱动问题</h4>
          </template>
          
          <el-input 
            v-model="editingTemplate.template.drivingQuestion"
            type="textarea"
            :rows="2"
            placeholder="输入驱动性问题"
          />
        </el-card>

        <!-- 学习目标编辑 -->
        <el-card style="margin-bottom: 20px;">
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <h4>学习目标</h4>
              <el-button type="primary" size="small" @click="addObjective">
                添加目标
              </el-button>
            </div>
          </template>
          
          <div v-if="editingTemplate.template.learningObjectives?.length === 0" class="empty-state">
            <p>暂无学习目标，点击上方按钮添加</p>
          </div>
          
          <div 
            v-for="(objective, index) in editingTemplate.template.learningObjectives" 
            :key="objective.id"
            class="objective-item"
          >
            <el-card>
              <template #header>
                <div style="display: flex; justify-content: space-between; align-items: center;">
                  <span>目标 {{ index + 1 }}</span>
                  <el-button 
                    type="danger" 
                    size="small" 
                    text 
                    @click="removeObjective(index)"
                  >
                    删除
                  </el-button>
                </div>
              </template>
              
              <el-form label-width="100px">
                <el-row :gutter="20">
                  <el-col :span="12">
                    <el-form-item label="目标类型">
                      <el-select v-model="objective.type" placeholder="选择类型">
                        <el-option label="知识" value="knowledge" />
                        <el-option label="技能" value="skill" />
                        <el-option label="能力" value="competency" />
                        <el-option label="态度" value="attitude" />
                      </el-select>
                    </el-form-item>
                  </el-col>
                  <el-col :span="12">
                    <el-form-item label="权重">
                      <el-input-number 
                        v-model="objective.weight" 
                        :min="0" 
                        :max="100"
                        placeholder="权重"
                      />
                      <span style="margin-left: 8px;">%</span>
                    </el-form-item>
                  </el-col>
                </el-row>
                
                <el-form-item label="目标描述">
                  <el-input 
                    v-model="objective.description"
                    type="textarea"
                    :rows="2"
                    placeholder="输入学习目标描述"
                  />
                </el-form-item>
              </el-form>
            </el-card>
          </div>
        </el-card>

        <!-- 项目阶段编辑 -->
        <el-card>
          <template #header>
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <h4>项目阶段</h4>
              <el-button type="primary" size="small" @click="addPhase">
                添加阶段
              </el-button>
            </div>
          </template>
          
          <div v-if="editingTemplate.template.phases?.length === 0" class="empty-state">
            <p>暂无项目阶段，点击上方按钮添加</p>
          </div>
          
          <div 
            v-for="(phase, index) in editingTemplate.template.phases" 
            :key="phase.id"
            class="phase-item"
          >
            <el-card>
              <template #header>
                <div style="display: flex; justify-content: space-between; align-items: center;">
                  <span>阶段 {{ index + 1 }}</span>
                  <el-button 
                    type="danger" 
                    size="small" 
                    text 
                    @click="removePhase(index)"
                  >
                    删除
                  </el-button>
                </div>
              </template>
              
              <el-form label-width="100px">
                <el-row :gutter="20">
                  <el-col :span="16">
                    <el-form-item label="阶段名称">
                      <el-input 
                        v-model="phase.name"
                        placeholder="输入阶段名称"
                      />
                    </el-form-item>
                  </el-col>
                  <el-col :span="8">
                    <el-form-item label="持续时间">
                      <el-input-number 
                        v-model="phase.duration" 
                        :min="1" 
                        placeholder="天数"
                      />
                      <span style="margin-left: 8px;">天</span>
                    </el-form-item>
                  </el-col>
                </el-row>
                
                <el-form-item label="阶段描述">
                  <el-input 
                    v-model="phase.description"
                    type="textarea"
                    :rows="2"
                    placeholder="输入阶段描述"
                  />
                </el-form-item>
              </el-form>
            </el-card>
          </div>
        </el-card>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="handleClose">取消</el-button>
          <el-button type="primary" @click="saveTemplate">保存模板</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import type { ProjectTemplate, LearningObjective, ProjectPhase } from '@/types'

// 组件事件
const emit = defineEmits<{
  'template-saved': [template: ProjectTemplate]
  'template-updated': [template: ProjectTemplate]
}>()

// 组件属性
const props = defineProps<{
  template?: ProjectTemplate
}>()

// 响应式数据
const visible = ref(false)
const editingTemplate = ref<ProjectTemplate>()
const inputVisible = ref(false)
const inputValue = ref('')
const inputRef = ref()

// 方法
const openEditor = (template: ProjectTemplate) => {
  // 深拷贝模板数据以避免直接修改原数据
  editingTemplate.value = JSON.parse(JSON.stringify(template))
  visible.value = true
}

const handleClose = () => {
  visible.value = false
  editingTemplate.value = undefined
}

const saveTemplate = () => {
  if (!editingTemplate.value) return
  
  // 验证必填字段
  if (!editingTemplate.value.title.trim()) {
    ElMessage.error('请输入项目标题')
    return
  }
  
  if (!editingTemplate.value.template.drivingQuestion?.trim()) {
    ElMessage.error('请输入驱动性问题')
    return
  }
  
  // 触发保存事件
  emit('template-updated', editingTemplate.value)
  ElMessage.success('模板保存成功')
  handleClose()
}

// 标签管理
const removeTag = (tag: string) => {
  if (!editingTemplate.value) return
  const index = editingTemplate.value.tags.indexOf(tag)
  if (index > -1) {
    editingTemplate.value.tags.splice(index, 1)
  }
}

const showInput = () => {
  inputVisible.value = true
  nextTick(() => {
    inputRef.value?.input?.focus()
  })
}

const handleInputConfirm = () => {
  if (!editingTemplate.value) return
  
  if (inputValue.value && !editingTemplate.value.tags.includes(inputValue.value)) {
    editingTemplate.value.tags.push(inputValue.value)
  }
  
  inputVisible.value = false
  inputValue.value = ''
}

// 学习目标管理
const addObjective = () => {
  if (!editingTemplate.value?.template.learningObjectives) {
    if (!editingTemplate.value?.template) editingTemplate.value!.template = {}
    editingTemplate.value.template.learningObjectives = []
  }
  
  const newObjective: LearningObjective = {
    id: `obj-${Date.now()}`,
    type: 'knowledge',
    description: '',
    curriculumStandards: [],
    coreCompetencies: [],
    assessmentCriteria: [],
    weight: 20,
    measurable: true,
    timeBound: true
  }
  
  editingTemplate.value.template.learningObjectives.push(newObjective)
}

const removeObjective = (index: number) => {
  if (!editingTemplate.value?.template.learningObjectives) return
  editingTemplate.value.template.learningObjectives.splice(index, 1)
}

// 项目阶段管理
const addPhase = () => {
  if (!editingTemplate.value?.template.phases) {
    if (!editingTemplate.value?.template) editingTemplate.value!.template = {}
    editingTemplate.value.template.phases = []
  }
  
  const newPhase: ProjectPhase = {
    id: `phase-${Date.now()}`,
    name: '',
    description: '',
    order: editingTemplate.value.template.phases.length + 1,
    activities: [],
    duration: 7,
    dependencies: [],
    learningGoals: [],
    milestones: [],
    status: 'not_started'
  }
  
  editingTemplate.value.template.phases.push(newPhase)
}

const removePhase = (index: number) => {
  if (!editingTemplate.value?.template.phases) return
  editingTemplate.value.template.phases.splice(index, 1)
  
  // 重新排序
  editingTemplate.value.template.phases.forEach((phase, idx) => {
    phase.order = idx + 1
  })
}

// 暴露方法给父组件
defineExpose({
  openEditor
})
</script>

<style scoped>
.template-editor {
  .editor-content {
    max-height: 70vh;
    overflow-y: auto;
  }
  
  .empty-state {
    text-align: center;
    color: #999;
    padding: 40px 0;
  }
  
  .objective-item,
  .phase-item {
    margin-bottom: 16px;
  }
  
  .dialog-footer {
    text-align: right;
  }
}
</style>