<template>
  <div class="differentiation-scenario">
    <div class="scenario-header">
      <h3 class="scenario-title">
        <el-icon><Grid /></el-icon>
        智能分层教学助手
      </h3>
      <p class="scenario-description">
        基于学生能力差异，智能生成分层教学方案，实现个性化教学
      </p>
    </div>

    <div class="differentiation-form">
      <el-form :model="differentiationForm" label-width="120px">
        <el-form-item label="教学内容">
          <el-input 
            v-model="differentiationForm.topic" 
            placeholder="请输入本次分层教学的主题"
            clearable
          />
        </el-form-item>

        <el-form-item label="学生分层">
          <el-radio-group v-model="differentiationForm.layerType">
            <el-radio label="ability">按能力分层</el-radio>
            <el-radio label="interest">按兴趣分层</el-radio>
            <el-radio label="learning_style">按学习方式分层</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item label="分层数量">
          <el-select v-model="differentiationForm.layerCount" placeholder="选择分层数量">
            <el-option label="2层（基础/提高）" value="2" />
            <el-option label="3层（基础/中等/提高）" value="3" />
            <el-option label="4层（入门/基础/中等/提高）" value="4" />
          </el-select>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="generateDifferentiationPlan" :loading="generating">
            <el-icon><MagicStick /></el-icon>
            生成分层方案
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <div v-if="generatedPlan" class="differentiation-plan">
      <h4>分层教学方案</h4>
      <el-row :gutter="20">
        <el-col v-for="layer in generatedPlan.layers" :key="layer.name" :span="8">
          <el-card class="layer-card">
            <template #header>
              <div class="layer-header">
                <span class="layer-name">{{ layer.name }}</span>
                <el-tag :type="layer.type">{{ layer.description }}</el-tag>
              </div>
            </template>
            <div class="layer-content">
              <div class="objectives">
                <h5>学习目标：</h5>
                <ul>
                  <li v-for="objective in layer.objectives" :key="objective">{{ objective }}</li>
                </ul>
              </div>
              <div class="activities">
                <h5>教学活动：</h5>
                <ul>
                  <li v-for="activity in layer.activities" :key="activity">{{ activity }}</li>
                </ul>
              </div>
              <div class="resources">
                <h5>学习资源：</h5>
                <ul>
                  <li v-for="resource in layer.resources" :key="resource">{{ resource }}</li>
                </ul>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { Grid, MagicStick } from '@element-plus/icons-vue'
import aiService from '@/services/aiService'

const generating = ref(false)
const generatedPlan = ref(null)

const differentiationForm = reactive({
  topic: '',
  layerType: 'ability',
  layerCount: '3'
})

// 构建差异化教学Prompt
const buildDifferentiationPrompt = (formData: any) => {
  const layerTypeText = {
    'ability': '能力水平',
    'interest': '学习兴趣',
    'learning_style': '学习方式偏好'
  }[formData.layerType] || '能力水平'

  const layerCountText = {
    '2': '两个层次（基础层、提高层）',
    '3': '三个层次（基础层、中等层、提高层）',
    '4': '四个层次（入门层、基础层、中等层、提高层）'
  }[formData.layerCount] || '三个层次'

  return `你是一位资深的分层教学专家，请为以下教学内容设计差异化教学方案：

教学内容：${formData.topic}
分层依据：按${layerTypeText}进行分层
分层结构：${layerCountText}

请设计详细的分层教学方案，包含：

1. 每个层次的具体定位和特色
2. 针对性的学习目标设定
3. 适合的教学活动设计
4. 相应的学习资源配置

设计要求：
- 体现因材施教的教育理念
- 确保不同层次学生都能获得适合的挑战
- 避免标签化，注重激发学生潜力
- 提供可操作的具体实施建议
- 考虑层次间的衔接和流动性
- 确保教学质量的整体提升

请以JSON格式返回，格式如下：
{
  "layers": [
    {
      "name": "层次名称",
      "type": "info/warning/success",
      "description": "层次描述",
      "objectives": ["学习目标1", "学习目标2", "学习目标3"],
      "activities": ["教学活动1", "教学活动2", "教学活动3"],
      "resources": ["学习资源1", "学习资源2", "学习资源3"]
    }
  ]
}`
}

