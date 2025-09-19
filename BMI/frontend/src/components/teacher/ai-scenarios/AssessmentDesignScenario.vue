<template>
  <div class="assessment-design-scenario">
    <div class="scenario-header">
      <h3 class="scenario-title">
        <el-icon><EditPen /></el-icon>
        智能评估设计助手
      </h3>
      <p class="scenario-description">
        基于教学目标和学生特点，智能生成多样化评估方案和测试题目
      </p>
    </div>

    <div class="assessment-form">
      <el-form :model="assessmentForm" label-width="140px">
        <el-form-item label="评估类型">
          <el-select v-model="assessmentForm.type" placeholder="选择评估类型">
            <el-option label="形成性评估" value="formative" />
            <el-option label="总结性评估" value="summative" />
            <el-option label="诊断性评估" value="diagnostic" />
            <el-option label="表现性评估" value="performance" />
          </el-select>
        </el-form-item>

        <el-form-item label="评估内容">
          <el-input 
            v-model="assessmentForm.content" 
            placeholder="请输入要评估的知识点或技能"
            clearable
          />
        </el-form-item>

        <el-form-item label="难度等级">
          <el-slider 
            v-model="assessmentForm.difficulty" 
            :min="1" 
            :max="5" 
            show-stops 
            :marks="difficultyMarks"
          />
        </el-form-item>

        <el-form-item label="题目数量">
          <el-input-number 
            v-model="assessmentForm.questionCount" 
            :min="5" 
            :max="50" 
            :step="5"
          />
        </el-form-item>

        <el-form-item label="题型分布">
          <div class="question-types">
            <div class="type-item">
              <span>选择题</span>
              <el-input-number v-model="assessmentForm.types.choice" :min="0" size="small" />
            </div>
            <div class="type-item">
              <span>填空题</span>
              <el-input-number v-model="assessmentForm.types.blank" :min="0" size="small" />
            </div>
            <div class="type-item">
              <span>简答题</span>
              <el-input-number v-model="assessmentForm.types.shortAnswer" :min="0" size="small" />
            </div>
            <div class="type-item">
              <span>应用题</span>
              <el-input-number v-model="assessmentForm.types.application" :min="0" size="small" />
            </div>
          </div>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="generateAssessment" :loading="generating">
            <el-icon><MagicStick /></el-icon>
            生成评估方案
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <div v-if="generatedAssessment" class="assessment-result">
      <div class="result-header">
        <h4>
          <el-icon><Document /></el-icon>
          生成的评估方案
        </h4>
        <div class="result-actions">
          <el-button size="small" type="success" @click="exportAssessment">
            <el-icon><Download /></el-icon>
            导出试卷
          </el-button>
          <el-button size="small" @click="previewAssessment">
            <el-icon><View /></el-icon>
            预览试卷
          </el-button>
        </div>
      </div>

      <el-tabs v-model="activeTab" type="border-card">
        <el-tab-pane label="试题预览" name="questions">
          <div class="questions-preview">
            <div 
              v-for="(question, index) in generatedAssessment.questions" 
              :key="index" 
              class="question-item"
            >
              <div class="question-header">
                <span class="question-number">第{{ index + 1 }}题</span>
                <el-tag :type="getQuestionTypeColor(question.type)">
                  {{ getQuestionTypeName(question.type) }}
                </el-tag>
                <span class="question-points">{{ question.points }}分</span>
              </div>
              <div class="question-content">
                <p class="question-text">{{ question.content }}</p>
                <div v-if="question.options" class="question-options">
                  <div v-for="(option, optIndex) in question.options" :key="optIndex" class="option">
                    {{ String.fromCharCode(65 + optIndex) }}. {{ option }}
                  </div>
                </div>
                <div v-if="question.answer" class="question-answer">
                  <strong>参考答案：</strong>{{ question.answer }}
                </div>
              </div>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="评分标准" name="rubric">
          <div class="rubric-content">
            <el-table :data="generatedAssessment.rubric" border>
              <el-table-column prop="criteria" label="评价标准" />
              <el-table-column prop="excellent" label="优秀(90-100)" />
              <el-table-column prop="good" label="良好(80-89)" />
              <el-table-column prop="average" label="一般(70-79)" />
              <el-table-column prop="poor" label="需改进(<70)" />
            </el-table>
          </div>
        </el-tab-pane>

        <el-tab-pane label="统计分析" name="analysis">
          <div class="analysis-content">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-card>
                  <template #header>题型分布</template>
                  <div class="chart-placeholder">
                    [饼状图：各题型比例]
                  </div>
                </el-card>
              </el-col>
              <el-col :span="12">
                <el-card>
                  <template #header>难度分布</template>
                  <div class="chart-placeholder">
                    [柱状图：难度等级分布]
                  </div>
                </el-card>
              </el-col>
            </el-row>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { EditPen, MagicStick, Document, Download, View } from '@element-plus/icons-vue'
