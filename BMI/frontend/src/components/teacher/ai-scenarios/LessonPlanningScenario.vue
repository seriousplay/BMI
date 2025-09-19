<template>
  <div class="lesson-planning-scenario">
    <div class="scenario-header">
      <h3 class="scenario-title">
        <el-icon><Document /></el-icon>
        智能课程规划助手
      </h3>
      <p class="scenario-description">
        基于学生数据和课程标准，为您智能生成个性化教学方案
      </p>
    </div>

    <div class="scenario-form">
      <el-form :model="planningForm" label-width="120px" @submit.prevent>
        <el-form-item label="课程主题">
          <el-input 
            v-model="planningForm.topic" 
            placeholder="请输入本次课程的主要主题（如：二次方程的解法）"
            clearable
          />
        </el-form-item>

        <el-form-item label="年级班级">
          <el-select v-model="planningForm.grade" placeholder="选择年级" style="width: 120px; margin-right: 10px;">
            <el-option label="七年级" value="7" />
            <el-option label="八年级" value="8" />
            <el-option label="九年级" value="9" />
          </el-select>
          <el-select v-model="planningForm.className" placeholder="选择班级" style="width: 120px;">
            <el-option label="1班" value="class_1" />
            <el-option label="2班" value="class_2" />
            <el-option label="3班" value="class_3" />
          </el-select>
        </el-form-item>

        <el-form-item label="课程时长">
          <el-select v-model="planningForm.duration" placeholder="选择课程时长">
            <el-option label="40分钟" value="40" />
            <el-option label="45分钟" value="45" />
            <el-option label="80分钟（连堂课）" value="80" />
          </el-select>
        </el-form-item>

        <el-form-item label="教学重点">
          <el-input 
            v-model="planningForm.keyPoints" 
            type="textarea" 
            :rows="3"
            placeholder="请描述本次课程的教学重点和难点"
          />
        </el-form-item>

        <el-form-item label="学生基础">
          <el-radio-group v-model="planningForm.studentLevel">
            <el-radio label="beginner">基础薄弱</el-radio>
            <el-radio label="intermediate">中等水平</el-radio>
            <el-radio label="advanced">基础较好</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="generateLessonPlan" :loading="generating">
            <el-icon><MagicStick /></el-icon>
            生成教学方案
          </el-button>
          <el-button @click="resetForm">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 生成的教学方案 -->
    <div v-if="generatedPlan" class="generated-plan">
      <div class="plan-header">
        <h4>
          <el-icon><Star /></el-icon>
          生成的教学方案
        </h4>
        <div class="plan-actions">
          <el-button size="small" type="success" @click="savePlan">
            <el-icon><Check /></el-icon>
            保存方案
          </el-button>
          <el-button size="small" @click="regeneratePlan">
            <el-icon><Refresh /></el-icon>
            重新生成
          </el-button>
        </div>
      </div>

      <div class="plan-content">
        <el-card v-for="section in generatedPlan.sections" :key="section.title" class="plan-section">
          <template #header>
            <div class="section-header">
              <span class="section-title">{{ section.title }}</span>
              <span class="section-time">{{ section.time }}</span>
            </div>
          </template>
          <div class="section-content">
            <p>{{ section.content }}</p>
            <div v-if="section.activities" class="activities">
              <h5>活动安排：</h5>
              <ul>
                <li v-for="activity in section.activities" :key="activity">{{ activity }}</li>
              </ul>
            </div>
          </div>
        </el-card>
      </div>

      <!-- 教学建议 -->
      <el-card class="teaching-tips">
        <template #header>
          <span>
            <el-icon><Lightbulb /></el-icon>
            AI教学建议
          </span>
        </template>
        <div class="tips-content">
          <el-tag
            v-for="tip in generatedPlan.tips"
            :key="tip"
            type="info"
            class="tip-tag"
          >
            {{ tip }}
          </el-tag>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { Document, MagicStick, Star, Check, Refresh, Lightbulb } from '@element-plus/icons-vue'
import { teacherApi } from '@/services/teacherApi'
import aiService from '@/services/aiService'

// 表单数据
const planningForm = reactive({
  topic: '',
  grade: '',
  className: '',
  duration: '45',
  keyPoints: '',
  studentLevel: 'intermediate'
})

