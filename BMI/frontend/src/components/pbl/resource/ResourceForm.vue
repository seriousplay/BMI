<template>
  <el-form
    ref="formRef"
    :model="form"
    :rules="rules"
    label-width="100px"
    class="resource-form"
  >
    <el-form-item label="资源名称" prop="name">
      <el-input v-model="form.name" placeholder="请输入资源名称" />
    </el-form-item>
    
    <el-form-item label="资源类型" prop="type">
      <el-select v-model="form.type" placeholder="请选择资源类型">
        <el-option label="学习材料" value="learning" />
        <el-option label="工具软件" value="tools" />
        <el-option label="人力资源" value="human" />
        <el-option label="物理空间" value="space" />
      </el-select>
    </el-form-item>
    
    <el-form-item label="资源描述" prop="description">
      <el-input
        v-model="form.description"
        type="textarea"
        :rows="3"
        placeholder="请输入资源描述"
      />
    </el-form-item>
    
    <el-form-item label="数量" prop="quantity">
      <el-input-number 
        v-model="form.quantity" 
        :min="1" 
        :max="9999"
        style="width: 200px;"
      />
    </el-form-item>
    
    <el-form-item label="位置" prop="location">
      <el-input v-model="form.location" placeholder="请输入资源位置" />
    </el-form-item>
    
    <el-form-item label="联系人" prop="contact">
      <el-input v-model="form.contact" placeholder="请输入联系人" />
    </el-form-item>
    
    <el-form-item label="状态" prop="status">
      <el-radio-group v-model="form.status">
        <el-radio label="available">可用</el-radio>
        <el-radio label="in_use">使用中</el-radio>
        <el-radio label="maintenance">维护中</el-radio>
      </el-radio-group>
    </el-form-item>
    
    <el-form-item label="标签">
      <div class="tags-input">
        <el-tag
          v-for="tag in form.tags"
          :key="tag"
          closable
          @close="removeTag(tag)"
          style="margin-right: 8px; margin-bottom: 8px;"
        >
          {{ tag }}
        </el-tag>
        <el-input
          v-if="tagInputVisible"
          ref="tagInputRef"
          v-model="tagInputValue"
          size="small"
          style="width: 120px;"
          @keyup.enter="addTag"
          @blur="addTag"
        />
        <el-button
          v-else
          size="small"
          @click="showTagInput"
        >
          + 添加标签
        </el-button>
      </div>
    </el-form-item>
    
    <el-form-item label="可用时间">
      <div class="availability-config">
        <div 
          v-for="day in weekDays" 
          :key="day.value"
          class="day-config"
        >
          <el-checkbox 
            v-model="availableDays[day.value]"
            @change="toggleDay(day.value)"
          >
            {{ day.label }}
          </el-checkbox>
          
          <div v-if="availableDays[day.value]" class="time-config">
            <el-time-picker
              v-model="form.availability[day.value]"
              is-range
              range-separator="至"
              start-placeholder="开始时间"
              end-placeholder="结束时间"
              format="HH:mm"
              value-format="HH:mm"
              multiple
              style="width: 300px;"
            />
          </div>
        </div>
      </div>
    </el-form-item>
    
    <el-form-item>
      <el-button type="primary" @click="handleSave" :loading="saving">
        {{ resource ? '更新' : '保存' }}
      </el-button>
      <el-button @click="handleCancel">取消</el-button>
    </el-form-item>
  </el-form>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, nextTick } from 'vue'
import type { FormInstance, FormRules } from 'element-plus'
import type { ProjectResource } from '@/types'

// Props
const props = defineProps<{
  resource?: ProjectResource | null
}>()

// Emits
const emit = defineEmits<{
  save: [resource: ProjectResource]
  cancel: []
}>()

// 表单引用
const formRef = ref<FormInstance>()
const tagInputRef = ref()

// 响应式数据
const saving = ref(false)
const tagInputVisible = ref(false)
const tagInputValue = ref('')

