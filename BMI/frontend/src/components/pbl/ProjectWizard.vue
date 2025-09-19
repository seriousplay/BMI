<template>
  <div class="project-wizard">
    <!-- 向导进度指示器 -->
    <div class="wizard-progress">
      <el-steps :active="currentStep" align-center size="large">
        <el-step 
          v-for="(step, index) in wizardSteps" 
          :key="step.id"
          :title="step.title"
          :description="step.description"
          :status="getStepStatus(index)"
        />
      </el-steps>
    </div>

    <!-- 向导内容区域 -->
    <div class="wizard-content">
      <el-card class="step-card">
        <template #header>
          <div class="step-header">
            <h3>{{ currentStepData.title }}</h3>
            <p>{{ currentStepData.description }}</p>
          </div>
        </template>

        <!-- 步骤0: 模板选择 -->
        <div v-if="currentStep === 0" class="step-content">
          <TemplateSelector 
            @template-selected="handleTemplateSelected"
            @start-blank="handleStartBlank"
            @cancel="$emit('cancel')"
          />
        </div>

        <!-- 步骤1: 情境设计与驱动问题 -->
        <div v-else-if="currentStep === 1" class="step-content">
          <ContextDesignStep 
            v-model="projectData.context"
            v-model:driving-question="projectData.drivingQuestion"
            v-model:title="projectData.title"
            v-model:description="projectData.description"
            v-model:target-grades="projectData.targetGrades"
            @validate="handleStepValidation"
          />
        </div>

        <!-- 步骤2: 学习目标映射 -->
        <div v-else-if="currentStep === 2" class="step-content">
          <ObjectiveMappingStep 
            v-model="projectData.learningObjectives"
            :context="projectData.context"
            @validate="handleStepValidation"
          />
        </div>

        <!-- 步骤3: 跨学科整合设计 -->
        <div v-else-if="currentStep === 3" class="step-content">
          <SubjectIntegrationStep 
            v-model="projectData.subjectIntegration"
            :objectives="projectData.learningObjectives"
            @validate="handleStepValidation"
          />
        </div>

        <!-- 步骤4: 学习活动设计 -->
        <div v-else-if="currentStep === 4" class="step-content">
          <ActivityDesignStep 
            v-model="projectData.phases"
            :integration="projectData.subjectIntegration"
            @validate="handleStepValidation"
          />
        </div>

        <!-- 步骤5: 评估方案配置 -->
        <div v-else-if="currentStep === 5" class="step-content">
          <AssessmentSetupStep 
            v-model="projectData.assessmentPlan"
            :phases="projectData.phases"
            :objectives="projectData.learningObjectives"
            @validate="handleStepValidation"
          />
        </div>

        <!-- 步骤6: 项目预览确认 -->
        <div v-else-if="currentStep === 6" class="step-content">
          <ProjectPreviewStep 
            :project-data="projectData"
            @validate="handleStepValidation"
          />
        </div>

        <!-- 向导控制按钮 -->
        <div class="wizard-controls">
          <el-button 
            v-if="currentStep > 0" 
            @click="prevStep"
            size="large"
          >
            <el-icon><ArrowLeft /></el-icon>
            上一步
          </el-button>
          
          <div class="control-spacer"></div>
          
          <el-button @click="$emit('cancel')" size="large">
            取消
          </el-button>
          
          <el-button 
            v-if="currentStep < wizardSteps.length - 1"
            type="primary" 
            @click="nextStep"
            :disabled="!currentStepValid"
            size="large"
          >
            下一步
            <el-icon><ArrowRight /></el-icon>
          </el-button>
          
          <el-button 
            v-else
            type="primary" 
            @click="completeWizard"
            :disabled="!currentStepValid"
            :loading="creating"
            size="large"
          >
            <el-icon><Check /></el-icon>
            创建项目
          </el-button>
        </div>
      </el-card>
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { ArrowLeft, ArrowRight, Check, MagicStick } from '@element-plus/icons-vue'
import type { PBLProject, WizardStep, ProjectContext, DrivingQuestion, ProjectTemplate } from '@/types'
import { projectService } from '@/services/projectService'

// 导入子组件
import TemplateSelector from './TemplateSelector.vue'
import ContextDesignStep from './steps/ContextDesignStep.vue'
import ObjectiveMappingStep from './steps/ObjectiveMappingStep.vue'
import SubjectIntegrationStep from './steps/SubjectIntegrationStep.vue'
import ActivityDesignStep from './steps/ActivityDesignStep.vue'
import AssessmentSetupStep from './steps/AssessmentSetupStep.vue'
import ProjectPreviewStep from './steps/ProjectPreviewStep.vue'

