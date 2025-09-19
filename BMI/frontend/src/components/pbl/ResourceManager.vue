<template>
  <div class="resource-manager">
    <div class="manager-header">
      <h3>项目资源管理</h3>
      <div class="header-actions">
        <el-input 
          v-model="searchKeyword" 
          placeholder="搜索资源..." 
          prefix-icon="Search"
          style="width: 300px;"
          clearable
        />
        <el-button type="primary" @click="showAddDialog = true">
          <el-icon><Plus /></el-icon>
          添加资源
        </el-button>
      </div>
    </div>

    <!-- 资源类型标签页 -->
    <el-tabs v-model="activeResourceType" type="card" class="resource-tabs">
      <el-tab-pane label="全部资源" name="all">
        <ResourceGrid :resources="filteredResources" @edit="editResource" @delete="deleteResource" />
      </el-tab-pane>
      
      <el-tab-pane label="学习材料" name="learning">
        <ResourceGrid :resources="filteredLearningResources" @edit="editResource" @delete="deleteResource" />
      </el-tab-pane>
      
      <el-tab-pane label="工具软件" name="tools">
        <ResourceGrid :resources="filteredToolResources" @edit="editResource" @delete="deleteResource" />
      </el-tab-pane>
      
      <el-tab-pane label="人力资源" name="human">
        <ResourceGrid :resources="filteredHumanResources" @edit="editResource" @delete="deleteResource" />
      </el-tab-pane>
      
      <el-tab-pane label="物理空间" name="space">
        <ResourceGrid :resources="filteredSpaceResources" @edit="editResource" @delete="deleteResource" />
      </el-tab-pane>
    </el-tabs>

    <!-- 资源统计 -->
    <div class="resource-stats">
      <el-row :gutter="16">
        <el-col :span="6">
          <el-statistic title="总资源数" :value="resources.length" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="已使用" :value="usedResourcesCount" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="可用资源" :value="availableResourcesCount" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="资源利用率" :value="resourceUtilizationRate" suffix="%" />
        </el-col>
      </el-row>
    </div>

    <!-- 添加/编辑资源对话框 -->
    <el-dialog
      v-model="showAddDialog"
      :title="editingResource ? '编辑资源' : '添加资源'"
      width="600px"
    >
      <ResourceForm
        :resource="editingResource"
        @save="handleResourceSave"
        @cancel="handleResourceCancel"
      />
    </el-dialog>

    <!-- 资源分配计划 -->
    <div class="resource-allocation" v-if="showAllocationPlan">
      <h4>资源分配计划</h4>
      <ResourceAllocationPlan :project="project" :resources="resources" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Plus, Search } from '@element-plus/icons-vue'
import type { ProjectResource } from '@/types'
import ResourceGrid from './resource/ResourceGrid.vue'
import ResourceForm from './resource/ResourceForm.vue'
import ResourceAllocationPlan from './resource/ResourceAllocationPlan.vue'

// Props
const props = defineProps<{
  project: any
  showAllocationPlan?: boolean
}>()

// 响应式数据
const resources = ref<ProjectResource[]>([])
const searchKeyword = ref('')
const activeResourceType = ref('all')
const showAddDialog = ref(false)
const editingResource = ref<ProjectResource | null>(null)

// 计算属性
const filteredResources = computed(() => {
  let filtered = resources.value
  
  if (searchKeyword.value) {
    filtered = filtered.filter(resource => 
      resource.name.toLowerCase().includes(searchKeyword.value.toLowerCase()) ||
      resource.description.toLowerCase().includes(searchKeyword.value.toLowerCase())
    )
  }
  
  return filtered
})

const filteredLearningResources = computed(() => 
  filteredResources.value.filter(r => r.type === 'learning')
)

const filteredToolResources = computed(() => 
  filteredResources.value.filter(r => r.type === 'tools')
)

const filteredHumanResources = computed(() => 
  filteredResources.value.filter(r => r.type === 'human')
)

const filteredSpaceResources = computed(() => 
  filteredResources.value.filter(r => r.type === 'space')
)

const usedResourcesCount = computed(() => 
  resources.value.filter(r => r.status === 'in_use').length
)

const availableResourcesCount = computed(() => 
  resources.value.filter(r => r.status === 'available').length
)

const resourceUtilizationRate = computed(() => {
  if (resources.value.length === 0) return 0
  return Math.round((usedResourcesCount.value / resources.value.length) * 100)
})

// 方法
const loadResources = async () => {
  // 模拟加载项目资源数据
  resources.value = [
    {
      id: '1',
      name: '数学教学软件',
      type: 'tools',
      description: 'GeoGebra几何绘图软件',
      status: 'available',
      quantity: 30,
      location: '计算机教室A',
      contact: '李老师',
      availability: {
        monday: ['09:00-12:00', '14:00-17:00'],
        tuesday: ['09:00-12:00'],
        wednesday: ['14:00-17:00'],
        thursday: ['09:00-12:00', '14:00-17:00'],
        friday: ['09:00-12:00']
      },
      tags: ['数学', '几何', '可视化']
    },
    {
      id: '2',
      name: '物理实验器材',
      type: 'learning',
      description: '力学实验套装',
      status: 'in_use',
      quantity: 10,
      location: '物理实验室',
      contact: '王老师',
      availability: {
        wednesday: ['14:00-17:00'],
        friday: ['09:00-12:00']
      },
      tags: ['物理', '力学', '实验']
    },
    {
      id: '3',
      name: '项目导师',
      type: 'human',
      description: '有丰富项目指导经验的老师',
      status: 'available',
      quantity: 5,
      location: '办公楼',
      contact: '教务处',
      availability: {
        monday: ['09:00-17:00'],
        tuesday: ['09:00-17:00'],
        wednesday: ['09:00-17:00'],
        thursday: ['09:00-17:00'],
        friday: ['09:00-17:00']
      },
      tags: ['指导', '项目管理', '跨学科']
    }
  ]
}

const editResource = (resource: ProjectResource) => {
  editingResource.value = { ...resource }
  showAddDialog.value = true
}

const deleteResource = async (resourceId: string) => {
  const index = resources.value.findIndex(r => r.id === resourceId)
  if (index > -1) {
    resources.value.splice(index, 1)
  }
}

const handleResourceSave = (resource: ProjectResource) => {
  if (editingResource.value) {
    // 编辑现有资源
    const index = resources.value.findIndex(r => r.id === resource.id)
    if (index > -1) {
      resources.value[index] = resource
    }
  } else {
    // 添加新资源
    resource.id = Date.now().toString()
    resources.value.push(resource)
  }
  
  showAddDialog.value = false
  editingResource.value = null
}

const handleResourceCancel = () => {
  showAddDialog.value = false
  editingResource.value = null
}

// 生命周期
onMounted(() => {
  loadResources()
})
</script>

<style scoped>
.resource-manager {
  padding: 24px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.manager-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.manager-header h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #1a1a1a;
}

.header-actions {
  display: flex;
  gap: 16px;
  align-items: center;
}

.resource-tabs {
  margin-bottom: 24px;
}

.resource-tabs :deep(.el-tabs__header) {
  margin: 0 0 20px 0;
}

.resource-stats {
  margin-top: 24px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.resource-allocation {
  margin-top: 32px;
  padding: 24px;
  background: #f8f9fa;
  border-radius: 12px;
}

.resource-allocation h4 {
  margin: 0 0 20px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .resource-manager {
    padding: 16px;
  }
  
  .manager-header {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .header-actions {
    flex-direction: column;
    gap: 12px;
  }
  
  .header-actions .el-input {
    width: 100% !important;
  }
}
</style>