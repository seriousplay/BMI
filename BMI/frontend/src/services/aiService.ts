/**
 * AI服务 - 为教师Dashboard提供智能化功能
 * 集成多种LLM提供商: GPT-4, Claude-3, 文心一言, 通义千问
 */

// LLM提供商配置
export interface LLMProvider {
  id: string
  name: string
  model: string
  apiUrl: string
  maxTokens: number
  temperature: number
}

// 消息接口
export interface ChatMessage {
  id: string
  role: 'system' | 'user' | 'assistant'
  content: string
  timestamp: number
  attachments?: Array<{
    type: 'image' | 'file' | 'audio'
    url: string
    name: string
    size?: number
  }>
}

// AI回复接口
export interface AIResponse {
  id: string
  message: string
  suggestions?: string[]
  resources?: Array<{
    title: string
    type: string
    url: string
  }>
  followUpQuestions?: string[]
  metadata?: {
    model: string
    tokens: number
    cost: number
    processingTime: number
  }
}

// 支持的场景类型
export type AIScenario = 
  | 'lesson_planning' 
  | 'student_guidance' 
  | 'content_creation' 
  | 'assessment'
  | 'general_chat'
  | 'curriculum_design'
  | 'behavior_analysis'

export interface AIRecommendation {
  id: string
  type: 'teaching' | 'content' | 'intervention'
  title: string
  description: string
  priority: 'high' | 'medium' | 'low'
  confidence: number
  impact: string
  actionItems: string[]
  targetStudents?: string[]
  expectedImprovement?: string
  studentsCount?: number
}

export interface StudentInsight {
  studentId: string
  name: string
  strengths: string[]
  improvements: string[]
  learningPattern: string
  recommendedActions: string[]
  riskLevel: 'low' | 'medium' | 'high'
}

export interface TeachingInsight {
  metric: string
  current: number
  trend: number
  benchmark: number
  analysis: string
  suggestions: string[]
}

export interface LearningPatternAnalysis {
  timePattern: {
    peakHours: string[]
    averageDuration: number
    consistencyScore: number
  }
  engagementPattern: {
    highEngagementTopics: string[]
    lowEngagementTopics: string[]
    improvementTrend: number
  }
  performancePattern: {
    strongSubjects: string[]
    weakSubjects: string[]
    learningVelocity: number
  }
}

class AIService {
  private baseUrl = 'http://localhost:8001/api/ai'
  private proxyUrl = 'http://localhost:8001'
  private useProxy = true
  private currentProvider: string = 'qianwen'
  private conversationHistory: Map<string, ChatMessage[]> = new Map()
  
  // LLM提供商配置
  private providers: Map<string, LLMProvider> = new Map([
    ['gpt-4', {
      id: 'gpt-4',
      name: 'GPT-4',
      model: 'gpt-4-turbo-preview',
      apiUrl: 'https://api.openai.com/v1/chat/completions',
      maxTokens: 4096,
      temperature: 0.7
    }],
    ['claude-3', {
      id: 'claude-3',
      name: 'Claude-3',
      model: 'claude-3-sonnet-20240229',
      apiUrl: 'https://api.anthropic.com/v1/messages',
      maxTokens: 4096,
      temperature: 0.7
    }],
    ['wenxin', {
      id: 'wenxin',
      name: '文心一言',
      model: 'ERNIE-Bot-turbo',
      apiUrl: 'https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/eb-instant',
      maxTokens: 2048,
      temperature: 0.7
    }],
    ['qianwen', {
      id: 'qianwen',
      name: '通义千问',
      model: 'qwen-turbo',
      apiUrl: 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation',
      maxTokens: 2048,
      temperature: 0.7
    }],
    ['deepseek', {
      id: 'deepseek',
      name: 'DeepSeek',
      model: 'deepseek-chat',
      apiUrl: 'https://api.deepseek.com/v1/chat/completions',
      maxTokens: 4096,
      temperature: 0.7
    }]
  ])

  /**
   * 设置当前LLM提供商
   */
  setProvider(providerId: string): void {
    if (this.providers.has(providerId)) {
      this.currentProvider = providerId
    } else {
      console.warn(`未知的LLM提供商: ${providerId}`)
    }
  }

  /**
   * 获取可用的LLM提供商列表
   */
  getAvailableProviders(): LLMProvider[] {
    return Array.from(this.providers.values())
  }

  /**
   * 获取当前提供商
   */
  getCurrentProvider(): LLMProvider | undefined {
    return this.providers.get(this.currentProvider)
  }

  /**
   * 发送消息到LLM
   */
  async sendMessage(
    message: string,
    context: {
      scenario?: AIScenario
      conversationId?: string
      systemPrompt?: string
      attachments?: Array<{
        type: 'image' | 'file' | 'audio'
        url: string
        name: string
      }>
    } = {}
  ): Promise<AIResponse> {
    try {
      const provider = this.getCurrentProvider()
      if (!provider) {
        throw new Error('未设置LLM提供商')
      }

      const conversationId = context.conversationId || 'default'
      const messages = this.getConversationHistory(conversationId)

      // 构建系统提示词
      const systemPrompt = this.buildSystemPrompt(context.scenario, context.systemPrompt)
      
      // 添加新用户消息
      const userMessage: ChatMessage = {
        id: `msg-${Date.now()}`,
        role: 'user',
        content: message,
        timestamp: Date.now(),
        attachments: context.attachments
      }

      messages.push(userMessage)
      this.conversationHistory.set(conversationId, messages)

      // 调用LLM API
      const response = await this.callLLMAPI(provider, messages, systemPrompt)
      
      // 添加助手回复到对话历史
      const assistantMessage: ChatMessage = {
        id: `msg-${Date.now()}-assistant`,
        role: 'assistant',
        content: response.message,
        timestamp: Date.now()
      }

      messages.push(assistantMessage)
      this.conversationHistory.set(conversationId, messages)

      return response
    } catch (error) {
      console.error('发送消息失败:', error)
      return {
        id: `error-${Date.now()}`,
        message: '抱歉，我现在无法处理您的请求。请稍后再试。',
        suggestions: [],
        resources: [],
        followUpQuestions: []
      }
    }
  }