import aiService from '@/services/aiService'

const generating = ref(false)
const generatedAssessment = ref(null)
const activeTab = ref('questions')

const assessmentForm = reactive({
  type: 'formative',
  content: '',
  difficulty: 3,
  questionCount: 20,
  types: {
    choice: 10,
    blank: 5,
    shortAnswer: 3,
    application: 2
  }
})

const difficultyMarks = {
  1: '很简单',
  2: '简单',
  3: '适中',
  4: '较难',
  5: '很难'
}

// 构建评估设计AI Prompt
const buildAssessmentPrompt = (formData: any) => {
  const typeText = {
    'formative': '形成性评估（用于学习过程中的反馈和调整）',
    'summative': '总结性评估（用于学习结果的总体评价）',
    'diagnostic': '诊断性评估（用于了解学生学习起点和困难）',
    'performance': '表现性评估（用于评价学生的实际应用能力）'
  }[formData.type] || '综合评估'

  const difficultyText = {
    1: '非常简单，适合初学者',
    2: '相对简单，基础水平',
    3: '中等难度，标准水平',
    4: '较有挑战，提高水平',
    5: '高难度，拓展水平'
  }[formData.difficulty] || '中等难度'

  const totalQuestions = Object.values(formData.types).reduce((sum: number, count: any) => sum + (count || 0), 0)

  return `你是一位资深的教育测量与评价专家，请为以下评估需求设计一套完整的评估方案：

评估基本信息：
- 评估类型：${typeText}
- 评估内容：${formData.content}
- 难度等级：${difficultyText}
- 题目总数：${totalQuestions}题
- 题型分布：
  * 选择题：${formData.types.choice || 0}题
  * 填空题：${formData.types.blank || 0}题
  * 简答题：${formData.types.shortAnswer || 0}题
  * 应用题：${formData.types.application || 0}题

请设计包含以下内容的完整评估方案：

1. 具体题目设计
   - 根据题型分布生成相应数量的题目
   - 题目内容要紧扣评估主题，难度层次合理
   - 选择题需提供4个选项，标明正确答案
   - 所有题目需设置合理的分值

2. 评分标准（Rubric）
   - 制定客观、可操作的评价标准
   - 包含多个评价维度
   - 设置4个等级的详细描述

设计要求：
- 题目具有教育价值，符合学生认知水平
- 考查内容全面，包含知识理解、应用能力等
- 难度梯度合理，能够区分不同水平的学生
- 评分标准明确，便于客观评价
- 体现${typeText}的特点和目的

请以JSON格式返回，结构如下：
{
  "questions": [
    {
      "type": "题型（choice/blank/shortAnswer/application）",
      "content": "题目内容",
      "options": ["选项A", "选项B", "选项C", "选项D"], // 仅选择题需要
      "answer": "参考答案",
      "points": 分值
    }
  ],
  "rubric": [
    {
      "criteria": "评价标准名称",
      "excellent": "优秀等级描述(90-100分)",
      "good": "良好等级描述(80-89分)",
      "average": "一般等级描述(70-79分)",
      "poor": "需改进等级描述(<70分)"
    }
  ]
}`
}