// 表单数据
const form = reactive<Partial<ProjectResource>>({
  name: '',
  type: 'learning',
  description: '',
  quantity: 1,
  location: '',
  contact: '',
  status: 'available',
  tags: [],
  availability: {}
})

// 可用天数配置
const availableDays = reactive({
  monday: false,
  tuesday: false,
  wednesday: false,
  thursday: false,
  friday: false,
  saturday: false,
  sunday: false
})

// 星期选项
const weekDays = [
  { value: 'monday', label: '周一' },
  { value: 'tuesday', label: '周二' },
  { value: 'wednesday', label: '周三' },
  { value: 'thursday', label: '周四' },
  { value: 'friday', label: '周五' },
  { value: 'saturday', label: '周六' },
  { value: 'sunday', label: '周日' }
]

// 表单验证规则
const rules: FormRules = {
  name: [
    { required: true, message: '请输入资源名称', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择资源类型', trigger: 'change' }
  ],
  description: [
    { required: true, message: '请输入资源描述', trigger: 'blur' }
  ],
  quantity: [
    { required: true, message: '请输入资源数量', trigger: 'blur' }
  ],
  location: [
    { required: true, message: '请输入资源位置', trigger: 'blur' }
  ],
  contact: [
    { required: true, message: '请输入联系人', trigger: 'blur' }
  ],
  status: [
    { required: true, message: '请选择资源状态', trigger: 'change' }
  ]
}

// 方法
const initForm = () => {
  if (props.resource) {
    Object.assign(form, {
      ...props.resource,
      tags: [...(props.resource.tags || [])]
    })
    
    // 初始化可用天数
    Object.keys(props.resource.availability || {}).forEach(day => {
      availableDays[day] = true
    })
  }
}

const toggleDay = (day: string) => {
  if (!availableDays[day]) {
    delete form.availability[day]
  } else {
    form.availability[day] = []
  }
}

const showTagInput = () => {
  tagInputVisible.value = true
  nextTick(() => {
    tagInputRef.value?.focus()
  })
}

const addTag = () => {
  if (tagInputValue.value && !form.tags?.includes(tagInputValue.value)) {
    form.tags = form.tags || []
    form.tags.push(tagInputValue.value)
  }
  tagInputVisible.value = false
  tagInputValue.value = ''
}

const removeTag = (tag: string) => {
  if (form.tags) {
    const index = form.tags.indexOf(tag)
    if (index > -1) {
      form.tags.splice(index, 1)
    }
  }
}

const handleSave = async () => {
  if (!formRef.value) return
  
  try {
    await formRef.value.validate()
    saving.value = true
    
    // 构建完整的资源对象
    const resourceData: ProjectResource = {
      id: props.resource?.id || Date.now().toString(),
      name: form.name!,
      type: form.type!,
      description: form.description!,
      quantity: form.quantity!,
      location: form.location!,
      contact: form.contact!,
      status: form.status!,
      tags: form.tags || [],
      availability: form.availability
    }
    
    // 模拟保存延迟
    await new Promise(resolve => setTimeout(resolve, 800))
    
    emit('save', resourceData)
  } catch (error) {
    console.error('表单验证失败:', error)
  } finally {
    saving.value = false
  }
}

const handleCancel = () => {
  emit('cancel')
}

// 生命周期
onMounted(() => {
  initForm()
})
</script>

<style scoped>
.resource-form {
  max-width: 600px;
}

.tags-input {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  min-height: 32px;
}

.availability-config {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.day-config {
  display: flex;
  align-items: center;
  gap: 16px;
}

.time-config {
  margin-left: 16px;
}

.day-config .el-checkbox {
  width: 60px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .resource-form :deep(.el-form-item__label) {
    width: 80px !important;
  }
  
  .day-config {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .time-config {
    margin-left: 0;
  }
  
  .time-config .el-time-picker {
    width: 100% !important;
  }
}
</style>