  /**
   * 调用LLM API
   */
  private async callLLMAPI(
    provider: LLMProvider,
    messages: ChatMessage[],
    systemPrompt: string
  ): Promise<AIResponse> {
    const startTime = Date.now()

    try {
      // 优先使用代理服务器
      if (this.useProxy && ['qianwen', 'deepseek'].includes(provider.id)) {
        return await this.callProxyAPI(provider, messages, systemPrompt)
      }

      switch (provider.id) {
        case 'gpt-4':
          return await this.callOpenAI(provider, messages, systemPrompt)
        case 'claude-3':
          return await this.callAnthropic(provider, messages, systemPrompt)
        case 'wenxin':
          return await this.callBaidu(provider, messages, systemPrompt)
        case 'qianwen':
          return await this.callAliyun(provider, messages, systemPrompt)
        case 'deepseek':
          return await this.callDeepSeek(provider, messages, systemPrompt)
        default:
          throw new Error(`不支持的提供商: ${provider.id}`)
      }
    } catch (error) {
      console.warn(`${provider.name} API调用失败: ${error}`)
      
      // 尝试切换到其他可用的提供商
      if (provider.id === 'gpt-4') {
        console.log('切换到通义千问...')
        const fallbackProvider = this.providers.get('qianwen')
        if (fallbackProvider) {
          try {
            return await this.callAliyun(fallbackProvider, messages, systemPrompt)
          } catch (fallbackError) {
            console.warn('通义千问也失败，切换到DeepSeek...')
            const deepseekProvider = this.providers.get('deepseek')
            if (deepseekProvider) {
              try {
                return await this.callDeepSeek(deepseekProvider, messages, systemPrompt)
              } catch (deepseekError) {
                console.warn('所有API都失败，使用本地处理')
              }
            }
          }
        }
      } else if (provider.id === 'qianwen') {
        console.log('通义千问失败，切换到DeepSeek...')
        const deepseekProvider = this.providers.get('deepseek')
        if (deepseekProvider) {
          try {
            return await this.callDeepSeek(deepseekProvider, messages, systemPrompt)
          } catch (deepseekError) {
            console.warn('所有国内API都失败，使用本地处理')
          }
        }
      }
      
      // 最终回退到本地处理
      return this.fallbackToLocal(messages, systemPrompt, provider)
    }
  }