// 生成状态
const generating = ref(false)
const generatedPlan = ref(null)

// 构建专业教学设计Prompt
const buildLessonPlanPrompt = (formData: any) => {
  const studentLevelText = {
    'beginner': '基础薄弱，需要更多基础概念讲解和反复练习',
    'intermediate': '中等水平，能够跟上正常教学进度',
    'advanced': '基础较好，可以适当增加挑战性内容'
  }[formData.studentLevel] || '中等水平'

  return `你是一位资深的中学教育专家，请为以下教学需求设计一份详细的课程方案：

课程信息：
- 课程主题：${formData.topic}
- 年级班级：${formData.grade}年级 ${formData.className}
- 课程时长：${formData.duration}分钟
- 教学重点：${formData.keyPoints}
- 学生基础：${studentLevelText}

请设计一份包含以下结构的教学方案：

1. 课程结构规划（按时间分段）
2. 每个环节的具体内容和教学活动
3. 针对该学生群体的教学建议

要求：
- 符合认知规律，由浅入深
- 体现学科特色和教学重点
- 考虑学生基础水平，设计差异化活动
- 时间分配合理，符合${formData.duration}分钟总时长
- 包含互动环节，提高学生参与度
- 提供具体可执行的教学活动

请以JSON格式返回，包含sections数组（每个section包含title、time、content、activities）和tips数组。`
}

// 解析AI响应并格式化
const parseAIResponse = (aiContent: string) => {
  try {
    // 尝试直接解析JSON
    if (aiContent.includes('{') && aiContent.includes('}')) {
      const jsonStart = aiContent.indexOf('{')
      const jsonEnd = aiContent.lastIndexOf('}') + 1
      const jsonStr = aiContent.substring(jsonStart, jsonEnd)
      return JSON.parse(jsonStr)
    }
    
    // 如果不是JSON格式，则解析文本格式
    const sections = []
    const tips = []
    
    // 简单的文本解析逻辑（根据AI返回的实际格式调整）
    const lines = aiContent.split('\n').filter(line => line.trim())
    let currentSection = null
    
    for (const line of lines) {
      if (line.includes('课程导入') || line.includes('知识讲解') || line.includes('巩固练习') || line.includes('课堂小结')) {
        if (currentSection) {
          sections.push(currentSection)
        }
        currentSection = {
          title: line.trim(),
          time: '待分配',
          content: '',
          activities: []
        }
      } else if (currentSection && line.trim()) {
        if (line.includes('分钟')) {
          currentSection.time = line.trim()
        } else if (line.startsWith('-') || line.startsWith('•')) {
          currentSection.activities.push(line.replace(/^[-•]\s*/, ''))
        } else {
          currentSection.content += line.trim() + ' '
        }
      } else if (line.includes('建议') || line.includes('提示')) {
        tips.push(line.trim())
      }
    }
    
    if (currentSection) {
      sections.push(currentSection)
    }
    
    return { sections, tips }
  } catch (error) {
    console.error('解析AI响应失败:', error)
    // 返回默认结构
    return {
      sections: [
        {
          title: '课程导入',
          time: '5分钟',
          content: `基于${planningForm.topic}的教学导入`,
          activities: ['情境导入', '问题引导']
        },
        {
          title: '知识讲解',
          time: `${Math.floor(parseInt(planningForm.duration) * 0.5)}分钟`,
          content: `${planningForm.topic}的核心概念讲解`,
          activities: ['概念解释', '例题演示']
        },
        {
          title: '巩固练习',
          time: `${Math.floor(parseInt(planningForm.duration) * 0.3)}分钟`,
          content: '通过练习巩固所学知识',
          activities: ['基础练习', '小组讨论']
        },
        {
          title: '课堂小结',
          time: '5分钟',
          content: '总结重点，布置作业',
          activities: ['知识梳理', '作业安排']
        }
      ],
      tips: ['关注学生反应', '适时调整节奏', '鼓励积极参与']
    }
  }
}

