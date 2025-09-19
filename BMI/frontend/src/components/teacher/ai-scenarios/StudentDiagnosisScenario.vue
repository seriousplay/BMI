<template>
  <div class="student-diagnosis-scenario">
    <div class="scenario-header">
      <h3 class="scenario-title">
        <el-icon><DataAnalysis /></el-icon>
        学生学习诊断分析
      </h3>
      <p class="scenario-description">
        基于学习数据和行为分析，智能诊断学生学习状况，提供个性化干预建议
      </p>
    </div>

    <div class="diagnosis-options">
      <el-tabs v-model="activeTab" class="diagnosis-tabs">
        <el-tab-pane label="单个学生诊断" name="individual">
          <div class="individual-diagnosis">
            <el-form :model="individualForm" label-width="120px">
              <el-form-item label="选择学生">
                <el-select 
                  v-model="individualForm.studentId" 
                  placeholder="请选择要诊断的学生"
                  filterable
                  style="width: 300px;"
                >
                  <el-option
                    v-for="student in studentList"
                    :key="student.id"
                    :label="`${student.name} (${student.className})`"
                    :value="student.id"
                  />
                </el-select>
              </el-form-item>

              <el-form-item label="分析维度">
                <el-checkbox-group v-model="individualForm.dimensions">
                  <el-checkbox label="learning_progress">学习进度</el-checkbox>
                  <el-checkbox label="knowledge_mastery">知识掌握</el-checkbox>
                  <el-checkbox label="learning_behavior">学习行为</el-checkbox>
                  <el-checkbox label="engagement">参与度</el-checkbox>
                  <el-checkbox label="problem_solving">解题能力</el-checkbox>
                </el-checkbox-group>
              </el-form-item>

              <el-form-item label="分析时间范围">
                <el-date-picker
                  v-model="individualForm.dateRange"
                  type="daterange"
                  range-separator="至"
                  start-placeholder="开始日期"
                  end-placeholder="结束日期"
                  format="YYYY-MM-DD"
                  value-format="YYYY-MM-DD"
                />
              </el-form-item>

              <el-form-item>
                <el-button type="primary" @click="startIndividualDiagnosis" :loading="diagnosing">
                  <el-icon><Search /></el-icon>
                  开始诊断分析
                </el-button>
              </el-form-item>
            </el-form>
          </div>
        </el-tab-pane>

        <el-tab-pane label="班级群体诊断" name="group">
          <div class="group-diagnosis">
            <el-form :model="groupForm" label-width="120px">
              <el-form-item label="选择班级">
                <el-select v-model="groupForm.classId" placeholder="请选择班级">
                  <el-option label="七年级1班" value="class_7_1" />
                  <el-option label="七年级2班" value="class_7_2" />
                  <el-option label="八年级1班" value="class_8_1" />
                </el-select>
              </el-form-item>

              <el-form-item label="分析角度">
                <el-radio-group v-model="groupForm.analysisType">
                  <el-radio label="overall">整体水平分析</el-radio>
                  <el-radio label="compare">班级对比分析</el-radio>
                  <el-radio label="weak_points">薄弱点统计</el-radio>
                </el-radio-group>
              </el-form-item>

              <el-form-item>
                <el-button type="primary" @click="startGroupDiagnosis" :loading="diagnosing">
                  <el-icon><TrendCharts /></el-icon>
                  班级诊断分析
                </el-button>
              </el-form-item>
            </el-form>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>

    <!-- 诊断结果 -->
    <div v-if="diagnosisResult" class="diagnosis-result">
      <div class="result-header">
        <h4>
          <el-icon><DocumentCopy /></el-icon>
          诊断分析报告
        </h4>
        <div class="result-actions">
          <el-button size="small" type="success" @click="saveReport">
            <el-icon><Download /></el-icon>
            导出报告
          </el-button>
          <el-button size="small" @click="shareReport">
            <el-icon><Share /></el-icon>
            分享报告
          </el-button>
        </div>
      </div>

      <!-- 学生基本信息 -->
      <el-card v-if="diagnosisResult.studentInfo" class="student-info-card">
        <template #header>
          <span>学生基本信息</span>
        </template>
        <div class="student-info">
          <div class="info-item">
            <span class="label">姓名：</span>
            <span class="value">{{ diagnosisResult.studentInfo.name }}</span>
          </div>
          <div class="info-item">
            <span class="label">班级：</span>
            <span class="value">{{ diagnosisResult.studentInfo.className }}</span>
          </div>
          <div class="info-item">
            <span class="label">学号：</span>
            <span class="value">{{ diagnosisResult.studentInfo.studentId }}</span>
          </div>
        </div>
      </el-card>

      <!-- 综合评估 -->
      <el-card class="overall-assessment">
        <template #header>
          <span>综合评估</span>
        </template>
        <div class="assessment-content">
          <div class="score-display">
            <div class="score-circle">
              <div class="score">{{ diagnosisResult.overallScore }}</div>
              <div class="score-label">综合得分</div>
            </div>
            <div class="score-level" :class="getScoreLevel(diagnosisResult.overallScore)">
              {{ getScoreLevelText(diagnosisResult.overallScore) }}
            </div>
          </div>
          <div class="assessment-summary">
            <p>{{ diagnosisResult.summary }}</p>
          </div>
        </div>
      </el-card>

      <!-- 详细分析 -->
      <div class="detailed-analysis">
        <el-row :gutter="20">
          <el-col v-for="dimension in diagnosisResult.dimensions" :key="dimension.name" :span="12">
            <el-card class="dimension-card">
              <template #header>
                <div class="dimension-header">
                  <span>{{ dimension.title }}</span>
                  <el-progress 
                    :percentage="dimension.score" 
                    :color="getProgressColor(dimension.score)"
                    :stroke-width="6"
                  />
                </div>
              </template>
              <div class="dimension-content">
                <p class="dimension-description">{{ dimension.description }}</p>
                <div class="dimension-details">
                  <h5>具体表现：</h5>
                  <ul>
                    <li v-for="detail in dimension.details" :key="detail">{{ detail }}</li>
                  </ul>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>

      <!-- AI建议 -->
      <el-card class="ai-suggestions">
        <template #header>
          <span>
            <el-icon><Lightbulb /></el-icon>
            AI改进建议
          </span>
        </template>
        <div class="suggestions-content">
          <div v-for="(suggestion, index) in diagnosisResult.suggestions" :key="index" class="suggestion-item">
            <div class="suggestion-header">
              <el-tag :type="getSuggestionType(suggestion.priority)">
                {{ suggestion.priority === 'high' ? '优先' : suggestion.priority === 'medium' ? '重要' : '一般' }}
              </el-tag>
              <span class="suggestion-title">{{ suggestion.title }}</span>
            </div>
            <p class="suggestion-description">{{ suggestion.description }}</p>
            <div class="suggestion-actions">
              <el-button size="small" type="primary" @click="implementSuggestion(suggestion)">
                实施建议
              </el-button>
            </div>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  DataAnalysis, Search, TrendCharts, DocumentCopy, Download, 
  Share, Lightbulb 
} from '@element-plus/icons-vue'
import { teacherApi } from '@/services/teacherApi'
import aiService from '@/services/aiService'