  /**
   * OpenAI API调用
   */
  private async callOpenAI(
    provider: LLMProvider,
    messages: ChatMessage[],
    systemPrompt: string
  ): Promise<AIResponse> {
    const apiKey = import.meta.env.VITE_OPENAI_API_KEY || 'your-openai-api-key'
    
    const requestMessages = [
      { role: 'system', content: systemPrompt },
      ...messages.map(msg => ({
        role: msg.role,
        content: msg.content
      }))
    ]

    const response = await fetch(provider.apiUrl, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        model: provider.model,
        messages: requestMessages,
        max_tokens: provider.maxTokens,
        temperature: provider.temperature
      })
    })

    if (!response.ok) {
      throw new Error(`OpenAI API错误: ${response.statusText}`)
    }

    const data = await response.json()
    const message = data.choices[0]?.message?.content || '抱歉，我无法生成回复。'

    return {
      id: `openai-${Date.now()}`,
      message,
      metadata: {
        model: provider.model,
        tokens: data.usage?.total_tokens || 0,
        cost: this.calculateCost('gpt-4', data.usage?.total_tokens || 0),
        processingTime: Date.now() - Date.now()
      }
    }
  }

  /**
   * Anthropic API调用
   */
  private async callAnthropic(
    provider: LLMProvider,
    messages: ChatMessage[],
    systemPrompt: string
  ): Promise<AIResponse> {
    const apiKey = import.meta.env.VITE_ANTHROPIC_API_KEY || 'your-anthropic-api-key'
    
    const response = await fetch(provider.apiUrl, {
      method: 'POST',
      headers: {
        'x-api-key': apiKey,
        'Content-Type': 'application/json',
        'anthropic-version': '2023-06-01'
      },
      body: JSON.stringify({
        model: provider.model,
        max_tokens: provider.maxTokens,
        system: systemPrompt,
        messages: messages.map(msg => ({
          role: msg.role === 'assistant' ? 'assistant' : 'user',
          content: msg.content
        }))
      })
    })

    if (!response.ok) {
      throw new Error(`Anthropic API错误: ${response.statusText}`)
    }

    const data = await response.json()
    const message = data.content[0]?.text || '抱歉，我无法生成回复。'

    return {
      id: `claude-${Date.now()}`,
      message,
      metadata: {
        model: provider.model,
        tokens: data.usage?.input_tokens + data.usage?.output_tokens || 0,
        cost: this.calculateCost('claude-3', data.usage?.input_tokens + data.usage?.output_tokens || 0),
        processingTime: Date.now() - Date.now()
      }
    }
  }

  /**
   * 百度文心一言API调用
   */
  private async callBaidu(
    provider: LLMProvider,
    messages: ChatMessage[],
    systemPrompt: string
  ): Promise<AIResponse> {
    // 百度API需要access_token，这里简化处理
    const accessToken = import.meta.env.VITE_BAIDU_ACCESS_TOKEN || 'your-baidu-access-token'
    
    const requestMessages = messages.map(msg => ({
      role: msg.role,
      content: msg.content
    }))

    const response = await fetch(`${provider.apiUrl}?access_token=${accessToken}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        messages: requestMessages,
        system: systemPrompt,
        temperature: provider.temperature
      })
    })

    if (!response.ok) {
      throw new Error(`百度API错误: ${response.statusText}`)
    }

    const data = await response.json()
    const message = data.result || '抱歉，我无法生成回复。'

    return {
      id: `wenxin-${Date.now()}`,
      message,
      metadata: {
        model: provider.model,
        tokens: data.usage?.total_tokens || 0,
        cost: this.calculateCost('wenxin', data.usage?.total_tokens || 0),
        processingTime: Date.now() - Date.now()
      }
    }
  }

  /**
   * 阿里云通义千问API调用
   */
  private async callAliyun(
    provider: LLMProvider,
    messages: ChatMessage[],
    systemPrompt: string
  ): Promise<AIResponse> {
    const apiKey = import.meta.env.VITE_DASHSCOPE_API_KEY || import.meta.env.VITE_ALIYUN_API_KEY || 'your-aliyun-api-key'
    
    const response = await fetch(provider.apiUrl, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        model: provider.model,
        input: {
          messages: [
            { role: 'system', content: systemPrompt },
            ...messages.map(msg => ({
              role: msg.role,
              content: msg.content
            }))
          ]
        },
        parameters: {
          max_tokens: provider.maxTokens,
          temperature: provider.temperature
        }
      })
    })

    if (!response.ok) {
      throw new Error(`阿里云API错误: ${response.statusText}`)
    }

    const data = await response.json()
    const message = data.output?.text || '抱歉，我无法生成回复。'

    return {
      id: `qianwen-${Date.now()}`,
      message,
      metadata: {
        model: provider.model,
        tokens: data.usage?.total_tokens || 0,
        cost: this.calculateCost('qianwen', data.usage?.total_tokens || 0),
        processingTime: Date.now() - Date.now()
      }
    }
  }

  /**
   * 调用DeepSeek API
   */
  private async callDeepSeek(
    provider: LLMProvider,
    messages: ChatMessage[],
    systemPrompt: string
  ): Promise<AIResponse> {
    const apiKey = import.meta.env.VITE_DEEPSEEK_API_KEY || 'your-deepseek-api-key'
    
    const response = await fetch(provider.apiUrl, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        model: provider.model,
        messages: [
          { role: 'system', content: systemPrompt },
          ...messages.map(msg => ({
            role: msg.role,
            content: msg.content
          }))
        ],
        max_tokens: provider.maxTokens,
        temperature: provider.temperature
      })
    })

    if (!response.ok) {
      throw new Error(`DeepSeek API调用失败: ${response.status}`)
    }

    const data = await response.json()
    const message = data.choices?.[0]?.message?.content || '抱歉，我现在无法回答这个问题。'

    return {
      id: `deepseek-${Date.now()}`,
      message,
      metadata: {
        model: provider.model,
        tokens: data.usage?.total_tokens || 0,
        cost: this.calculateCost('deepseek', data.usage?.total_tokens || 0),
        processingTime: Date.now() - Date.now()
      }
    }
  }

  /**
   * 本地回退处理（当API不可用时）
   */
  private fallbackToLocal(
    messages: ChatMessage[],
    systemPrompt: string,
    provider: LLMProvider
  ): AIResponse {
    const lastMessage = messages[messages.length - 1]?.content || ''
    
    // 基于关键词的简单回复生成
    let response = '我理解您的问题，让我为您提供一些建议。'
    
    if (lastMessage.includes('课程') || lastMessage.includes('教学')) {
      response = '关于课程设计和教学方法，我建议您考虑以下几个方面：1) 明确学习目标 2) 设计互动环节 3) 准备多样化的教学资源 4) 建立有效的评估机制'
    } else if (lastMessage.includes('学生') || lastMessage.includes('学习')) {
      response = '针对学生学习情况，我建议：1) 了解每个学生的学习特点 2) 提供个性化的学习建议 3) 创造积极的学习环境 4) 及时给予反馈和鼓励'
    }
    
    return {
      id: `local-${Date.now()}`,
      message: response,
      suggestions: ['了解更多教学方法', '查看学生数据分析', '制定个性化计划'],
      resources: [],
      followUpQuestions: ['您还有其他具体的问题吗？', '需要我详细解释某个方面吗？'],
      metadata: {
        model: 'local-fallback',
        tokens: 0,
        cost: 0,
        processingTime: 0
      }
    }
  }

  /**
   * 构建系统提示词
   */
  private buildSystemPrompt(scenario?: AIScenario, customPrompt?: string): string {
    const basePrompt = `你是北冥智学的AI教学助手，专门为K12教师提供智能化教学支持。你应该：
1. 提供专业、实用的教学建议
2. 基于教育理论和最佳实践
3. 考虑学生的年龄特点和认知水平
4. 语言简洁明了，易于理解和执行
5. 鼓励互动式、个性化的教学方法`

    const scenarioPrompts = {
      lesson_planning: '\n\n专注于课程规划：帮助教师设计有效的教学计划，包括学习目标、教学活动、时间安排和评估方法。',
      student_guidance: '\n\n专注于学生指导：提供个性化的学生辅导建议，包括学习困难诊断、学习方法指导和行为管理策略。',
      content_creation: '\n\n专注于内容创作：协助创建教学材料、练习题、测试题和多媒体内容。',
      assessment: '\n\n专注于评估分析：帮助分析学生表现数据，设计评估策略，提供改进建议。',
      curriculum_design: '\n\n专注于课程设计：协助设计完整的课程体系，包括知识点梳理、进度安排和能力培养目标。',
      behavior_analysis: '\n\n专注于行为分析：分析学生学习行为模式，识别潜在问题，提供干预建议。',
      general_chat: '\n\n提供全面的教学支持：回答各类教学相关问题，提供综合性建议。'
    }

    let systemPrompt = basePrompt
    if (scenario && scenarioPrompts[scenario]) {
      systemPrompt += scenarioPrompts[scenario]
    }
    if (customPrompt) {
      systemPrompt += `\n\n额外要求：${customPrompt}`
    }

    return systemPrompt
  }

  /**
   * 获取对话历史
   */
  private getConversationHistory(conversationId: string): ChatMessage[] {
    if (!this.conversationHistory.has(conversationId)) {
      this.conversationHistory.set(conversationId, [])
    }
    return this.conversationHistory.get(conversationId)!
  }

  /**
   * 清除对话历史
   */
  clearConversationHistory(conversationId?: string): void {
    if (conversationId) {
      this.conversationHistory.delete(conversationId)
    } else {
      this.conversationHistory.clear()
    }
  }

  /**
   * 计算API调用成本（简化计算）
   */
  private calculateCost(provider: string, tokens: number): number {
    const rates = {
      'gpt-4': 0.03, // $0.03 per 1K tokens
      'claude-3': 0.025, // $0.025 per 1K tokens  
      'wenxin': 0.01, // ¥0.01 per 1K tokens
      'qianwen': 0.008, // ¥0.008 per 1K tokens
      'deepseek': 0.014 // $0.014 per 1K tokens
    }
    
    const rate = rates[provider as keyof typeof rates] || 0
    return (tokens / 1000) * rate
  }

  /**
   * 估算Token数量（简化估算）
   */
  estimateTokens(text: string): number {
    // 简化的token估算：中文按字符数计算，英文按词数计算
    const chineseChars = (text.match(/[\u4e00-\u9fff]/g) || []).length
    const englishWords = text.replace(/[\u4e00-\u9fff]/g, '').split(/\s+/).filter(w => w.length > 0).length
    
    return Math.ceil(chineseChars * 1.5 + englishWords * 1.3)
  }

  /**
   * 获取个性化教学推荐
   */
  async getTeachingRecommendations(
    classId: string, 
    timeRange: string = '30d'
  ): Promise<AIRecommendation[]> {
    try {
      // 使用LLM生成个性化教学推荐
      const prompt = `作为AI教学助手，请基于以下信息为班级${classId}生成个性化教学推荐：\n时间范围：${timeRange}\n\n请生成3-5个具体的教学改进建议，每个建议包含：\n1. 建议类型（teaching/content/intervention）\n2. 标题和详细描述\n3. 优先级（high/medium/low）\n4. 具体行动步骤\n5. 预期改进效果\n\n请以结构化的方式回复。`
      
      const aiResponse = await this.sendMessage(prompt, {
        scenario: 'lesson_planning',
        conversationId: `recommendations-${classId}`
      })

      // 尝试解析AI回复为结构化推荐
      const recommendations = this.parseRecommendations(aiResponse.message)
      
      // 如果解析失败，使用备用模拟数据
      if (recommendations.length === 0) {
        const mockRecommendations: AIRecommendation[] = [
        {
          id: 'rec_001',
          type: 'teaching',
          title: '增加互动问答环节',
          description: '数据显示学生在互动环节的参与度提升了25%，建议在每节课增加2-3个互动问答环节',
          priority: 'high',
          confidence: 0.89,
          impact: '预计提升课堂参与度15%',
          actionItems: [
            '准备3-5个开放性问题',
            '使用小组讨论形式',
            '设置答题奖励机制'
          ],
          expectedImprovement: '参与度+15%'
        },
        {
          id: 'rec_002',
          type: 'content',
          title: '数学概念可视化教学',
          description: 'AI分析发现学生对抽象数学概念理解困难，建议使用图像和动画辅助教学',
          priority: 'medium',
          confidence: 0.76,
          impact: '改善概念理解度',
          actionItems: [
            '制作概念演示动画',
            '使用实物模型展示',
            '设计互动练习'
          ],
          targetStudents: ['张小明', '李小红', '王小华'],
          expectedImprovement: '理解度+20%'
        },
        {
          id: 'rec_003',
          type: 'intervention',
          title: '学习困难学生早期干预',
          description: '检测到3名学生近期成绩持续下滑，需要及时关注和干预',
          priority: 'high',
          confidence: 0.92,
          impact: '防止学习差距扩大',
          actionItems: [
            '一对一辅导计划',
            '家长沟通',
            '心理状态评估'
          ],
          studentsCount: 3,
          expectedImprovement: '成绩稳定'
        }
      ]

      // 保留原有注释作为备用API接口示例
      // const response = await fetch(`${this.baseUrl}/recommendations`, {
      //   method: 'POST', 
      //   headers: { 'Content-Type': 'application/json' },
      //   body: JSON.stringify({ classId, timeRange })
      // })
      // return response.json()

        return mockRecommendations
      }
      
      return recommendations
    } catch (error) {
      console.error('获取AI推荐失败:', error)
      // 返回基础推荐作为fallback
      return [{
        id: 'fallback-001',
        type: 'teaching',
        title: '提升课堂互动',
        description: '增加师生互动环节，提高学生参与度',
        priority: 'high',
        confidence: 0.8,
        impact: '提升学习效果',
        actionItems: ['设计互动问题', '组织小组讨论', '使用教学工具'],
        expectedImprovement: '参与度+15%'
      }]
    }
  }

  /**
   * 解析AI生成的推荐内容
   */
  private parseRecommendations(aiResponse: string): AIRecommendation[] {
    const recommendations: AIRecommendation[] = []
    
    try {
      // 尝试解析结构化内容
      const sections = aiResponse.split(/\n\s*\n/)
      let id = 1
      
      for (const section of sections) {
        if (section.includes('建议') || section.includes('推荐')) {
          const recommendation = this.extractRecommendation(section, `rec-${String(id).padStart(3, '0')}`)
          if (recommendation) {
            recommendations.push(recommendation)
            id++
          }
        }
      }
    } catch (error) {
      console.warn('解析AI推荐失败:', error)
    }
    
    return recommendations
  }

  /**
   * 从文本中提取单个推荐
   */
  private extractRecommendation(text: string, id: string): AIRecommendation | null {
    try {
      // 提取标题
      const titleMatch = text.match(/(?:标题|建议)[:：]\s*([^\n]+)/)
      const title = titleMatch?.[1]?.trim() || '教学改进建议'
      
      // 提取描述
      const descMatch = text.match(/(?:描述|说明)[:：]\s*([^\n]+)/)
      const description = descMatch?.[1]?.trim() || text.substring(0, 100).trim()
      
      // 判断类型
      let type: 'teaching' | 'content' | 'intervention' = 'teaching'
      if (text.includes('内容') || text.includes('材料')) type = 'content'
      if (text.includes('干预') || text.includes('辅导')) type = 'intervention'
      
      // 判断优先级
      let priority: 'high' | 'medium' | 'low' = 'medium'
      if (text.includes('重要') || text.includes('紧急') || text.includes('高')) priority = 'high'
      if (text.includes('一般') || text.includes('低')) priority = 'low'
      
      // 提取行动步骤
      const actionItems = this.extractActionItems(text)
      
      return {
        id,
        type,
        title,
        description,
        priority,
        confidence: 0.85, // 默认置信度
        impact: '改善教学效果',
        actionItems,
        expectedImprovement: '教学质量提升'
      }
    } catch (error) {
      return null
    }
  }

  /**
   * 提取行动步骤
   */
  private extractActionItems(text: string): string[] {
    const items = []
    
    // 查找编号列表
    const numberedItems = text.match(/\d+[.)][^\n]+/g) || []
    items.push(...numberedItems.map(item => item.replace(/^\d+[.)\s]*/, '')))
    
    // 查找项目符号列表  
    const bulletItems = text.match(/[•·-][^\n]+/g) || []
    items.push(...bulletItems.map(item => item.replace(/^[•·-\s]*/, '')))
    
    // 如果没有找到列表，提供默认步骤
    if (items.length === 0) {
      items.push('制定详细计划', '实施改进措施', '监控效果反馈')
    }
    
    return items.slice(0, 5) // 限制为5个步骤
  }

  /**
   * 分析学生学习模式
   */
  async analyzeLearningPatterns(
    studentIds: string[],
    timeRange: string = '30d'
  ): Promise<Map<string, LearningPatternAnalysis>> {
    try {
      const patterns = new Map<string, LearningPatternAnalysis>()

      // 模拟数据
      studentIds.forEach(studentId => {
        patterns.set(studentId, {
          timePattern: {
            peakHours: ['20:00-21:00', '14:00-15:00'],
            averageDuration: 45,
            consistencyScore: 0.78
          },
          engagementPattern: {
            highEngagementTopics: ['数学应用题', '科学实验'],
            lowEngagementTopics: ['语法练习', '历史记忆'],
            improvementTrend: 0.12
          },
          performancePattern: {
            strongSubjects: ['数学', '科学'],
            weakSubjects: ['语文', '英语'],
            learningVelocity: 0.85
          }
        })
      })

      return patterns
    } catch (error) {
      console.error('学习模式分析失败:', error)
      return new Map()
    }
  }

  /**
   * 生成学生个性化洞察
   */
  async generateStudentInsights(
    studentIds: string[]
  ): Promise<StudentInsight[]> {
    try {
      // 模拟AI生成的学生洞察
      const mockInsights: StudentInsight[] = [
        {
          studentId: '1',
          name: '张小明',
          strengths: [
            '逻辑思维能力强，善于分析复杂问题',
            '学习主动性高，经常主动提问',
            '乐于帮助同学，团队合作意识强'
          ],
          improvements: [
            '需要加强语言表达能力',
            '写作技巧有待提升',
            '注意力集中时间需要延长'
          ],
          learningPattern: '视觉型学习者，偏好图表和图像辅助理解',
          recommendedActions: [
            '提供更多视觉化学习材料',
            '鼓励口头表达练习',
            '安排写作技巧专项训练'
          ],
          riskLevel: 'low'
        },
        {
          studentId: '2',
          name: '李小红',
          strengths: [
            '理解能力强，能够深入思考问题',
            '做事认真负责，作业质量高',
            '观察力敏锐，注意细节'
          ],
          improvements: [
            '需要增强自信心，更积极参与课堂讨论',
            '社交能力有待提升',
            '表达观点时需要更加清晰'
          ],
          learningPattern: '内向型学习者，需要更多鼓励和支持',
          recommendedActions: [
            '创造安全的发言环境',
            '提供小组合作机会',
            '给予更多正面鼓励'
          ],
          riskLevel: 'medium'
        }
      ]

      return mockInsights
    } catch (error) {
      console.error('生成学生洞察失败:', error)
      return []
    }
  }

  /**
   * 分析教学效果
   */
  async analyzeTeachingEffectiveness(
    teacherId: string,
    timeRange: string = '30d'
  ): Promise<TeachingInsight[]> {
    try {
      const mockInsights: TeachingInsight[] = [
        {
          metric: '学生参与度',
          current: 85,
          trend: 8,
          benchmark: 78,
          analysis: '学生参与度高于同年级平均水平，互动教学法效果显著',
          suggestions: [
            '继续保持互动教学风格',
            '增加小组讨论环节',
            '引入更多实践活动'
          ]
        },
        {
          metric: '知识掌握率',
          current: 82,
          trend: 5,
          benchmark: 80,
          analysis: '学生对核心概念掌握良好，但在应用层面还需加强',
          suggestions: [
            '增加实际应用练习',
            '设计更多情境化问题',
            '建立知识关联图谱'
          ]
        },
        {
          metric: '作业完成质量',
          current: 78,
          trend: -2,
          benchmark: 82,
          analysis: '作业完成率良好，但质量略有下降，可能与难度设置有关',
          suggestions: [
            '调整作业难度梯度',
            '提供更详细的指导',
            '增加个性化反馈'
          ]
        }
      ]

      return mockInsights
    } catch (error) {
      console.error('教学效果分析失败:', error)
      return []
    }
  }

  /**
   * 生成智能问题诊断
   */
  async diagnoseCommonErrors(
    classId: string,
    subject: string,
    timeRange: string = '30d'
  ): Promise<{
    errorPatterns: Array<{
      type: string
      name: string
      frequency: number
      severity: 'high' | 'medium' | 'low'
      description: string
      suggestion: string
      affectedStudents: string[]
    }>
    solutions: Array<{
      title: string
      description: string
      steps: string[]
      expectedOutcome: string
    }>
  }> {
    try {
      // 模拟AI错误模式诊断
      return {
        errorPatterns: [
          {
            type: 'calculation',
            name: '基础运算错误',
            frequency: 23,
            severity: 'medium',
            description: '学生在四则运算中频繁出现计算错误，主要集中在分数和小数运算',
            suggestion: '加强基础运算练习，使用计算工具进行验证',
            affectedStudents: ['张小明', '李小红', '王小华', '赵小丽']
          },
          {
            type: 'comprehension',
            name: '题意理解偏差',
            frequency: 15,
            severity: 'high',
            description: '学生对应用题的题意理解不准确，导致解题思路错误',
            suggestion: '加强阅读理解训练，使用图像和表格辅助理解',
            affectedStudents: ['李小红', '王小华']
          }
        ],
        solutions: [
          {
            title: '基础运算强化训练',
            description: '通过游戏化方式提升计算准确性',
            steps: [
              '每日10分钟计算练习',
              '使用数学游戏APP',
              '同伴互相检查',
              '定期测试评估'
            ],
            expectedOutcome: '计算准确率提升至95%以上'
          },
          {
            title: '阅读理解能力提升',
            description: '培养学生准确理解题意的能力',
            steps: [
              '关键信息标注训练',
              '题意转化为图表',
              '小组讨论解题思路',
              '教师引导分析'
            ],
            expectedOutcome: '题意理解准确率提升20%'
          }
        ]
      }
    } catch (error) {
      console.error('问题诊断失败:', error)
      return { errorPatterns: [], solutions: [] }
    }
  }

  /**
   * 生成个性化学习路径
   */
  async generatePersonalizedLearningPath(
    studentId: string,
    currentLevel: string,
    targetLevel: string,
    timeFrame: number // 天数
  ): Promise<{
    milestones: Array<{
      id: string
      title: string
      description: string
      estimatedDays: number
      prerequisites: string[]
      resources: string[]
      assessments: string[]
    }>
    dailyTasks: Array<{
      date: string
      tasks: Array<{
        type: 'study' | 'practice' | 'review' | 'assessment'
        title: string
        duration: number
        difficulty: 'easy' | 'medium' | 'hard'
        resources: string[]
      }>
    }>
  }> {
    try {
      // 模拟AI生成的个性化学习路径
      return {
        milestones: [
          {
            id: 'milestone_1',
            title: '基础概念掌握',
            description: '掌握数学基本概念和运算规则',
            estimatedDays: 7,
            prerequisites: [],
            resources: ['基础数学教材第1-3章', '概念解释视频', '练习册A'],
            assessments: ['概念理解测试', '基础运算测试']
          },
          {
            id: 'milestone_2',
            title: '应用能力提升',
            description: '能够运用数学知识解决实际问题',
            estimatedDays: 10,
            prerequisites: ['milestone_1'],
            resources: ['应用题集', '实际案例分析', '在线练习平台'],
            assessments: ['应用题测试', '项目作业']
          }
        ],
        dailyTasks: [
          {
            date: '2024-01-16',
            tasks: [
              {
                type: 'study',
                title: '学习分数的基本概念',
                duration: 30,
                difficulty: 'easy',
                resources: ['教材第1章', '概念视频1-1']
              },
              {
                type: 'practice',
                title: '分数基础练习',
                duration: 20,
                difficulty: 'easy',
                resources: ['练习册第1-5题']
              },
              {
                type: 'review',
                title: '复习今日内容',
                duration: 10,
                difficulty: 'easy',
                resources: ['学习笔记', '概念卡片']
              }
            ]
          }
        ]
      }
    } catch (error) {
      console.error('生成学习路径失败:', error)
      return { milestones: [], dailyTasks: [] }
    }
  }

  /**
   * 实时学习状态监控
   */
  async monitorLearningStatus(
    studentIds: string[]
  ): Promise<Map<string, {
    currentActivity: string
    focusLevel: number
    engagementScore: number
    completionRate: number
    timeSpent: number
    lastActive: Date
    alerts: Array<{
      type: 'attention' | 'progress' | 'completion'
      message: string
      severity: 'low' | 'medium' | 'high'
    }>
  }>> {
    try {
      const statusMap = new Map()

      studentIds.forEach(studentId => {
        statusMap.set(studentId, {
          currentActivity: '数学练习 - 分数运算',
          focusLevel: Math.floor(Math.random() * 40) + 60, // 60-100
          engagementScore: Math.floor(Math.random() * 30) + 70, // 70-100
          completionRate: Math.floor(Math.random() * 50) + 50, // 50-100
          timeSpent: Math.floor(Math.random() * 30) + 15, // 15-45分钟
          lastActive: new Date(Date.now() - Math.floor(Math.random() * 300000)), // 最近5分钟内
          alerts: this.generateRandomAlerts()
        })
      })

      return statusMap
    } catch (error) {
      console.error('学习状态监控失败:', error)
      return new Map()
    }
  }

  private generateRandomAlerts() {
    const possibleAlerts = [
      {
        type: 'attention' as const,
        message: '注意力有所下降，建议短暂休息',
        severity: 'medium' as const
      },
      {
        type: 'progress' as const,
        message: '学习进度超前，表现优秀',
        severity: 'low' as const
      },
      {
        type: 'completion' as const,
        message: '作业完成度较低，需要关注',
        severity: 'high' as const
      }
    ]

    const alertCount = Math.floor(Math.random() * 3)
    return possibleAlerts.slice(0, alertCount)
  }

  /**
   * 生成AI聊天回复（用于AI助手功能）- 使用真实LLM API
   */
  async generateChatResponse(
    message: string,
    context: {
      scenario: 'lesson_planning' | 'student_guidance' | 'content_creation' | 'assessment'
      previousMessages?: string[]
      studentData?: any
      classData?: any
      conversationId?: string
    }
  ): Promise<{
    response: string
    suggestions?: string[]
    resources?: Array<{
      title: string
      type: string
      url: string
    }>
    followUpQuestions?: string[]
  }> {
    try {
      // 使用新的sendMessage方法调用真实LLM
      const aiResponse = await this.sendMessage(message, {
        scenario: context.scenario as AIScenario,
        conversationId: context.conversationId || 'teaching-assistant',
        systemPrompt: this.buildContextualPrompt(context)
      })

      // 基于响应内容生成建议和问题
      const suggestions = this.extractSuggestions(aiResponse.message, context.scenario)
      const resources = this.getRelevantResources(context.scenario)
      const followUpQuestions = this.generateFollowUpQuestions(aiResponse.message, context.scenario)

      return {
        response: aiResponse.message,
        suggestions: suggestions || aiResponse.suggestions,
        resources: resources || aiResponse.resources,
        followUpQuestions: followUpQuestions || aiResponse.followUpQuestions
      }
    } catch (error) {
      console.error('生成AI回复失败:', error)
      return {
        response: '抱歉，我现在无法处理您的请求。请稍后再试。',
        suggestions: [],
        resources: [],
        followUpQuestions: []
      }
    }
  }

  /**
   * 构建上下文相关的提示词
   */
  private buildContextualPrompt(context: {
    scenario: string
    studentData?: any
    classData?: any
  }): string {
    let contextPrompt = ''
    
    if (context.studentData) {
      contextPrompt += `\n\n学生数据：${JSON.stringify(context.studentData, null, 2)}`
    }
    
    if (context.classData) {
      contextPrompt += `\n\n班级数据：${JSON.stringify(context.classData, null, 2)}`
    }
    
    return contextPrompt
  }

  /**
   * 从AI回复中提取建议
   */
  private extractSuggestions(response: string, scenario: string): string[] {
    const suggestions: string[] = []
    
    // 使用正则表达式提取建议
    const suggestionMatches = response.match(/\d+[.)][^\n]+/g) || []
    suggestions.push(...suggestionMatches.map(s => s.replace(/^\d+[.)]\s*/, '')))
    
    // 如果没有提取到建议，提供默认建议
    if (suggestions.length === 0) {
      const defaultSuggestions = {
        lesson_planning: ['制定清晰的学习目标', '设计互动环节', '准备教学资源'],
        student_guidance: ['个性化辅导方案', '学习方法指导', '学习动机激发'],
        content_creation: ['内容结构化', '多媒体整合', '互动元素设计'],
        assessment: ['多元评估方式', '及时反馈机制', '改进建议制定']
      }
      suggestions.push(...(defaultSuggestions[scenario as keyof typeof defaultSuggestions] || []))
    }
    
    return suggestions.slice(0, 3) // 限制为3个建议
  }

  /**
   * 获取相关资源
   */
  private getRelevantResources(scenario: string): Array<{
    title: string
    type: string
    url: string
  }> {
    const resourceMap = {
      lesson_planning: [
        { title: '教学设计模板', type: 'template', url: '/resources/lesson-plan-template.docx' },
        { title: '互动教学方法指南', type: 'guide', url: '/resources/interactive-teaching.pdf' }
      ],
      student_guidance: [
        { title: '学生辅导手册', type: 'handbook', url: '/resources/student-guidance.pdf' },
        { title: '学习困难诊断工具', type: 'tool', url: '/resources/learning-diagnosis.xlsx' }
      ],
      content_creation: [
        { title: '多媒体制作工具', type: 'software', url: '/resources/multimedia-tools.html' },
        { title: '内容设计原则', type: 'guide', url: '/resources/content-design.pdf' }
      ],
      assessment: [
        { title: '评估方式对比表', type: 'chart', url: '/resources/assessment-methods.xlsx' },
        { title: '反馈技巧指南', type: 'guide', url: '/resources/feedback-guide.pdf' }
      ]
    }
    
    return resourceMap[scenario as keyof typeof resourceMap] || []
  }

  /**
   * 生成后续问题
   */
  private generateFollowUpQuestions(response: string, scenario: string): string[] {
    const questionMap = {
      lesson_planning: [
        '您希望重点强化哪个知识点？',
        '学生的当前水平如何？',
        '这节课的时间安排是怎样的？'
      ],
      student_guidance: [
        '学生在哪个方面需要最多帮助？',
        '您观察到的具体行为表现是什么？',
        '家长方面有什么反馈吗？'
      ],
      content_creation: [
        '您希望创建什么类型的内容？',
        '目标受众的年龄段是？',
        '有什么特殊的技术要求吗？'
      ],
      assessment: [
        '您更倾向于哪种评估方式？',
        '评估的主要目的是什么？',
        '需要考虑哪些评估维度？'
      ]
    }
    
    return questionMap[scenario as keyof typeof questionMap] || [
      '您还有其他具体问题吗？',
      '需要我详细解释某个方面吗？'
    ]
  }
}

// 导出语音合成和识别相关接口
export interface VoiceConfig {
  enabled: boolean
  provider: 'browser' | 'azure' | 'baidu' | 'iflytek'
  language: string
  voice?: string
  rate?: number
  pitch?: number
  volume?: number
}

export interface SpeechRecognitionConfig {
  enabled: boolean
  provider: 'browser' | 'azure' | 'baidu' | 'iflytek'
  language: string
  continuous?: boolean
  interimResults?: boolean
}

// 扩展AIService类，添加语音功能
class EnhancedAIService extends AIService {
  private voiceConfig: VoiceConfig = {
    enabled: true,
    provider: 'browser',
    language: 'zh-CN',
    rate: 1,
    pitch: 1,
    volume: 1
  }

  private speechConfig: SpeechRecognitionConfig = {
    enabled: true,
    provider: 'browser',
    language: 'zh-CN',
    continuous: false,
    interimResults: true
  }

  /**
   * 文本转语音
   */
  async textToSpeech(text: string): Promise<void> {
    if (!this.voiceConfig.enabled) return

    try {
      if ('speechSynthesis' in window) {
        const utterance = new SpeechSynthesisUtterance(text)
        utterance.lang = this.voiceConfig.language
        utterance.rate = this.voiceConfig.rate || 1
        utterance.pitch = this.voiceConfig.pitch || 1
        utterance.volume = this.voiceConfig.volume || 1
        
        // 获取可用的语音
        const voices = speechSynthesis.getVoices()
        const voice = voices.find(v => 
          v.lang.includes(this.voiceConfig.language) && 
          v.name.includes('Female')
        ) || voices[0]
        
        if (voice) utterance.voice = voice
        
        speechSynthesis.speak(utterance)
      }
    } catch (error) {
      console.error('语音合成失败:', error)
    }
  }

  /**
   * 语音识别
   */
  async startSpeechRecognition(
    onResult: (transcript: string, isFinal: boolean) => void,
    onError?: (error: any) => void
  ): Promise<void> {
    if (!this.speechConfig.enabled) return

    try {
      if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRecognition = (window as any).webkitSpeechRecognition || (window as any).SpeechRecognition
        const recognition = new SpeechRecognition()
        
        recognition.lang = this.speechConfig.language
        recognition.continuous = this.speechConfig.continuous || false
        recognition.interimResults = this.speechConfig.interimResults || true
        
        recognition.onresult = (event: any) => {
          const result = event.results[event.results.length - 1]
          const transcript = result.transcript
          const isFinal = result.isFinal
          onResult(transcript, isFinal)
        }
        
        recognition.onerror = (event: any) => {
          console.error('语音识别错误:', event.error)
          if (onError) onError(event.error)
        }
        
        recognition.start()
        
        // 返回停止函数
        return () => recognition.stop()
      }
    } catch (error) {
      console.error('启动语音识别失败:', error)
      if (onError) onError(error)
    }
  }

  /**
   * 设置语音配置
   */
  setVoiceConfig(config: Partial<VoiceConfig>): void {
    this.voiceConfig = { ...this.voiceConfig, ...config }
  }

  /**
   * 设置语音识别配置
   */
  setSpeechConfig(config: Partial<SpeechRecognitionConfig>): void {
    this.speechConfig = { ...this.speechConfig, ...config }
  }

  /**
   * 获取语音配置
   */
  getVoiceConfig(): VoiceConfig {
    return { ...this.voiceConfig }
  }

  /**
   * 获取语音识别配置
   */
  getSpeechConfig(): SpeechRecognitionConfig {
    return { ...this.speechConfig }
  }

  /**
   * 调用代理API服务器
   */
  private async callProxyAPI(
    provider: LLMProvider,
    messages: ChatMessage[],
    systemPrompt: string
  ): Promise<AIResponse> {
    try {
      console.log(`🔄 使用代理服务器调用 ${provider.name}`)
      
      const requestBody = {
        message: messages[messages.length - 1]?.content || '',
        session_id: `session_${Date.now()}`
      }

      const response = await fetch(`${this.proxyUrl}/api/v1/agents/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody)
      })

      if (!response.ok) {
        throw new Error(`代理服务器错误: ${response.status} ${response.statusText}`)
      }

      const data = await response.json()
      
      return {
        id: `${provider.id}-${Date.now()}`,
        message: data.content,
        suggestions: [],
        resources: [],
        followUpQuestions: [],
        metadata: {
          model: provider.model,
          tokens: data.usage?.total_tokens || 0,
          cost: this.calculateCost(provider.id, data.usage?.total_tokens || 0),
          processingTime: Date.now() - Date.now()
        }
      }
    } catch (error) {
      console.error(`代理API调用失败 (${provider.name}):`, error)
      throw error
    }
  }
}

export const aiService = new EnhancedAIService()
export default aiService