// 解析AI差异化教学响应
const parseDifferentiationResponse = (aiContent: string) => {
  try {
    // 尝试直接解析JSON
    if (aiContent.includes('{') && aiContent.includes('}')) {
      const jsonStart = aiContent.indexOf('{')
      const jsonEnd = aiContent.lastIndexOf('}') + 1
      const jsonStr = aiContent.substring(jsonStart, jsonEnd)
      return JSON.parse(jsonStr)
    }
    
    // 如果不是JSON格式，生成基础结构
    const layerCount = parseInt(differentiationForm.layerCount)
    const layerConfigs = [
      { name: '入门层', type: 'info', desc: '适合零基础学生' },
      { name: '基础层', type: 'info', desc: '注重基础概念理解' },
      { name: '中等层', type: 'warning', desc: '加强应用能力培养' },
      { name: '提高层', type: 'success', desc: '培养创新思维' }
    ]
    
    const selectedLayers = layerConfigs.slice(-layerCount)
    
    return {
      layers: selectedLayers.map(config => ({
        name: config.name,
        type: config.type,
        description: config.desc,
        objectives: [
          `掌握${differentiationForm.topic}的${config.name}知识点`,
          `发展相应的学习能力`,
          `建立学习信心`
        ],
        activities: [
          `${config.name}导向的教学活动`,
          '小组合作学习',
          '个性化练习'
        ],
        resources: [
          `${config.name}学习材料`,
          '多媒体资源',
          '评价工具'
        ]
      }))
    }
  } catch (error) {
    console.error('解析差异化教学响应失败:', error)
    // 返回默认结构
    return {
      layers: [
        {
          name: '基础层',
          type: 'info',
          description: '注重基础概念理解',
          objectives: ['理解基本概念', '掌握基础方法', '完成简单练习'],
          activities: ['概念讲解', '基础练习', '小组讨论'],
          resources: ['基础练习册', '概念图', '视频教程']
        },
        {
          name: '提高层',
          type: 'warning',
          description: '加强应用能力培养',
          objectives: ['熟练掌握方法', '解决实际问题', '拓展应用'],
          activities: ['案例分析', '问题解决', '探究学习'],
          resources: ['综合练习', '案例库', '在线资源']
        }
      ]
    }
  }
}

const generateDifferentiationPlan = async () => {
  if (!differentiationForm.topic) {
    ElMessage.warning('请输入教学内容')
    return
  }

  generating.value = true

  try {
    // 构建AI Prompt
    const prompt = buildDifferentiationPrompt(differentiationForm)
    
    // 调用AI服务
    const response = await aiService.sendMessage(prompt, {
      temperature: 0.7,
      max_tokens: 2000,
      model: 'qwen-turbo'
    })
    
    console.log('AI差异化教学响应:', response)
    
    // 解析AI响应
    const planData = parseDifferentiationResponse(response.content)
    generatedPlan.value = planData

    ElMessage.success('AI分层教学方案生成成功！')
  } catch (error) {
    console.error('AI分层教学方案生成失败:', error)
    ElMessage.error('生成方案失败，请稍后重试')
    
    // 降级到模拟数据
    const layerCount = parseInt(differentiationForm.layerCount)
    const allLayers = [
      {
        name: '基础层',
        type: 'info',
        description: '注重基础概念理解',
        objectives: ['理解基本概念', '掌握基础方法', '完成简单练习'],
        activities: ['概念讲解', '基础练习', '小组讨论'],
        resources: ['基础练习册', '概念图', '视频教程']
      },
      {
        name: '中等层',
        type: 'warning',
        description: '强化理解和应用',
        objectives: ['深化概念理解', '提升应用能力', '解决中等难度问题'],
        activities: ['案例学习', '应用练习', '合作探究'],
        resources: ['应用案例', '练习题库', '互动工具']
      },
      {
        name: '提高层',
        type: 'success',
        description: '培养创新思维',
        objectives: ['创新应用', '深度理解', '自主探索'],
        activities: ['项目学习', '研究性学习', '同伴教学'],
        resources: ['拓展材料', '研究工具', '专家资源']
      },
      {
        name: '拓展层',
        type: 'success',
        description: '挑战性学习',
        objectives: ['挑战高难度', '领导学习', '创造新知'],
        activities: ['独立研究', '创新项目', '学术交流'],
        resources: ['前沿资料', '专业工具', '导师指导']
      }
    ]
    
    generatedPlan.value = {
      layers: allLayers.slice(0, layerCount)
    }
  } finally {
    generating.value = false
  }
}
</script>

<style lang="scss" scoped>
.differentiation-scenario {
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

  .differentiation-form {
    background: #f8fafc;
    padding: 20px;
    border-radius: 8px;
    margin-bottom: 24px;
  }

  .differentiation-plan {
    .layer-card {
      margin-bottom: 16px;
      
      .layer-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        
        .layer-name {
          font-weight: 600;
          color: #2c3e50;
        }
      }
      
      .layer-content {
        h5 {
          color: #4b5563;
          font-size: 14px;
          margin-bottom: 8px;
          margin-top: 16px;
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
</style>