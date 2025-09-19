import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import compression from 'compression';
import morgan from 'morgan';
import dotenv from 'dotenv';
import OpenAI from 'openai';

// 加载环境变量
dotenv.config({ path: '.env.local' });

const app = express();
const PORT = process.env.PORT || 3003;

// 初始化OpenAI客户端
const openai = process.env.OPENAI_API_KEY ? new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
  baseURL: process.env.OPENAI_BASE_URL,
  timeout: 15000, // 15秒超时
}) : null;

// AI工具提示词模板
const toolPrompts = {
  'lesson_plan_generator': (params: any) => `请根据以下信息生成一份详细的教案：

**基本信息：**
- 年级：${params.grade}
- 学科：${params.subject}
- 课题：${params.topic}

请生成包含以下内容的完整教案：
1. 教学目标（知识目标、能力目标、情感目标）
2. 教学重点和难点
3. 教学准备
4. 教学过程（导入、新课、练习、小结）
5. 板书设计
6. 作业布置

要求：内容具体、可操作性强，符合${params.grade}学生的认知水平。`,

  'homework_grading_assistant': (params: any) => `请为${params.subject}学科的${params.homework_type}提供智能批改建议：

**作业信息：**
- 学科：${params.subject}
- 作业类型：${params.homework_type}

请提供：
1. 批改标准和评分要点
2. 常见错误类型分析
3. 个性化反馈建议模板
4. 改进建议和学习指导
5. 家长沟通要点

要求：专业、具体、有针对性。`,

  'parent_communication_helper': (params: any) => `请生成一份${params.communication_type}：

**基本信息：**
- 学生姓名：${params.student_name}
- 沟通类型：${params.communication_type}

请生成温馨、专业的沟通内容，包含：
1. 合适的开头和结尾
2. 具体的内容描述
3. 正向的表达方式
4. 建设性的建议（如适用）

要求：语言得体、情感真挚、专业规范。`
};

// AI生成函数
async function generateAIContent(toolId: string, params: any): Promise<string> {
  if (!openai || !process.env.OPENAI_API_KEY) {
    return `# ${toolId} 执行结果

由于未配置AI API密钥，当前显示模拟结果。

**工具：** ${toolId}
**输入参数：** ${JSON.stringify(params, null, 2)}

请在 .env.local 文件中配置 OPENAI_API_KEY 来启用真实的AI生成功能。

**模拟输出示例：**
这里会显示根据您的输入参数生成的专业教育内容...`;
  }

  try {
    const prompt = toolPrompts[toolId as keyof typeof toolPrompts];
    if (!prompt) {
      return '暂不支持此工具的AI生成，请联系管理员。';
    }

    const completion = await openai.chat.completions.create({
      model: process.env.OPENAI_MODEL || 'gpt-3.5-turbo',
      messages: [
        {
          role: 'system',
          content: '你是一位专业的教育AI助手，专门为教师提供高质量的教学支持。请生成专业、实用、符合教育规范的内容。'
        },
        {
          role: 'user',
          content: prompt(params)
        }
      ],
      temperature: 0.7,
      max_tokens: 2000,
    });

    return completion.choices[0]?.message?.content || '生成失败，请重试。';
  } catch (error) {
    console.error('AI API调用失败:', error);
    return `AI生成失败: ${error instanceof Error ? error.message : '未知错误'}`;
  }
}

// 中间件配置
app.use(helmet());
app.use(cors({
  origin: ['http://localhost:3000', 'http://localhost:3001', 'http://192.168.10.128:3000', 'http://192.168.10.128:3001'],
  credentials: true,
}));
app.use(compression());
app.use(morgan('combined'));
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true }));

// 健康检查端点
app.get('/health', (_req, res) => {
  res.json({
    status: 'healthy',
    timestamp: new Date().toISOString(),
    service: 'EduAI Backend API',
    version: '1.0.0',
  });
});

// API信息端点
app.get('/api/v1/info', (_req, res) => {
  res.json({
    name: 'EduAI Backend API',
    version: '1.0.0',
    environment: 'development',
    timestamp: new Date().toISOString(),
    features: {
      authentication: true,
      ai_tools: true,
      email_service: false,
      analytics: true,
    },
  });
});