// 组件事件
const emit = defineEmits<{
  complete: [project: PBLProject]
  cancel: []
}>()

// 响应式数据
const currentStep = ref(0)
const currentStepValid = ref(false)
const creating = ref(false)

// 向导步骤定义
const wizardSteps: WizardStep[] = [
  {
    id: 'template',
    title: '选择模板',
    description: '从预设模板开始或创建全新项目',
    component: 'TemplateSelector',
    validation: [],
    completed: false,
    optional: false
  },
  {
    id: 'context',
    title: '情境设计',
    description: '选择真实情境，设计驱动性问题',
    component: 'ContextDesignStep',
    validation: [],
    completed: false,
    optional: false
  },
  {
    id: 'objectives',
    title: '学习目标',
    description: '映射核心素养和学习标准',
    component: 'ObjectiveMappingStep',
    validation: [],
    completed: false,
    optional: false
  },
  {
    id: 'integration',
    title: '学科整合',
    description: '设计跨学科连接和协作',
    component: 'SubjectIntegrationStep',
    validation: [],
    completed: false,
    optional: false
  },
  {
    id: 'activities',
    title: '活动设计',
    description: '规划学习活动和项目阶段',
    component: 'ActivityDesignStep',
    validation: [],
    completed: false,
    optional: false
  },
  {
    id: 'assessment',
    title: '评估设计',
    description: '配置多维度评估方案',
    component: 'AssessmentSetupStep',
    validation: [],
    completed: false,
    optional: false
  },
  {
    id: 'preview',
    title: '预览确认',
    description: '检查项目设置并确认创建',
    component: 'ProjectPreviewStep',
    validation: [],
    completed: false,
    optional: false
  }
]

// 项目数据
const projectData = reactive<Partial<PBLProject>>({
  title: '',
  drivingQuestion: '',
  description: '',
  context: undefined,
  learningObjectives: [],
  subjectIntegration: [],
  phases: [],
  assessmentPlan: undefined,
  targetGrades: [],
  timeline: undefined,
  tags: []
})


// 计算属性
const currentStepData = computed(() => wizardSteps[currentStep.value])

// 方法
const getStepStatus = (index: number) => {
  if (index < currentStep.value) return 'finish'
  if (index === currentStep.value) return 'process'
  return 'wait'
}

const handleStepValidation = (valid: boolean) => {
  currentStepValid.value = valid
  wizardSteps[currentStep.value].completed = valid
}

const nextStep = () => {
  if (currentStep.value < wizardSteps.length - 1) {
    currentStep.value++
    // 检查新步骤是否已完成，而不是盲目重置
    currentStepValid.value = wizardSteps[currentStep.value].completed || false
  }
}

const prevStep = () => {
  if (currentStep.value > 0) {
    currentStep.value--
    currentStepValid.value = wizardSteps[currentStep.value].completed
  }
}

// 处理模板选择
const handleTemplateSelected = (template: ProjectTemplate) => {
  try {
    // 使用模板数据填充项目数据
    if (template.template) {
      // 填充基础信息
      if (template.template.title) projectData.title = template.template.title
      if (template.template.drivingQuestion) projectData.drivingQuestion = template.template.drivingQuestion
      if (template.template.description) projectData.description = template.template.description
      
      // 填充学习目标
      if (template.template.learningObjectives) {
        projectData.learningObjectives = [...template.template.learningObjectives]
      }
      
      // 填充学科整合
      if (template.template.subjectIntegration) {
        projectData.subjectIntegration = [...template.template.subjectIntegration]
      }
      
      // 填充项目阶段
      if (template.template.phases) {
        projectData.phases = [...template.template.phases]
      }
      
      // 填充评估计划
      if (template.template.assessmentPlan) {
        projectData.assessmentPlan = { ...template.template.assessmentPlan }
      }
      
      // 填充其他信息
      if (template.grades) projectData.targetGrades = [...template.grades]
      if (template.tags) projectData.tags = [...template.tags]
    }
    
    // 标记模板选择步骤完成
    currentStepValid.value = true
    wizardSteps[0].completed = true
    
    ElMessage.success(`已选择模板: ${template.title}`)
    
    // 自动进入下一步
    nextStep()
  } catch (error) {
    console.error('处理模板选择时出错:', error)
    ElMessage.error('处理模板选择时出错')
  }
}

// 处理空白项目开始
const handleStartBlank = () => {
  console.log('开始创建空白项目')
  
  // 标记模板选择步骤完成
  currentStepValid.value = true
  wizardSteps[0].completed = true
  
  ElMessage.info('开始创建全新项目')
  
  // 自动进入下一步
  nextStep()
}