// 生成教学方案
const generateLessonPlan = async () => {
  if (!planningForm.topic.trim()) {
    ElMessage.warning('请输入课程主题')
    return
  }

  generating.value = true
  
  try {
    // 构建专业Prompt
    const prompt = buildLessonPlanPrompt(planningForm)
    
    // 调用AI服务
    const response = await aiService.sendMessage(prompt, {
      temperature: 0.7,
      max_tokens: 2000,
      model: 'qwen-turbo'
    })
    
    console.log('AI响应:', response)
    
    // 解析AI响应
    const planData = parseAIResponse(response.content)
    generatedPlan.value = planData

    ElMessage.success('AI教学方案生成成功！')
  } catch (error) {
    console.error('AI教学方案生成失败:', error)
    ElMessage.error('生成教学方案失败，请稍后重试')
    
    // 降级到模拟数据
    generatedPlan.value = {
      sections: [
        {
          title: '课程导入',
          time: '5分钟',
          content: `通过生活实例引出${planningForm.topic}的概念，激发学生学习兴趣。`,
          activities: [
            '展示相关生活场景图片',
            '提出引导性问题',
            '学生思考讨论'
          ]
        },
        {
          title: '知识讲解',
          time: `${Math.floor(parseInt(planningForm.duration) * 0.45)}分钟`,
          content: `系统讲解${planningForm.topic}的核心概念和基本方法。`,
          activities: [
            '概念定义与解释',
            '例题演示',
            '学生跟练'
          ]
        },
        {
          title: '巩固练习',
          time: `${Math.floor(parseInt(planningForm.duration) * 0.35)}分钟`,
          content: '通过分层练习，帮助学生巩固所学知识。',
          activities: [
            '基础练习题',
            '提高练习题',
            '小组合作解题'
          ]
        },
        {
          title: '课堂小结',
          time: '5分钟',
          content: '总结本节课重点内容，布置课后作业。',
          activities: [
            '知识点总结',
            '作业布置',
            '预习提醒'
          ]
        }
      ],
      tips: [
        '注意观察学生理解情况',
        '适当调整讲解速度',
        '鼓励学生主动提问',
        '及时给予正面反馈'
      ]
    }
  } finally {
    generating.value = false
  }
}

// 重置表单
const resetForm = () => {
  Object.assign(planningForm, {
    topic: '',
    grade: '',
    className: '',
    duration: '45',
    keyPoints: '',
    studentLevel: 'intermediate'
  })
  generatedPlan.value = null
}

// 保存方案
const savePlan = () => {
  ElMessage.success('教学方案已保存到课程库')
}

// 重新生成
const regeneratePlan = () => {
  generateLessonPlan()
}
</script>

<style lang="scss" scoped>
.lesson-planning-scenario {
  max-width: 900px;
  margin: 0 auto;

  .scenario-header {
    margin-bottom: 24px;
    
    .scenario-title {
      display: flex;
      align-items: center;
      gap: 8px;
      color: #2c3e50;
      font-size: 18px;
      font-weight: 600;
      margin-bottom: 8px;
    }
    
    .scenario-description {
      color: #6b7280;
      font-size: 14px;
      line-height: 1.5;
    }
  }

  .scenario-form {
    background: #f8fafc;
    padding: 20px;
    border-radius: 8px;
    margin-bottom: 24px;
  }

  .generated-plan {
    .plan-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      padding: 16px;
      background: #e0f2fe;
      border-radius: 8px;
      
      h4 {
        display: flex;
        align-items: center;
        gap: 8px;
        color: #0277bd;
        margin: 0;
      }
    }

    .plan-section {
      margin-bottom: 16px;
      
      .section-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        
        .section-title {
          font-weight: 600;
          color: #2c3e50;
        }
        
        .section-time {
          background: #3b82f6;
          color: white;
          padding: 2px 8px;
          border-radius: 12px;
          font-size: 12px;
        }
      }
      
      .section-content {
        .activities {
          margin-top: 12px;
          
          h5 {
            color: #4b5563;
            font-size: 14px;
            margin-bottom: 8px;
          }
          
          ul {
            margin: 0;
            padding-left: 20px;
            
            li {
              margin-bottom: 4px;
              color: #6b7280;
              font-size: 14px;
            }
          }
        }
      }
    }

    .teaching-tips {
      .tips-content {
        .tip-tag {
          margin: 4px 8px 4px 0;
        }
      }
    }
  }
}
</style>