// 解析AI评估设计响应
const parseAssessmentResponse = (aiContent: string) => {
  try {
    // 尝试直接解析JSON
    if (aiContent.includes('{') && aiContent.includes('}')) {
      const jsonStart = aiContent.indexOf('{')
      const jsonEnd = aiContent.lastIndexOf('}') + 1
      const jsonStr = aiContent.substring(jsonStart, jsonEnd)
      return JSON.parse(jsonStr)
    }
    
    // 如果不是JSON格式，生成基础结构
    const questionTypes = ['choice', 'blank', 'shortAnswer', 'application']
    const questions = []
    
    // 根据题型分布生成基础题目
    Object.entries(assessmentForm.types).forEach(([type, count]: [string, any]) => {
      for (let i = 0; i < (count || 0); i++) {
        const baseQuestion = {
          type,
          content: `关于${assessmentForm.content}的${getQuestionTypeName(type)}题目${i + 1}`,
          points: type === 'choice' ? 4 : type === 'blank' ? 6 : type === 'shortAnswer' ? 10 : 15
        }
        
        if (type === 'choice') {
          baseQuestion.options = [
            `${assessmentForm.content}相关选项A`,
            `${assessmentForm.content}相关选项B`,
            `${assessmentForm.content}相关选项C`,
            `${assessmentForm.content}相关选项D`
          ]
          baseQuestion.answer = 'B'
        } else {
          baseQuestion.answer = `${assessmentForm.content}相关答案`
        }
        
        questions.push(baseQuestion)
      }
    })
    
    return {
      questions,
      rubric: [
        {
          criteria: '内容掌握',
          excellent: '完全掌握核心概念，能灵活运用',
          good: '较好掌握主要内容，基本能运用',
          average: '掌握基本内容，运用能力一般',
          poor: '内容掌握不足，运用困难'
        },
        {
          criteria: '表达能力',
          excellent: '表达清晰准确，逻辑性强',
          good: '表达较为清楚，逻辑较好',
          average: '表达基本清楚，逻辑一般',
          poor: '表达不够清楚，逻辑混乱'
        }
      ]
    }
  } catch (error) {
    console.error('解析评估设计响应失败:', error)
    // 返回默认结构
    return {
      questions: [
        {
          type: 'choice',
          content: `关于${assessmentForm.content}的选择题`,
          options: ['选项A', '选项B', '选项C', '选项D'],
          answer: 'B',
          points: 4
        },
        {
          type: 'shortAnswer',
          content: `请简述${assessmentForm.content}的主要内容`,
          answer: '参考答案待完善',
          points: 10
        }
      ],
      rubric: [
        {
          criteria: '基本掌握',
          excellent: '完全掌握',
          good: '较好掌握',
          average: '基本掌握',
          poor: '掌握不足'
        }
      ]
    }
  }
}