const completeWizard = async () => {
  creating.value = true
  
  try {
    // 生成完整的项目数据
    const completeProject: PBLProject = {
      id: `proj-${Date.now()}`,
      title: projectData.title || '未命名项目',
      drivingQuestion: projectData.drivingQuestion || '',
      description: projectData.description || '',
      learningObjectives: projectData.learningObjectives || [],
      subjectIntegration: projectData.subjectIntegration || [],
      targetGrades: projectData.targetGrades || [],
      phases: projectData.phases || [],
      milestones: [],
      timeline: projectData.timeline || {
        startDate: new Date().toISOString(),
        endDate: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString(),
        phases: [],
        milestones: [],
        holidays: [],
        bufferDays: 3
      },
      leadTeacher: {
        id: 'current-teacher',
        username: 'current',
        email: 'teacher@example.com',
        role: 'teacher',
        profile: {
          first_name: '当前',
          last_name: '教师',
          language_preference: 'zh'
        },
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
        subjects: [],
        classes: [],
        students: []
      },
      collaboratingTeachers: [],
      studentGroups: [],
      assessmentPlan: projectData.assessmentPlan || {
        formativeAssessments: [],
        summativeAssessments: [],
        peerAssessments: [],
        selfReflections: [],
        portfolioRequirements: [],
        gradingPolicy: {
          weightDistribution: {},
          passingGrade: 60,
          extraCreditAllowed: true,
          lateSubmissionPolicy: '扣分制',
          revisionPolicy: '允许修订'
        }
      },
      rubrics: [],
      aiInsights: [],
      healthMetrics: {
        overallHealth: 100,
        engagement: {
          averageParticipation: 0,
          activeStudents: 0,
          totalStudents: 0,
          lowEngagementAlerts: [],
          peakActivityTimes: []
        },
        progress: {
          onTimeCompletion: 0,
          milestoneDelay: 0,
          qualityScore: 0,
          effortDistribution: {}
        },
        collaboration: {
          teamworkScore: 0,
          communicationFrequency: 0,
          conflictLevel: 0,
          leadershipDistribution: 0
        },
        learning: {
          objectiveAchievement: {},
          skillDevelopment: {},
          knowledgeRetention: 0,
          transferability: 0
        },
        lastUpdated: new Date().toISOString()
      },
      status: 'draft',
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      tags: projectData.tags || []
    }
    
    // 保存项目到Supabase数据库
    const savedProject = await projectService.createProject(completeProject)
    console.log('项目已保存到数据库:', savedProject)
    
    // 创建完整的项目对象用于emit
    const projectWithId: PBLProject = {
      ...completeProject,
      id: savedProject.id
    }
    
    emit('complete', projectWithId)
    ElMessage.success(`项目 "${savedProject.title}" 创建成功并已保存！`)
  } catch (error) {
    console.error('创建项目失败:', error)
    ElMessage.error(`创建项目失败: ${error instanceof Error ? error.message : '未知错误'}`)
  } finally {
    creating.value = false
  }
}

</script>

<style scoped>
.project-wizard {
  padding: 0 40px 40px 40px;
  background: #f5f7fa;
  min-height: calc(100vh - 80px);
  overflow-y: auto;
}

.wizard-progress {
  margin-bottom: 40px;
  padding: 32px;
  background: white;
  border-radius: 20px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 10;
}

.wizard-content {
  max-width: 1200px;
  margin: 0 auto;
}

.step-card {
  border-radius: 20px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  border: none;
  background: white;
  margin-bottom: 24px;
}

.step-header h3 {
  margin: 0 0 8px 0;
  font-size: 20px;
  font-weight: 600;
  color: #333;
}

.step-header p {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.step-content {
  min-height: 500px;
  padding: 40px;
}

.wizard-controls {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 32px 40px;
  border-top: 1px solid #e4e7ed;
  background: #fafbfc;
  border-radius: 0 0 20px 20px;
  position: sticky;
  bottom: 0;
  z-index: 10;
}

.control-spacer {
  flex: 1;
}









/* 响应式设计 */
@media (max-width: 1200px) {
  .project-wizard {
    padding: 0 20px 20px 20px;
  }
  
  .wizard-progress {
    padding: 24px;
  }
  
  .step-content {
    padding: 24px;
    min-height: 400px;
  }
}

@media (max-width: 768px) {
  .project-wizard {
    padding: 0 16px 16px 16px;
  }
  
  .wizard-progress {
    padding: 20px;
  }
  
  .step-content {
    padding: 20px;
    min-height: 350px;
  }
  
  .wizard-controls {
    flex-direction: column;
    gap: 12px;
    padding: 24px 20px;
  }
  
  .control-spacer {
    display: none;
  }
}
</style>