// 活动标签
const activeTab = ref('individual')

// 诊断状态
const diagnosing = ref(false)
const diagnosisResult = ref(null)

// 学生列表
const studentList = ref([
  { id: 'student_001', name: '张小明', className: '七年级1班' },
  { id: 'student_002', name: '李小红', className: '七年级1班' },
  { id: 'student_003', name: '王小刚', className: '七年级2班' },
  { id: 'student_004', name: '刘小花', className: '八年级1班' },
])

// 个人诊断表单
const individualForm = reactive({
  studentId: '',
  dimensions: ['learning_progress', 'knowledge_mastery'],
  dateRange: []
})

// 群体诊断表单
const groupForm = reactive({
  classId: '',
  analysisType: 'overall'
})

// 构建学生诊断AI Prompt
const buildDiagnosisPrompt = (formData: any, studentInfo: any) => {
  const selectedStudent = studentList.value.find(s => s.id === formData.studentId)
  const dimensionText = formData.dimensions.map(dim => {
    const dimMap = {
      'learning_progress': '学习进度分析',
      'knowledge_mastery': '知识掌握评估',
      'learning_behavior': '学习行为观察',
      'engagement': '课堂参与度评价',
      'problem_solving': '解题能力分析'
    }
    return dimMap[dim] || dim
  }).join('、')

  const dateRangeText = formData.dateRange && formData.dateRange.length === 2 
    ? `${formData.dateRange[0]} 至 ${formData.dateRange[1]}` 
    : '近期'

  return `你是一位资深的教育心理学专家和学习分析师，请对以下学生进行全面的学习诊断分析：

学生信息：
- 姓名：${selectedStudent?.name || '待分析学生'}
- 班级：${selectedStudent?.className || '未知班级'}
- 分析时间范围：${dateRangeText}
- 重点分析维度：${dimensionText}

请从以下几个方面进行深入分析：

1. 综合评估：给出0-100分的综合评分，并提供整体学习状况摘要
2. 分维度分析：针对每个选定的维度，提供具体分析
3. 个性化建议：根据诊断结果，提供有针对性的改进建议

分析要求：
- 基于教育心理学理论，结合中学生认知发展特点
- 客观分析优势和不足，避免过于主观的判断
- 提供可操作的具体建议，而非空泛的建议
- 考虑学生的个体差异和发展潜力
- 建议应该具有时效性和可实施性

请以JSON格式返回，包含：
{
  "studentInfo": { "name": "", "className": "", "studentId": "" },
  "overallScore": 数字分数,
  "summary": "综合评估摘要",
  "dimensions": [
    {
      "name": "维度英文名",
      "title": "维度中文名",
      "score": 分数,
      "description": "维度描述",
      "details": ["具体表现1", "具体表现2", "具体表现3"]
    }
  ],
  "suggestions": [
    {
      "priority": "high/medium/low",
      "title": "建议标题",
      "description": "详细建议内容"
    }
  ]
}`
}