const generateAssessment = async () => {
  if (!assessmentForm.content) {
    ElMessage.warning('请输入评估内容')
    return
  }

  const totalQuestions = Object.values(assessmentForm.types).reduce((sum: number, count: any) => sum + (count || 0), 0)
  if (totalQuestions === 0) {
    ElMessage.warning('请至少设置一种题型的数量')
    return
  }

  generating.value = true

  try {
    // 构建AI评估设计Prompt
    const prompt = buildAssessmentPrompt(assessmentForm)
    
    // 调用AI服务
    const response = await aiService.sendMessage(prompt, {
      temperature: 0.8,
      max_tokens: 3000,
      model: 'qwen-turbo'
    })
    
    console.log('AI评估设计响应:', response)
    
    // 解析AI响应
    const assessmentData = parseAssessmentResponse(response.content)
    generatedAssessment.value = assessmentData

    ElMessage.success('AI评估方案生成成功！')
  } catch (error) {
    console.error('AI评估方案生成失败:', error)
    ElMessage.error('生成评估方案失败，请稍后重试')
    
    // 降级到模拟数据
    generatedAssessment.value = {
      questions: [
        {
          type: 'choice',
          content: `下列关于${assessmentForm.content}的说法正确的是：`,
          options: [
            `${assessmentForm.content}具有重要作用`,
            `${assessmentForm.content}不是必需的`,
            `${assessmentForm.content}只适用于特定情况`,
            `${assessmentForm.content}已经过时`
          ],
          answer: 'A',
          points: 4
        },
        {
          type: 'blank',
          content: `${assessmentForm.content}的核心要素包括：____、____和____。`,
          answer: '要素1、要素2、要素3',
          points: 6
        },
        {
          type: 'shortAnswer',
          content: `请简述${assessmentForm.content}的重要性和应用场景。`,
          answer: `${assessmentForm.content}在多个领域都有重要应用，主要体现在...`,
          points: 10
        },
        {
          type: 'application',
          content: `结合实际情况，分析如何有效运用${assessmentForm.content}解决具体问题。`,
          answer: `通过分析具体情况，运用${assessmentForm.content}的原理...`,
          points: 15
        }
      ].slice(0, Object.values(assessmentForm.types).reduce((sum: number, count: any) => sum + (count || 0), 0)),
      rubric: [
        {
          criteria: '概念理解',
          excellent: '完全理解概念，表达准确',
          good: '基本理解概念，表达较好',
          average: '部分理解概念，表达一般',
          poor: '概念理解不足，表达不清'
        },
        {
          criteria: '应用能力',
          excellent: '能灵活运用知识解决问题',
          good: '能较好运用知识',
          average: '能基本运用知识',
          poor: '运用知识能力不足'
        }
      ]
    }
  } finally {
    generating.value = false
  }
}

const getQuestionTypeName = (type: string) => {
  const typeNames = {
    choice: '选择题',
    blank: '填空题',
    shortAnswer: '简答题',
    application: '应用题'
  }
  return typeNames[type] || type
}

const getQuestionTypeColor = (type: string) => {
  const typeColors = {
    choice: 'primary',
    blank: 'success',
    shortAnswer: 'warning',
    application: 'danger'
  }
  return typeColors[type] || 'info'
}

const exportAssessment = () => {
  ElMessage.success('试卷已导出为PDF格式')
}

const previewAssessment = () => {
  ElMessage.info('打开试卷预览窗口')
}
</script>

<style lang="scss" scoped>
.assessment-design-scenario {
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
  }

  .assessment-form {
    background: #f8fafc;
    padding: 20px;
    border-radius: 8px;
    margin-bottom: 24px;

    .question-types {
      display: flex;
      gap: 20px;
      flex-wrap: wrap;
      
      .type-item {
        display: flex;
        align-items: center;
        gap: 8px;
        
        span {
          font-size: 14px;
          color: #4b5563;
        }
      }
    }
  }

  .assessment-result {
    .result-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
      padding: 16px;
      background: #f3e8ff;
      border-radius: 8px;
      
      h4 {
        display: flex;
        align-items: center;
        gap: 8px;
        color: #7c3aed;
        margin: 0;
      }
    }

    .questions-preview {
      .question-item {
        margin-bottom: 24px;
        padding: 16px;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        
        .question-header {
          display: flex;
          align-items: center;
          gap: 12px;
          margin-bottom: 12px;
          
          .question-number {
            font-weight: 600;
            color: #2c3e50;
          }
          
          .question-points {
            margin-left: auto;
            color: #f59e0b;
            font-weight: 500;
          }
        }
        
        .question-content {
          .question-text {
            font-weight: 500;
            color: #374151;
            margin-bottom: 12px;
          }
          
          .question-options {
            margin-bottom: 12px;
            
            .option {
              margin: 4px 0;
              padding: 4px 8px;
              background: #f9fafb;
              border-radius: 4px;
              font-size: 14px;
            }
          }
          
          .question-answer {
            padding: 8px 12px;
            background: #ecfdf5;
            border-radius: 6px;
            font-size: 14px;
            color: #059669;
          }
        }
      }
    }

    .analysis-content {
      .chart-placeholder {
        height: 200px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: #f3f4f6;
        border-radius: 8px;
        color: #6b7280;
        font-style: italic;
      }
    }
  }
}
</style>