// 模拟认证API
app.post('/api/v1/auth/login', (req, res) => {
  const { email, password } = req.body;
  
  console.log('Login attempt:', { email, password });
  
  // 模拟验证 - 支持多个测试账户
  if (email === 'admin@eduai.com' && password === 'admin123') {
    res.json({
      user: {
        id: '1',
        username: 'admin',
        email: 'admin@eduai.com',
        role: 'admin',
        status: 'active',
        profile: {
          firstName: '管理员',
          lastName: '用户',
          organization: 'EduAI平台',
        },
        preferences: {
          language: 'zh-CN',
          theme: 'light',
          notifications: {
            email: true,
            push: true,
            system: true,
          },
        },
        subscription: {
          plan: 'enterprise',
          features: ['all'],
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      token: 'mock-jwt-token-' + Date.now(),
      refreshToken: 'mock-refresh-token-' + Date.now(),
    });
  } else if (email === 'teacher@eduai.com' && password === 'teacher123') {
    res.json({
      user: {
        id: '2',
        username: 'teacher',
        email: 'teacher@eduai.com',
        role: 'teacher',
        status: 'active',
        profile: {
          firstName: '教师',
          lastName: '用户',
          organization: 'EduAI平台',
        },
        preferences: {
          language: 'zh-CN',
          theme: 'light',
          notifications: {
            email: true,
            push: false,
            system: true,
          },
        },
        subscription: {
          plan: 'professional',
          features: ['teaching', 'grading', 'analytics'],
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      token: 'mock-jwt-token-' + Date.now(),
      refreshToken: 'mock-refresh-token-' + Date.now(),
    });
  } else {
    res.status(401).json({ error: '用户名或密码错误' });
  }
});

// 模拟注册API
app.post('/api/v1/auth/register', (req, res) => {
  const { username, email, role } = req.body;
  
  res.json({
    user: {
      id: Date.now().toString(),
      username,
      email,
      role,
      status: 'active',
      profile: {},
      preferences: {
        language: 'zh-CN',
        theme: 'light',
        notifications: {
          email: true,
          push: false,
          system: true,
        },
      },
      subscription: {
        plan: 'free',
        features: ['basic'],
      },
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    },
    token: 'mock-jwt-token-' + Date.now(),
    refreshToken: 'mock-refresh-token-' + Date.now(),
  });
});

// 模拟工具API - 完整的eduAI工具集
app.get('/api/v1/tools', (_req, res) => {
  res.json({
    tools: [
      // 教学设计与备课类
      {
        id: 'lesson_plan_generator',
        name: '教案智能生成器',
        description: '基于年级、学科、课文内容等信息，自动生成完整的教案模板，包含三维目标、教学过程等完整要素',
        category: 'teaching_design',
        status: 'active',
        icon: 'FileTextOutlined',
        tags: ['教案', '备课', '教学设计', '三维目标'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.8,
        usageCount: 1542,
        config: {
          requiredFields: ['grade', 'subject', 'topic'],
          outputFormat: 'markdown',
          estimatedTime: '1-2分钟',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      {
        id: 'teaching_objectives_refiner',
        name: '教学目标细化器',
        description: '将宽泛的教学目标细化为具体、可测量的学习目标，符合布鲁姆教育目标分类法',
        category: 'teaching_design',
        status: 'active',
        icon: 'AimOutlined',
        tags: ['教学目标', '布鲁姆分类', '学习成果'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.7,
        usageCount: 892,
        config: {
          requiredFields: ['subject', 'broad_objective'],
          outputFormat: 'markdown',
          estimatedTime: '30-60秒',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      {
        id: 'lesson_introduction_designer',
        name: '课堂导入设计师',
        description: '为课堂开始环节设计吸引学生注意的导入活动，提供情境创设、问题引入等多种方案',
        category: 'teaching_design',
        status: 'active',
        icon: 'RocketOutlined',
        tags: ['课堂导入', '情境创设', '注意力'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.6,
        usageCount: 654,
        config: {
          requiredFields: ['subject', 'topic', 'grade'],
          outputFormat: 'markdown',
          estimatedTime: '1分钟',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      
      // 课堂互动与活动类
      {
        id: 'classroom_game_designer',
        name: '课堂游戏设计器',
        description: '设计符合学科特点的教育游戏，寓教于乐，提高学生参与度和学习兴趣',
        category: 'classroom_interaction',
        status: 'active',
        icon: 'PlayCircleOutlined',
        tags: ['教育游戏', '互动', '寓教于乐'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.9,
        usageCount: 1234,
        config: {
          requiredFields: ['subject', 'grade', 'topic'],
          outputFormat: 'markdown',
          estimatedTime: '1-2分钟',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      {
        id: 'group_activity_organizer',
        name: '小组活动组织器',
        description: '设计小组合作学习活动，包含分组策略、任务分配、评价标准等完整方案',
        category: 'classroom_interaction',
        status: 'active',
        icon: 'TeamOutlined',
        tags: ['小组合作', '任务分配', '协作学习'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.7,
        usageCount: 986,
        config: {
          requiredFields: ['activity_type', 'class_size'],
          outputFormat: 'markdown',
          estimatedTime: '1分钟',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      
      // 作业与评价类
      {
        id: 'homework_grading_assistant',
        name: '作业智能批改助手',
        description: 'AI驱动的作业批改工具，支持多种题型智能评分，提供个性化反馈',
        category: 'homework_evaluation',
        status: 'active',
        icon: 'CheckCircleOutlined',
        tags: ['批改', '评分', '反馈', 'AI'],
        version: '1.8.3',
        author: 'EduAI Team',
        rating: 4.6,
        usageCount: 2156,
        config: {
          requiredFields: ['homework_type', 'subject'],
          outputFormat: 'json',
          estimatedTime: '10-30秒',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      {
        id: 'differentiated_homework_designer',
        name: '分层作业设计器',
        description: '根据学生水平差异，设计基础、提高、拓展三个层次的差异化作业',
        category: 'homework_evaluation',
        status: 'active',
        icon: 'BarChartOutlined',
        tags: ['分层教学', '差异化', '个性化'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.8,
        usageCount: 743,
        config: {
          requiredFields: ['subject', 'topic', 'grade'],
          outputFormat: 'markdown',
          estimatedTime: '1-2分钟',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      
      // 家校沟通类
      {
        id: 'parent_communication_helper',
        name: '家校沟通助手',
        description: '生成温馨、专业的家校沟通内容，包含表扬信、提醒通知、问题反馈等',
        category: 'parent_communication',
        status: 'active',
        icon: 'MessageOutlined',
        tags: ['家校沟通', '表扬信', '通知'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.5,
        usageCount: 567,
        config: {
          requiredFields: ['communication_type', 'student_name'],
          outputFormat: 'text',
          estimatedTime: '30秒',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      
      // 学生个性化支持类
      {
        id: 'student_observation_recorder',
        name: '学生观察记录器',
        description: '帮助教师系统记录学生的学习表现、行为特点，形成个性化档案',
        category: 'student_support',
        status: 'active',
        icon: 'EyeOutlined',
        tags: ['观察记录', '个性档案', '学生画像'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.4,
        usageCount: 432,
        config: {
          requiredFields: ['student_name', 'observation_content'],
          outputFormat: 'markdown',
          estimatedTime: '1分钟',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      
      // 班级管理类
      {
        id: 'class_rules_generator',
        name: '班规制定助手',
        description: '根据班级特点和年龄特征，制定合适的班级管理制度和行为规范',
        category: 'class_management',
        status: 'active',
        icon: 'SettingOutlined',
        tags: ['班规', '管理制度', '行为规范'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.3,
        usageCount: 321,
        config: {
          requiredFields: ['grade', 'class_size'],
          outputFormat: 'markdown',
          estimatedTime: '1-2分钟',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      
      // 活动策划类
      {
        id: 'campus_activity_planner',
        name: '校园活动策划师',
        description: '策划各类校园活动，包含节日庆典、主题教育、文体活动等完整方案',
        category: 'activity_planning',
        status: 'active',
        icon: 'CalendarOutlined',
        tags: ['活动策划', '节日庆典', '主题教育'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.2,
        usageCount: 234,
        config: {
          requiredFields: ['activity_type', 'participant_count'],
          outputFormat: 'markdown',
          estimatedTime: '2-3分钟',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      
      // 教研与专业发展类
      {
        id: 'lesson_observation_recorder',
        name: '听评课记录器',
        description: '规范化听评课记录工具，生成专业的课堂观察报告和改进建议',
        category: 'professional_development',
        status: 'active',
        icon: 'ExperimentOutlined',
        tags: ['听评课', '课堂观察', '教研'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.5,
        usageCount: 456,
        config: {
          requiredFields: ['subject', 'lesson_content'],
          outputFormat: 'markdown',
          estimatedTime: '2分钟',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      
      // 校长管理专属类
      {
        id: 'school_meeting_organizer',
        name: '校务会议组织器',
        description: '协助校长组织各类会议，生成议程、会议纪要模板，提高会议效率',
        category: 'principal_management',
        status: 'active',
        icon: 'CrownOutlined',
        tags: ['会议组织', '议程制定', '校务管理'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.1,
        usageCount: 123,
        config: {
          requiredFields: ['meeting_type', 'participants'],
          outputFormat: 'markdown',
          estimatedTime: '1-2分钟',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
      
      // 教学资源开发类
      {
        id: 'courseware_designer',
        name: '课件美化设计师',
        description: '提供课件设计建议和美化方案，包含版式布局、色彩搭配、图表制作等',
        category: 'resource_development',
        status: 'active',
        icon: 'BuildOutlined',
        tags: ['课件设计', '美化', '版式布局'],
        version: '1.0.0',
        author: 'EduAI Team',
        rating: 4.4,
        usageCount: 367,
        config: {
          requiredFields: ['subject', 'content_type'],
          outputFormat: 'markdown',
          estimatedTime: '1分钟',
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      }
    ],
  });
});

// 工具分类API
app.get('/api/v1/tools/categories', (_req, res) => {
  res.json({
    categories: [
      {
        key: 'teaching_design',
        label: '教学设计与备课类',
        description: '智能备课助手，涵盖教案生成、教学目标细化、导入设计等核心备课环节',
        icon: 'FileTextOutlined',
        color: '#1890ff',
        toolCount: 3
      },
      {
        key: 'classroom_interaction',
        label: '课堂互动与活动类',
        description: '激发课堂活力，提供游戏设计、小组合作、互动讨论等多样化教学活动方案',
        icon: 'TeamOutlined',
        color: '#52c41a',
        toolCount: 2
      },
      {
        key: 'homework_evaluation',
        label: '作业与评价类',
        description: '智能作业设计与评价，支持分层布置、个性评语、错题分析等功能',
        icon: 'EditOutlined',
        color: '#fa541c',
        toolCount: 2
      },
      {
        key: 'parent_communication',
        label: '家校沟通类',
        description: '优化家校关系，提供家长会材料、沟通话术、表扬信等沟通工具',
        icon: 'MessageOutlined',
        color: '#eb2f96',
        toolCount: 1
      },
      {
        key: 'student_support',
        label: '学生个性化支持类',
        description: '关注每个学生成长，提供观察记录、个别辅导、心理支持等个性化服务',
        icon: 'HeartOutlined',
        color: '#722ed1',
        toolCount: 1
      },
      {
        key: 'class_management',
        label: '班级管理类',
        description: '高效班级管理，包含班规制定、座位安排、班委选举等管理工具',
        icon: 'SettingOutlined',
        color: '#13c2c2',
        toolCount: 1
      },
      {
        key: 'activity_planning',
        label: '活动策划类',
        description: '丰富校园生活，提供节日活动、研学旅行、文体赛事等活动策划方案',
        icon: 'CalendarOutlined',
        color: '#fa8c16',
        toolCount: 1
      },
      {
        key: 'professional_development',
        label: '教研与专业发展类',
        description: '促进教师成长，支持听评课记录、教研论文、课题研究等专业发展需求',
        icon: 'ExperimentOutlined',
        color: '#2f54eb',
        toolCount: 1
      },
      {
        key: 'principal_management',
        label: '校长管理专属类',
        description: '学校管理利器，涵盖会议组织、制度制定、数据分析等管理决策工具',
        icon: 'CrownOutlined',
        color: '#ad4e00',
        toolCount: 1
      },
      {
        key: 'resource_development',
        label: '教学资源开发类',
        description: '创新教学资源，提供微课制作、课件设计、题库建设等资源开发工具',
        icon: 'BuildOutlined',
        color: '#7cb305',
        toolCount: 1
      }
    ]
  });
});

// 工具执行API
app.post('/api/v1/tools/execute', async (req, res) => {
  const { toolId, params } = req.body;
  
  console.log('Tool execution request:', { toolId, params });
  
  try {
    // 使用AI生成内容
    const aiContent = await generateAIContent(toolId, params);
    
    res.json({
      result: {
        id: 'result-' + Date.now(),
        toolId,
        userId: '1',
        status: 'completed',
        input: params,
        output: {
          type: 'markdown',
          content: aiContent,
        },
        metrics: {
          executionTime: 2500,
          tokensUsed: aiContent.length,
          cost: 0.003,
        },
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
      },
    });
  } catch (error) {
    console.error('Tool execution error:', error);
    res.status(500).json({
      error: '工具执行失败',
      message: error instanceof Error ? error.message : '未知错误'
    });
  }
});

// 获取单个工具信息
app.get('/api/v1/tools/:id', (req, res) => {
  const toolId = req.params.id;
  
  // 返回模拟工具信息
  res.json({
    tool: {
      id: toolId,
      name: '智能教案生成器',
      description: '基于AI的智能教案生成工具，支持多学科定制',
      category: 'teaching',
      status: 'active',
      icon: 'BookOutlined',
      tags: ['教案', 'AI生成', '个性化'],
      version: '2.1.0',
      author: 'EduAI Team',
      rating: 4.8,
      usageCount: 1542,
      config: {
        requiredFields: ['subject', 'grade', 'topic'],
        outputFormat: 'markdown',
        estimatedTime: '30-60秒',
      },
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    },
  });
});

// 404处理
app.use('*', (_req, res) => {
  res.status(404).json({ error: 'API endpoint not found' });
});

// 错误处理
app.use((err: any, _req: any, res: any, _next: any) => {
  console.error('API Error:', err);
  res.status(500).json({ error: 'Internal server error' });
});

// 启动服务器
app.listen(PORT, () => {
  console.log(`🚀 EduAI Backend API Server running on port ${PORT}`);
  console.log(`📊 Health Check: http://localhost:${PORT}/health`);
  console.log(`📋 API Info: http://localhost:${PORT}/api/v1/info`);
  console.log(`🌐 CORS enabled for: http://localhost:3000`);
});

export default app;