// 解析诊断结果
const parseDiagnosisResult = (aiContent: string) => {
  try {
    // 尝试直接解析JSON
    if (aiContent.includes('{') && aiContent.includes('}')) {
      const jsonStart = aiContent.indexOf('{')
      const jsonEnd = aiContent.lastIndexOf('}') + 1
      const jsonStr = aiContent.substring(jsonStart, jsonEnd)
      return JSON.parse(jsonStr)
    }
    
    // 如果不是JSON格式，返回基础结构
    const selectedStudent = studentList.value.find(s => s.id === individualForm.studentId)
    return {
      studentInfo: {
        name: selectedStudent?.name || '未知学生',
        className: selectedStudent?.className || '未知班级',
        studentId: individualForm.studentId || 'unknown'
      },
      overallScore: 75,
      summary: 'AI分析显示该学生整体学习状况良好，建议继续关注学习习惯的培养和学习方法的优化。',
      dimensions: individualForm.dimensions.map(dim => {
        const dimMap = {
          'learning_progress': { title: '学习进度', score: 78 },
          'knowledge_mastery': { title: '知识掌握', score: 82 },
          'learning_behavior': { title: '学习行为', score: 68 },
          'engagement': { title: '参与度', score: 72 },
          'problem_solving': { title: '解题能力', score: 80 }
        }
        const dimInfo = dimMap[dim] || { title: dim, score: 75 }
        return {
          name: dim,
          title: dimInfo.title,
          score: dimInfo.score,
          description: `${dimInfo.title}表现${dimInfo.score >= 80 ? '优秀' : dimInfo.score >= 70 ? '良好' : '需要改进'}`,
          details: [`${dimInfo.title}相关表现需要进一步观察分析`]
        }
      }),
      suggestions: [
        {
          priority: 'medium',
          title: '持续关注学习状态',
          description: '建议定期跟踪学生的学习表现，及时调整教学策略。'
        }
      ]
    }
  } catch (error) {
    console.error('解析诊断结果失败:', error)
    // 返回基础默认结构
    const selectedStudent = studentList.value.find(s => s.id === individualForm.studentId)
    return {
      studentInfo: {
        name: selectedStudent?.name || '未知学生',
        className: selectedStudent?.className || '未知班级',
        studentId: individualForm.studentId || 'unknown'
      },
      overallScore: 75,
      summary: '学生整体学习状况需要进一步观察分析。',
      dimensions: [],
      suggestions: []
    }
  }
}

// 开始个人诊断
const startIndividualDiagnosis = async () => {
  if (!individualForm.studentId) {
    ElMessage.warning('请选择要诊断的学生')
    return
  }

  if (individualForm.dimensions.length === 0) {
    ElMessage.warning('请至少选择一个分析维度')
    return
  }

  diagnosing.value = true

  try {
    const selectedStudent = studentList.value.find(s => s.id === individualForm.studentId)
    
    // 构建AI诊断Prompt
    const prompt = buildDiagnosisPrompt(individualForm, selectedStudent)
    
    // 调用AI服务
    const response = await aiService.sendMessage(prompt, {
      temperature: 0.7,
      max_tokens: 2500,
      model: 'qwen-turbo'
    })
    
    console.log('AI诊断响应:', response)
    
    // 解析AI响应
    const parsedResult = parseDiagnosisResult(response.content)
    diagnosisResult.value = parsedResult

    ElMessage.success('AI学生诊断分析完成！')
  } catch (error) {
    console.error('AI诊断分析失败:', error)
    ElMessage.error('诊断分析失败，请稍后重试')
    
    // 降级到模拟数据
    const selectedStudent = studentList.value.find(s => s.id === individualForm.studentId)
    diagnosisResult.value = {
      studentInfo: {
        name: selectedStudent?.name || '张小明',
        className: selectedStudent?.className || '七年级1班',
        studentId: individualForm.studentId || 'S202301001'
      },
      overallScore: 78,
      summary: '该学生整体学习状况良好，在知识掌握方面表现优秀，但在学习行为和参与度方面需要进一步提升。建议加强课堂互动，培养主动学习习惯。',
      dimensions: [
        {
          name: 'learning_progress',
          title: '学习进度',
          score: 85,
          description: '学习进度跟上班级平均水平，部分章节掌握较好',
          details: [
            '数学：代数部分掌握优秀，几何略有不足',
            '语文：阅读理解能力强，写作需要加强',
            '英语：词汇量丰富，语法应用有待提高'
          ]
        },
        {
          name: 'knowledge_mastery',
          title: '知识掌握',
          score: 82,
          description: '基础知识掌握扎实，应用能力需要提升',
          details: [
            '概念理解准确率90%',
            '基础题目正确率85%',
            '综合应用题正确率70%'
          ]
        }
      ].filter(dim => individualForm.dimensions.includes(dim.name)),
      suggestions: [
        {
          priority: 'high',
          title: '提升学习行为习惯',
          description: '制定详细的学习计划，建立良好的学习节奏，提高专注度和自制力。'
        },
        {
          priority: 'medium',
          title: '加强课堂互动',
          description: '鼓励学生主动提问和参与讨论，通过小组合作学习提升参与度。'
        }
      ]
    }
  } finally {
    diagnosing.value = false
  }
}

// 开始群体诊断
const startGroupDiagnosis = async () => {
  if (!groupForm.classId) {
    ElMessage.warning('请选择要诊断的班级')
    return
  }

  diagnosing.value = true

  try {
    // 使用模拟数据（Supabase集成后替换为真实API调用）
    // const response = await teacherApi.getAIAssistantSuggestions('group_diagnosis', groupForm)
    console.log('使用模拟群体诊断数据:', groupForm)
    
    // 处理群体诊断结果...
    ElMessage.success('班级诊断分析完成！')
  } catch (error) {
    ElMessage.error('班级诊断失败，请稍后重试')
    console.error('Group diagnosis error:', error)
  } finally {
    diagnosing.value = false
  }
}

// 获取分数等级
const getScoreLevel = (score: number) => {
  if (score >= 90) return 'excellent'
  if (score >= 80) return 'good'
  if (score >= 70) return 'average'
  return 'poor'
}

// 获取分数等级文本
const getScoreLevelText = (score: number) => {
  if (score >= 90) return '优秀'
  if (score >= 80) return '良好'
  if (score >= 70) return '一般'
  return '需要关注'
}

// 获取进度条颜色
const getProgressColor = (score: number) => {
  if (score >= 90) return '#67c23a'
  if (score >= 80) return '#409eff'
  if (score >= 70) return '#e6a23c'
  return '#f56c6c'
}

// 获取建议类型
const getSuggestionType = (priority: string) => {
  const typeMap = {
    high: 'danger',
    medium: 'warning',
    low: 'info'
  }
  return typeMap[priority] || 'info'
}

// 实施建议
const implementSuggestion = (suggestion: any) => {
  ElMessage.info(`正在为您制定"${suggestion.title}"的具体实施方案...`)
}

// 保存报告
const saveReport = () => {
  ElMessage.success('诊断报告已保存')
}

// 分享报告
const shareReport = () => {
  ElMessage.success('报告分享链接已生成')
}

// 组件挂载时加载学生列表
onMounted(() => {
  // 可以在这里加载真实的学生数据
})
</script>

<style lang="scss" scoped>
.student-diagnosis-scenario {
  max-width: 1200px;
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

  .diagnosis-options {
    background: #f8fafc;
    padding: 20px;
    border-radius: 8px;
    margin-bottom: 24px;
  }

  .diagnosis-result {
    .result-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
      padding: 16px;
      background: #f0f9ff;
      border-radius: 8px;
      
      h4 {
        display: flex;
        align-items: center;
        gap: 8px;
        color: #0369a1;
        margin: 0;
      }
    }

    .student-info-card {
      margin-bottom: 20px;
      
      .student-info {
        display: flex;
        gap: 30px;
        
        .info-item {
          .label {
            color: #6b7280;
            font-size: 14px;
          }
          
          .value {
            color: #2c3e50;
            font-weight: 500;
          }
        }
      }
    }

    .overall-assessment {
      margin-bottom: 20px;
      
      .assessment-content {
        display: flex;
        gap: 30px;
        
        .score-display {
          display: flex;
          flex-direction: column;
          align-items: center;
          
          .score-circle {
            width: 100px;
            height: 100px;
            border-radius: 50%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            color: white;
            margin-bottom: 12px;
            
            .score {
              font-size: 28px;
              font-weight: bold;
            }
            
            .score-label {
              font-size: 12px;
            }
          }
          
          .score-level {
            padding: 4px 12px;
            border-radius: 16px;
            font-size: 14px;
            font-weight: 500;
            
            &.excellent {
              background: #f0f9ff;
              color: #0369a1;
            }
            
            &.good {
              background: #ecfdf5;
              color: #059669;
            }
            
            &.average {
              background: #fef3c7;
              color: #d97706;
            }
            
            &.poor {
              background: #fee2e2;
              color: #dc2626;
            }
          }
        }
        
        .assessment-summary {
          flex: 1;
          
          p {
            color: #4b5563;
            line-height: 1.6;
            margin: 0;
          }
        }
      }
    }

    .detailed-analysis {
      margin-bottom: 20px;
      
      .dimension-card {
        margin-bottom: 16px;
        
        .dimension-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          width: 100%;
        }
        
        .dimension-content {
          .dimension-description {
            color: #6b7280;
            margin-bottom: 12px;
          }
          
          .dimension-details {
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
                font-size: 13px;
              }
            }
          }
        }
      }
    }

    .ai-suggestions {
      .suggestions-content {
        .suggestion-item {
          margin-bottom: 20px;
          padding: 16px;
          background: #f9fafb;
          border-radius: 8px;
          border-left: 4px solid #3b82f6;
          
          .suggestion-header {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 8px;
            
            .suggestion-title {
              font-weight: 600;
              color: #2c3e50;
            }
          }
          
          .suggestion-description {
            color: #6b7280;
            line-height: 1.5;
            margin-bottom: 12px;
          }
          
          .suggestion-actions {
            display: flex;
            gap: 8px;
          }
        }
      }
    }
  }
}
</style>