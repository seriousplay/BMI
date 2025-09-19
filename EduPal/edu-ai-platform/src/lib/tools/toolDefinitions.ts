import { Tool } from '@/app/store/toolStore';

// 工具输入参数Schema
export interface ToolInputSchema {
  type: 'object';
  properties: Record<string, {
    type: 'string' | 'number' | 'boolean' | 'array' | 'object';
    title: string;
    description: string;
    default?: any;
    enum?: any[];
    items?: any;
    required?: boolean;
    placeholder?: string;
    multiline?: boolean;
    maxLength?: number;
    minLength?: number;
    pattern?: string;
  }>;
  required: string[];
}

export interface EduTool extends Tool {
  inputSchema: ToolInputSchema;
  promptTemplate: string;
  outputFormat: 'text' | 'html' | 'markdown' | 'json';
  estimatedTime: string;
  usageInstructions: string[];
  relatedTools?: string[];
}

// 工具类别枚举
export enum EduToolCategory {
  TEACHING_DESIGN = 'teaching_design',      // 教学设计与备课类
  CLASSROOM_INTERACTION = 'classroom_interaction', // 课堂互动与活动类  
  HOMEWORK_EVALUATION = 'homework_evaluation',    // 作业与评价类
  PARENT_COMMUNICATION = 'parent_communication',  // 家校沟通类
  STUDENT_SUPPORT = 'student_support',           // 学生个性化支持类
  CLASS_MANAGEMENT = 'class_management',         // 班级管理类
  ACTIVITY_PLANNING = 'activity_planning',       // 活动策划类
  PROFESSIONAL_DEVELOPMENT = 'professional_development', // 教研与专业发展类
  PRINCIPAL_MANAGEMENT = 'principal_management', // 校长管理专属类
  RESOURCE_DEVELOPMENT = 'resource_development'  // 教学资源开发类
}

// 64个教育AI工具定义
export const eduToolDefinitions: EduTool[] = [
  // 📚 教学设计与备课类 (6个工具)
  {
    id: 'lesson_plan_generator',
    name: '教案智能生成器',
    description: '基于年级、学科、课文内容等信息，自动生成完整的教案模板，包含三维目标、教学过程等完整要素',
    category: EduToolCategory.TEACHING_DESIGN,
    status: 'active',
    icon: 'FileTextOutlined',
    tags: ['教案', '备课', '教学设计', '三维目标'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.8,
    usageCount: 0,
    config: {
      requiredFields: ['grade', 'subject', 'topic'],
      optionalFields: ['classSize', 'studentLevel', 'classHours', 'teachingFocus'],
      outputFormat: 'markdown',
      estimatedTime: '1-2分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        grade: {
          type: 'string',
          title: '年级',
          description: '选择教学年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        subject: {
          type: 'string', 
          title: '学科',
          description: '选择教学学科',
          enum: ['语文', '数学', '英语', '物理', '化学', '生物', '历史', '地理', '政治', '音乐', '美术', '体育', '信息技术'],
          required: true
        },
        topic: {
          type: 'string',
          title: '课文标题/知识点',
          description: '输入具体的课文标题或知识点',
          placeholder: '例如：《春天的诗》、分数的基本性质',
          required: true
        },
        classHours: {
          type: 'string',
          title: '课时数',
          description: '计划的课时数量',
          enum: ['1课时', '2课时', '3课时', '4课时'],
          default: '1课时'
        },
        classSize: {
          type: 'number',
          title: '班级人数',
          description: '班级学生总人数',
          default: 40
        },
        studentLevel: {
          type: 'string',
          title: '学情描述',
          description: '描述学生的基础情况',
          enum: ['基础较好', '参差不齐', '基础薄弱', '优秀班级'],
          default: '参差不齐'
        },
        teachingFocus: {
          type: 'string',
          title: '教学重点',
          description: '如不填写将自动生成',
          placeholder: '可选填，如不填将根据课题自动生成',
          multiline: true
        }
      },
      required: ['grade', 'subject', 'topic']
    },
    promptTemplate: 'teaching_design_lesson_plan',
    outputFormat: 'markdown',
    estimatedTime: '1-2分钟',
    usageInstructions: [
      '填写年级、学科、课题等基本信息',
      '可选择性填写班级人数、学情等详细信息',
      '系统将自动生成包含三维目标、教学过程的完整教案',
      '生成后可根据实际情况进行调整'
    ],
    examples: [{
      title: '小学语文教案生成',
      input: { grade: '三年级', subject: '语文', topic: '春天的诗', classSize: 42, studentLevel: '基础较好' },
      output: '# 《春天的诗》教案\n\n## 教学目标\n### 知识与技能目标\n...',
      description: '为三年级语文课《春天的诗》生成完整教案'
    }],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'teaching_objectives_refiner',
    name: '教学目标细化助手',
    description: '将模糊的教学目标转化为具体可测量的三维目标，使用可观察的行为动词',
    category: EduToolCategory.TEACHING_DESIGN,
    status: 'active',
    icon: 'AimOutlined',
    tags: ['教学目标', '三维目标', '细化', '可测量'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.7,
    usageCount: 0,
    config: {
      requiredFields: ['originalObjective'],
      optionalFields: ['grade', 'subject'],
      outputFormat: 'markdown',
      estimatedTime: '30-60秒',
    },
    inputSchema: {
      type: 'object',
      properties: {
        originalObjective: {
          type: 'string',
          title: '原始教学目标',
          description: '输入需要细化的教学目标',
          placeholder: '例如：让学生了解春天的特点',
          multiline: true,
          required: true
        },
        grade: {
          type: 'string',
          title: '年级',
          description: '选择对应年级（可选）',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三']
        },
        subject: {
          type: 'string',
          title: '学科',
          description: '选择对应学科（可选）',
          enum: ['语文', '数学', '英语', '物理', '化学', '生物', '历史', '地理', '政治', '音乐', '美术', '体育', '信息技术']
        }
      },
      required: ['originalObjective']
    },
    promptTemplate: 'teaching_design_objectives_refiner',
    outputFormat: 'markdown',
    estimatedTime: '30-60秒',
    usageInstructions: [
      '输入需要细化的原始教学目标',
      '可选择性填写年级和学科信息',
      '系统将生成具体的三维目标',
      '使用"能够"、"学会"等可观察动词'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'lesson_introduction_creator',
    name: '导入环节创意库',
    description: '为不同课题设计多种创意导入方式，包括故事导入、问题导入、活动导入等',
    category: EduToolCategory.TEACHING_DESIGN,
    status: 'active',
    icon: 'PlayCircleOutlined',
    tags: ['课堂导入', '创意', '激发兴趣', '课堂开始'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.9,
    usageCount: 0,
    config: {
      requiredFields: ['grade', 'subject', 'topic'],
      optionalFields: ['timeLimit', 'resources', 'studentCharacter'],
      outputFormat: 'markdown',
      estimatedTime: '1分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        grade: {
          type: 'string',
          title: '年级',
          description: '选择教学年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        subject: {
          type: 'string',
          title: '学科',
          description: '选择教学学科',
          enum: ['语文', '数学', '英语', '物理', '化学', '生物', '历史', '地理', '政治', '音乐', '美术', '体育', '信息技术'],
          required: true
        },
        topic: {
          type: 'string',
          title: '课题名称',
          description: '输入课题或知识点',
          placeholder: '例如：三角形的面积',
          required: true
        },
        timeLimit: {
          type: 'string',
          title: '可用时间',
          description: '导入环节的时间限制',
          enum: ['3分钟', '4分钟', '5分钟'],
          default: '5分钟'
        },
        resources: {
          type: 'string',
          title: '可用资源',
          description: '可以使用的教学资源',
          enum: ['多媒体', '实物', '仅黑板', '多媒体+实物'],
          default: '多媒体'
        },
        studentCharacter: {
          type: 'string',
          title: '学生特点',
          description: '班级学生的性格特点',
          enum: ['活泼好动', '安静内向', '混合型', '其他'],
          default: '混合型'
        }
      },
      required: ['grade', 'subject', 'topic']
    },
    promptTemplate: 'teaching_design_introduction_creator',
    outputFormat: 'markdown',
    estimatedTime: '1分钟',
    usageInstructions: [
      '输入年级、学科、课题等基本信息',
      '选择时间限制和可用资源',
      '系统将生成5种不同类型的导入方式',
      '包含故事导入、问题导入、活动导入等'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'blackboard_design_optimizer',
    name: '板书设计优化器',
    description: '根据课题内容设计合理的板书布局，支持多种板书风格',
    category: EduToolCategory.TEACHING_DESIGN,
    status: 'active',
    icon: 'BorderOuterOutlined',
    tags: ['板书设计', '版面布局', '视觉效果', '教学辅助'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.6,
    usageCount: 0,
    config: {
      requiredFields: ['topic', 'keyPoints'],
      optionalFields: ['boardStyle', 'specialRequirements'],
      outputFormat: 'markdown',
      estimatedTime: '1分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        topic: {
          type: 'string',
          title: '课题',
          description: '输入课题名称',
          placeholder: '例如：分数的加减法',
          required: true
        },
        keyPoints: {
          type: 'string',
          title: '核心知识点',
          description: '列出本节课的核心知识点（3-5个要点）',
          placeholder: '请列出3-5个核心知识点，用换行分隔',
          multiline: true,
          required: true
        },
        boardStyle: {
          type: 'string',
          title: '板书风格',
          description: '选择板书设计风格',
          enum: ['传统提纲式', '思维导图式', '图表式', '混合式'],
          default: '传统提纲式'
        },
        specialRequirements: {
          type: 'string',
          title: '特殊要求',
          description: '其他特殊要求',
          enum: ['需要留出学生补充空间', '配合PPT使用', '突出重难点', '其他'],
          default: '突出重难点'
        }
      },
      required: ['topic', 'keyPoints']
    },
    promptTemplate: 'teaching_design_blackboard_optimizer',
    outputFormat: 'markdown',
    estimatedTime: '1分钟',
    usageInstructions: [
      '输入课题和核心知识点',
      '选择合适的板书风格',
      '系统将提供详细的板书布局建议',
      '包含左中右板块内容安排'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'teaching_reflection_generator',
    name: '教学反思生成器',
    description: '基于课堂实际情况生成专业的教学反思，从多个维度进行分析',
    category: EduToolCategory.TEACHING_DESIGN,
    status: 'active',
    icon: 'SolutionOutlined',
    tags: ['教学反思', '课后总结', '教学改进', '专业发展'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.7,
    usageCount: 0,
    config: {
      requiredFields: ['topic', 'className'],
      optionalFields: ['highlights', 'problems', 'studentFeedback'],
      outputFormat: 'markdown',
      estimatedTime: '1分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        topic: {
          type: 'string',
          title: '课题',
          description: '本节课的课题名称',
          placeholder: '例如：《荷花》',
          required: true
        },
        className: {
          type: 'string',
          title: '班级',
          description: '上课的班级',
          placeholder: '例如：三年级2班',
          required: true
        },
        highlights: {
          type: 'string',
          title: '课堂亮点',
          description: '本节课的成功之处',
          placeholder: '例如：学生参与积极、某个环节效果好等',
          multiline: true
        },
        problems: {
          type: 'string',
          title: '存在问题',
          description: '课堂中发现的问题',
          placeholder: '例如：时间把控不当、个别学生没理解等',
          multiline: true
        },
        studentFeedback: {
          type: 'string',
          title: '学生反馈',
          description: '学生的反馈意见',
          placeholder: '学生课后的反馈和建议',
          multiline: true
        }
      },
      required: ['topic', 'className']
    },
    promptTemplate: 'teaching_design_reflection_generator',
    outputFormat: 'markdown',
    estimatedTime: '1分钟',
    usageInstructions: [
      '填写课题和班级等基本信息',
      '描述课堂亮点和存在的问题',
      '系统将从四个维度生成反思',
      '生成300字左右的专业反思报告'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'interdisciplinary_integration_planner',
    name: '跨学科整合方案设计器',
    description: '设计跨学科主题教学方案，整合多个学科的知识点，设计综合实践活动',
    category: EduToolCategory.TEACHING_DESIGN,
    status: 'active',
    icon: 'NodeIndexOutlined',
    tags: ['跨学科', '主题教学', '整合', '综合实践'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.8,
    usageCount: 0,
    config: {
      requiredFields: ['theme', 'subjects', 'grade', 'totalHours'],
      optionalFields: [],
      outputFormat: 'markdown',
      estimatedTime: '2-3分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        theme: {
          type: 'string',
          title: '主题名称',
          description: '跨学科教学的主题',
          placeholder: '例如：水、环保、传统文化',
          required: true
        },
        subjects: {
          type: 'array',
          title: '整合学科',
          description: '选择要整合的学科（至少3个）',
          items: {
            type: 'string',
            enum: ['语文', '数学', '英语', '物理', '化学', '生物', '历史', '地理', '政治', '音乐', '美术', '体育', '信息技术']
          },
          required: true
        },
        grade: {
          type: 'string',
          title: '年级',
          description: '选择教学年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        totalHours: {
          type: 'string',
          title: '总课时',
          description: '计划的总课时数',
          enum: ['4课时', '6课时', '8课时', '10课时', '12课时'],
          required: true
        }
      },
      required: ['theme', 'subjects', 'grade', 'totalHours']
    },
    promptTemplate: 'teaching_design_interdisciplinary_planner',
    outputFormat: 'markdown',
    estimatedTime: '2-3分钟',
    usageInstructions: [
      '选择一个跨学科主题',
      '选择3个以上相关学科',
      '设置年级和总课时',
      '系统将生成完整的整合方案'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  // 🎯 课堂互动与活动类 (6个工具)
  {
    id: 'classroom_game_designer',
    name: '课堂游戏设计师',
    description: '为不同教学内容设计有趣的课堂游戏，提高学生参与度和学习效果',
    category: EduToolCategory.CLASSROOM_INTERACTION,
    status: 'active',
    icon: 'PlaySquareOutlined',
    tags: ['课堂游戏', '互动', '趣味教学', '参与度'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.9,
    usageCount: 0,
    config: {
      requiredFields: ['grade', 'teachingContent', 'gameTime', 'participantCount', 'teachingGoal'],
      optionalFields: ['spaceRequirement'],
      outputFormat: 'markdown',
      estimatedTime: '1分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        grade: {
          type: 'string',
          title: '年级',
          description: '选择教学年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        teachingContent: {
          type: 'string',
          title: '教学内容',
          description: '游戏对应的教学内容',
          placeholder: '例如：二年级识字教学、分数运算',
          required: true
        },
        gameTime: {
          type: 'string',
          title: '游戏时长',
          description: '预计游戏时间',
          enum: ['5分钟', '8分钟', '10分钟', '15分钟'],
          required: true,
          default: '10分钟'
        },
        participantCount: {
          type: 'string',
          title: '参与人数',
          description: '游戏的参与方式',
          enum: ['全班', '小组', '两人'],
          required: true,
          default: '全班'
        },
        spaceRequirement: {
          type: 'string',
          title: '场地要求',
          description: '游戏的场地需求',
          enum: ['教室内', '需要活动空间', '室外'],
          default: '教室内'
        },
        teachingGoal: {
          type: 'string',
          title: '教学目标',
          description: '游戏要达到的教学目标',
          placeholder: '例如：巩固生字、练习口算、复习单词',
          required: true
        }
      },
      required: ['grade', 'teachingContent', 'gameTime', 'participantCount', 'teachingGoal']
    },
    promptTemplate: 'classroom_interaction_game_designer',
    outputFormat: 'markdown',
    estimatedTime: '1分钟',
    usageInstructions: [
      '填写年级和教学内容',
      '设置游戏时长和参与方式',
      '明确教学目标',
      '系统将生成详细的游戏方案'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'group_cooperation_task_creator',
    name: '小组合作任务单生成器',
    description: '设计结构化的小组合作学习任务，包含角色分工和成果展示要求',
    category: EduToolCategory.CLASSROOM_INTERACTION,
    status: 'active',
    icon: 'TeamOutlined',
    tags: ['小组合作', '任务单', '角色分工', '协作学习'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.7,
    usageCount: 0,
    config: {
      requiredFields: ['subject', 'learningTopic', 'groupSize', 'taskTime', 'learningGoal'],
      optionalFields: [],
      outputFormat: 'markdown',
      estimatedTime: '1分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        subject: {
          type: 'string',
          title: '学科',
          description: '选择教学学科',
          enum: ['语文', '数学', '英语', '物理', '化学', '生物', '历史', '地理', '政治', '音乐', '美术', '体育', '信息技术'],
          required: true
        },
        learningTopic: {
          type: 'string',
          title: '学习主题',
          description: '小组合作的学习主题',
          placeholder: '例如：古诗词赏析、实验探究',
          required: true
        },
        groupSize: {
          type: 'string',
          title: '小组人数',
          description: '每个小组的人数',
          enum: ['4人', '5人', '6人'],
          default: '5人',
          required: true
        },
        taskTime: {
          type: 'string',
          title: '任务时长',
          description: '完成任务需要的时间',
          enum: ['15分钟', '20分钟', '25分钟', '30分钟'],
          default: '20分钟',
          required: true
        },
        learningGoal: {
          type: 'string',
          title: '学习目标',
          description: '小组合作要达到的学习目标',
          placeholder: '例如：掌握古诗词的表达技巧',
          multiline: true,
          required: true
        }
      },
      required: ['subject', 'learningTopic', 'groupSize', 'taskTime', 'learningGoal']
    },
    promptTemplate: 'classroom_interaction_group_task_creator',
    outputFormat: 'markdown',
    estimatedTime: '1分钟',
    usageInstructions: [
      '选择学科和学习主题',
      '设置小组规模和时间',
      '明确学习目标',
      '系统将生成详细的任务单'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'progressive_questioning_chain',
    name: '课堂提问递进链',
    description: '围绕知识点设计6个递进式问题，按照布鲁姆认知层次设计',
    category: EduToolCategory.CLASSROOM_INTERACTION,
    status: 'active',
    icon: 'QuestionCircleOutlined',
    tags: ['课堂提问', '递进式', '布鲁姆', '认知层次'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.8,
    usageCount: 0,
    config: {
      requiredFields: ['knowledgePoint', 'gradeLevel', 'subject'],
      optionalFields: [],
      outputFormat: 'markdown',
      estimatedTime: '1分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        knowledgePoint: {
          type: 'string',
          title: '知识点/课文',
          description: '要设计问题的知识点或课文',
          placeholder: '例如：《春天的诗》、三角形面积',
          required: true
        },
        gradeLevel: {
          type: 'string',
          title: '年级水平',
          description: '学生的年级水平',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        subject: {
          type: 'string',
          title: '学科',
          description: '所属学科',
          enum: ['语文', '数学', '英语', '物理', '化学', '生物', '历史', '地理', '政治', '音乐', '美术', '体育', '信息技术'],
          required: true
        }
      },
      required: ['knowledgePoint', 'gradeLevel', 'subject']
    },
    promptTemplate: 'classroom_interaction_progressive_questioning',
    outputFormat: 'markdown',
    estimatedTime: '1分钟',
    usageInstructions: [
      '输入要提问的知识点或课文',
      '选择对应的年级和学科',
      '系统将按布鲁姆认知层次生成6个问题',
      '问题从记忆到创造层层递进'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'interactive_discussion_topics',
    name: '互动讨论话题库',
    description: '为不同年级学生生成具有开放性的讨论话题，激发思辨能力',
    category: EduToolCategory.CLASSROOM_INTERACTION,
    status: 'active',
    icon: 'CommentOutlined',
    tags: ['讨论话题', '思辨', '开放性', '互动'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.6,
    usageCount: 0,
    config: {
      requiredFields: ['grade', 'theme', 'discussionFormat', 'topicDuration'],
      optionalFields: [],
      outputFormat: 'markdown',
      estimatedTime: '1分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        grade: {
          type: 'string',
          title: '年级',
          description: '选择学生年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        theme: {
          type: 'string',
          title: '主题',
          description: '讨论的主题',
          enum: ['环保', '友谊', '梦想', '科技', '传统文化', '成长', '诚信', '责任'],
          required: true
        },
        discussionFormat: {
          type: 'string',
          title: '讨论形式',
          description: '选择讨论的组织形式',
          enum: ['同桌讨论', '小组讨论', '全班辩论'],
          required: true
        },
        topicDuration: {
          type: 'string',
          title: '每个话题时长',
          description: '每个话题的讨论时间',
          enum: ['3分钟', '4分钟', '5分钟'],
          default: '5分钟',
          required: true
        }
      },
      required: ['grade', 'theme', 'discussionFormat', 'topicDuration']
    },
    promptTemplate: 'classroom_interaction_discussion_topics',
    outputFormat: 'markdown',
    estimatedTime: '1分钟',
    usageInstructions: [
      '选择年级和讨论主题',
      '确定讨论形式和时长',
      '系统将生成10个开放性话题',
      '话题贴近学生生活，无标准答案'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'classroom_encouragement_customizer',
    name: '课堂激励语定制器',
    description: '为不同类型学生的不同表现生成个性化的表扬用语',
    category: EduToolCategory.CLASSROOM_INTERACTION,
    status: 'active',
    icon: 'HeartOutlined',
    tags: ['激励语', '表扬', '个性化', '正向激励'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.9,
    usageCount: 0,
    config: {
      requiredFields: ['studentType', 'performanceType'],
      optionalFields: ['specificSituation'],
      outputFormat: 'markdown',
      estimatedTime: '30秒',
    },
    inputSchema: {
      type: 'object',
      properties: {
        studentType: {
          type: 'string',
          title: '学生类型',
          description: '选择学生的特点类型',
          enum: ['内向学生', '学困生', '优等生', '调皮学生', '全班'],
          required: true
        },
        performanceType: {
          type: 'string',
          title: '表现类型',
          description: '需要表扬的具体表现',
          enum: ['第一次主动发言', '有小进步', '帮助同学', '今天表现好', '完成挑战任务'],
          required: true
        },
        specificSituation: {
          type: 'string',
          title: '具体情况',
          description: '更详细的情况描述（可选）',
          placeholder: '可以描述更具体的情况，帮助生成更贴切的激励语',
          multiline: true
        }
      },
      required: ['studentType', 'performanceType']
    },
    promptTemplate: 'classroom_interaction_encouragement_customizer',
    outputFormat: 'markdown',
    estimatedTime: '30秒',
    usageInstructions: [
      '选择学生类型和表现类型',
      '可选择性添加具体情况描述',
      '系统将生成3句个性化激励语',
      '激励语具体真诚，避免套话'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'mind_map_template_generator',
    name: '思维导图模板生成器',
    description: '将教学内容转化为学生易懂的思维导图结构',
    category: EduToolCategory.CLASSROOM_INTERACTION,
    status: 'active',
    icon: 'NodeIndexOutlined',
    tags: ['思维导图', '可视化', '知识结构', '学习工具'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.7,
    usageCount: 0,
    config: {
      requiredFields: ['teachingContent', 'centralTheme', 'branchCount', 'gradeLevel'],
      optionalFields: ['presentationMode', 'specialRequirements'],
      outputFormat: 'markdown',
      estimatedTime: '1分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        teachingContent: {
          type: 'string',
          title: '教学内容/课文',
          description: '要转化为思维导图的内容',
          placeholder: '例如：《三顾茅庐》、植物的生长',
          required: true
        },
        centralTheme: {
          type: 'string',
          title: '中心主题',
          description: '思维导图的中心主题',
          placeholder: '例如：三顾茅庐、植物生长过程',
          required: true
        },
        branchCount: {
          type: 'string',
          title: '一级分支数量',
          description: '主要分支的数量',
          enum: ['3个', '4个', '5个'],
          default: '4个',
          required: true
        },
        gradeLevel: {
          type: 'string',
          title: '适合年级',
          description: '选择适合的年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        presentationMode: {
          type: 'string',
          title: '呈现方式',
          description: '思维导图的呈现方式',
          enum: ['文字描述结构', '提供绘制指导'],
          default: '文字描述结构'
        },
        specialRequirements: {
          type: 'string',
          title: '特殊要求',
          description: '其他特殊需求',
          enum: ['配图建议', '颜色编码', '关键词提取', '无特殊要求'],
          default: '无特殊要求'
        }
      },
      required: ['teachingContent', 'centralTheme', 'branchCount', 'gradeLevel']
    },
    promptTemplate: 'classroom_interaction_mind_map_generator',
    outputFormat: 'markdown',
    estimatedTime: '1分钟',
    usageInstructions: [
      '输入教学内容和中心主题',
      '设置分支数量和年级',
      '选择呈现方式',
      '系统将生成结构化的思维导图'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  // 📝 作业与评价类 (6个工具)
  {
    id: 'tiered_homework_designer',
    name: '分层作业设计器',
    description: '设计基础层、提高层、拓展层三个层次的作业，满足不同学生需求',
    category: EduToolCategory.HOMEWORK_EVALUATION,
    status: 'active',
    icon: 'BarChartOutlined',
    tags: ['分层作业', '个性化', '差异教学', '梯度设计'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.8,
    usageCount: 0,
    config: {
      requiredFields: ['grade', 'subject', 'knowledgePoint'],
      optionalFields: [],
      outputFormat: 'markdown',
      estimatedTime: '1-2分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        grade: {
          type: 'string',
          title: '年级',
          description: '选择教学年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        subject: {
          type: 'string',
          title: '学科',
          description: '选择教学学科',
          enum: ['语文', '数学', '英语', '物理', '化学', '生物', '历史', '地理', '政治'],
          required: true
        },
        knowledgePoint: {
          type: 'string',
          title: '知识点',
          description: '本次作业涉及的知识点',
          placeholder: '例如：分数的加减法、古诗词鉴赏',
          required: true
        }
      },
      required: ['grade', 'subject', 'knowledgePoint']
    },
    promptTemplate: 'homework_evaluation_tiered_homework',
    outputFormat: 'markdown',
    estimatedTime: '1-2分钟',
    usageInstructions: [
      '填写年级、学科和知识点',
      '系统将生成三个层次的作业',
      '基础层全员必做，提高层中等生选做',
      '拓展层为学优生挑战题'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'homework_comment_generator',
    name: '作业批改评语库',
    description: '根据学生作业情况生成个性化的批改评语，先肯定后建议',
    category: EduToolCategory.HOMEWORK_EVALUATION,
    status: 'active',
    icon: 'EditOutlined',
    tags: ['批改评语', '个性化反馈', '激励性评价', '作业批改'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.7,
    usageCount: 0,
    config: {
      requiredFields: ['studentSituation', 'homeworkQuality', 'problemsFound', 'positiveAspects'],
      optionalFields: ['commentTone'],
      outputFormat: 'text',
      estimatedTime: '30秒',
    },
    inputSchema: {
      type: 'object',
      properties: {
        studentSituation: {
          type: 'string',
          title: '学生情况',
          description: '学生的总体情况',
          enum: ['认真', '马虎', '进步', '退步'],
          required: true
        },
        homeworkQuality: {
          type: 'string',
          title: '作业质量',
          description: '作业的整体质量评价',
          placeholder: '例如：正确率90%，书写工整',
          multiline: true,
          required: true
        },
        problemsFound: {
          type: 'string',
          title: '需要指出的问题',
          description: '作业中发现的问题',
          placeholder: '例如：计算步骤不够详细',
          multiline: true,
          required: true
        },
        positiveAspects: {
          type: 'string',
          title: '需要肯定的方面',
          description: '值得表扬的地方',
          placeholder: '例如：书写工整，步骤清晰',
          multiline: true,
          required: true
        },
        commentTone: {
          type: 'string',
          title: '评语语气',
          description: '选择评语的语气风格',
          enum: ['温和鼓励', '严格要求'],
          default: '温和鼓励'
        }
      },
      required: ['studentSituation', 'homeworkQuality', 'problemsFound', 'positiveAspects']
    },
    promptTemplate: 'homework_evaluation_comment_generator',
    outputFormat: 'text',
    estimatedTime: '30秒',
    usageInstructions: [
      '描述学生情况和作业质量',
      '指出需要肯定和改进的方面',
      '选择合适的评语语气',
      '生成30-50字的个性化评语'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'error_analysis_diagnostician',
    name: '错题分析诊断师',
    description: '分析学生典型错题，诊断知识薄弱点，提供针对性练习建议',
    category: EduToolCategory.HOMEWORK_EVALUATION,
    status: 'active',
    icon: 'SearchOutlined',
    tags: ['错题分析', '诊断', '薄弱点', '针对性练习'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.9,
    usageCount: 0,
    config: {
      requiredFields: ['subject', 'grade', 'errorQuestions', 'errorTypes'],
      optionalFields: [],
      outputFormat: 'markdown',
      estimatedTime: '1-2分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        subject: {
          type: 'string',
          title: '学科',
          description: '选择相关学科',
          enum: ['语文', '数学', '英语', '物理', '化学', '生物', '历史', '地理', '政治'],
          required: true
        },
        grade: {
          type: 'string',
          title: '年级',
          description: '选择学生年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        errorQuestions: {
          type: 'string',
          title: '错题描述',
          description: '列出3-5道典型错题',
          placeholder: '请详细描述错题内容和学生的错误答案',
          multiline: true,
          required: true
        },
        errorTypes: {
          type: 'string',
          title: '错误类型',
          description: '初步判断的错误类型',
          enum: ['概念不清', '计算错误', '审题不细', '方法不当', '其他'],
          required: true
        }
      },
      required: ['subject', 'grade', 'errorQuestions', 'errorTypes']
    },
    promptTemplate: 'homework_evaluation_error_analysis',
    outputFormat: 'markdown',
    estimatedTime: '1-2分钟',
    usageInstructions: [
      '选择学科和年级',
      '详细描述典型错题',
      '选择初步判断的错误类型',
      '获得详细的诊断分析和建议'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'learning_worksheet_creator',
    name: '学习单制作助手',
    description: '制作课前预习、课中探究、课后巩固的配套学习单',
    category: EduToolCategory.HOMEWORK_EVALUATION,
    status: 'active',
    icon: 'FileAddOutlined',
    tags: ['学习单', '预习', '探究', '巩固'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.6,
    usageCount: 0,
    config: {
      requiredFields: ['lessonTopic', 'coreQuestion'],
      optionalFields: ['previewQuestionCount'],
      outputFormat: 'markdown',
      estimatedTime: '2分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        lessonTopic: {
          type: 'string',
          title: '课题',
          description: '学习单对应的课题',
          placeholder: '例如：《荷花》、圆的面积',
          required: true
        },
        coreQuestion: {
          type: 'string',
          title: '核心问题',
          description: '课中探究的核心问题',
          placeholder: '例如：荷花有什么特点？',
          multiline: true,
          required: true
        },
        previewQuestionCount: {
          type: 'string',
          title: '预习问题数量',
          description: '课前预习问题的数量',
          enum: ['3个', '4个', '5个'],
          default: '4个'
        }
      },
      required: ['lessonTopic', 'coreQuestion']
    },
    promptTemplate: 'homework_evaluation_worksheet_creator',
    outputFormat: 'markdown',
    estimatedTime: '2分钟',
    usageInstructions: [
      '输入课题和核心探究问题',
      '设置预习问题数量',
      '系统将生成三个阶段的学习单',
      '包含预习、探究、巩固各环节'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'exam_paper_generator',
    name: '考试命题助手',
    description: '生成指定类型的测试卷，包含题目、答案和评分标准',
    category: EduToolCategory.HOMEWORK_EVALUATION,
    status: 'active',
    icon: 'FileTextOutlined',
    tags: ['命题', '测试卷', '答案', '评分标准'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.8,
    usageCount: 0,
    config: {
      requiredFields: ['grade', 'subject', 'examType', 'examDuration', 'knowledgePoints'],
      optionalFields: ['difficultyRatio'],
      outputFormat: 'markdown',
      estimatedTime: '3-5分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        grade: {
          type: 'string',
          title: '年级',
          description: '选择考试年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        subject: {
          type: 'string',
          title: '学科',
          description: '选择考试学科',
          enum: ['语文', '数学', '英语', '物理', '化学', '生物', '历史', '地理', '政治'],
          required: true
        },
        examType: {
          type: 'string',
          title: '考试类型',
          description: '选择考试类型',
          enum: ['单元测试', '期中考试', '期末考试', '随堂练习'],
          required: true
        },
        examDuration: {
          type: 'string',
          title: '考试时长',
          description: '考试时间限制',
          enum: ['40分钟', '60分钟', '90分钟', '120分钟'],
          required: true
        },
        knowledgePoints: {
          type: 'string',
          title: '知识点覆盖',
          description: '列出必考知识点',
          placeholder: '请列出需要考察的主要知识点',
          multiline: true,
          required: true
        },
        difficultyRatio: {
          type: 'string',
          title: '难度比例',
          description: '基础:中等:提高的比例',
          enum: ['6:3:1', '7:2:1', '8:2:0'],
          default: '6:3:1'
        }
      },
      required: ['grade', 'subject', 'examType', 'examDuration', 'knowledgePoints']
    },
    promptTemplate: 'homework_evaluation_exam_generator',
    outputFormat: 'markdown',
    estimatedTime: '3-5分钟',
    usageInstructions: [
      '设置考试基本信息',
      '列出必考知识点',
      '选择难度比例',
      '生成完整试卷含答案和评分标准'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'academic_evaluation_reporter',
    name: '学业评价报告生成器',
    description: '将学生成绩转化为详细的个性化分析报告',
    category: EduToolCategory.HOMEWORK_EVALUATION,
    status: 'active',
    icon: 'BarChartOutlined',
    tags: ['学业评价', '个性化报告', '成绩分析', '学习建议'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.7,
    usageCount: 0,
    config: {
      requiredFields: ['studentName', 'currentScores', 'classRank', 'progressTrend'],
      optionalFields: ['reportTone'],
      outputFormat: 'markdown',
      estimatedTime: '1分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        studentName: {
          type: 'string',
          title: '学生姓名',
          description: '学生的姓名',
          placeholder: '例如：张小明',
          required: true
        },
        currentScores: {
          type: 'string',
          title: '本次成绩',
          description: '各科分数情况',
          placeholder: '例如：语文85，数学92，英语78',
          multiline: true,
          required: true
        },
        classRank: {
          type: 'string',
          title: '班级排名',
          description: '在班级中的排名',
          placeholder: '例如：15/42',
          required: true
        },
        progressTrend: {
          type: 'string',
          title: '进退步情况',
          description: '较上次的变化',
          placeholder: '例如：较上次进步5分',
          required: true
        },
        reportTone: {
          type: 'string',
          title: '报告语气',
          description: '选择报告的语气风格',
          enum: ['客观专业', '温和鼓励'],
          default: '温和鼓励'
        }
      },
      required: ['studentName', 'currentScores', 'classRank', 'progressTrend']
    },
    promptTemplate: 'homework_evaluation_academic_report',
    outputFormat: 'markdown',
    estimatedTime: '1分钟',
    usageInstructions: [
      '填写学生基本信息和成绩',
      '输入排名和进退步情况',
      '选择报告语气风格',
      '生成200字个性化分析报告'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  // 👥 家校沟通类 (6个工具)
  {
    id: 'parent_meeting_speech_writer',
    name: '家长会发言稿生成器',
    description: '生成专业的家长会发言稿，包含班级情况、教学重点、家校配合建议',
    category: EduToolCategory.PARENT_COMMUNICATION,
    status: 'active',
    icon: 'SoundOutlined',
    tags: ['家长会', '发言稿', '班级管理', '家校合作'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.8,
    usageCount: 0,
    config: {
      requiredFields: ['meetingType', 'gradeClass', 'meetingDuration', 'keyTopics'],
      optionalFields: ['specialNotes', 'speechStyle'],
      outputFormat: 'markdown',
      estimatedTime: '2-3分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        meetingType: {
          type: 'string',
          title: '会议类型',
          description: '选择家长会类型',
          enum: ['期中家长会', '期末家长会', '专题家长会', '新学期家长会'],
          required: true
        },
        gradeClass: {
          type: 'string',
          title: '班级',
          description: '年级班级',
          placeholder: '例如：三年级2班',
          required: true
        },
        meetingDuration: {
          type: 'string',
          title: '会议时长',
          description: '预计发言时间',
          enum: ['15分钟', '20分钟', '30分钟'],
          default: '20分钟',
          required: true
        },
        keyTopics: {
          type: 'string',
          title: '重点内容',
          description: '需要重点讲的内容',
          placeholder: '1. 班级整体情况\n2. 本阶段教学重点\n3. 存在问题\n4. 家校配合建议',
          multiline: true,
          required: true
        },
        specialNotes: {
          type: 'string',
          title: '特殊说明',
          description: '需要特别说明的内容',
          placeholder: '例如：需要表扬的学生、需要重点关注的问题',
          multiline: true
        },
        speechStyle: {
          type: 'string',
          title: '语气风格',
          description: '选择发言的语气风格',
          enum: ['正式严肃', '轻松亲切'],
          default: '轻松亲切'
        }
      },
      required: ['meetingType', 'gradeClass', 'meetingDuration', 'keyTopics']
    },
    promptTemplate: 'parent_communication_meeting_speech',
    outputFormat: 'markdown',
    estimatedTime: '2-3分钟',
    usageInstructions: [
      '选择会议类型和时长',
      '填写班级和重点内容',
      '可添加特殊说明',
      '生成结构完整的发言稿'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'sensitive_issue_communication_guide',
    name: '敏感问题沟通话术生成器',
    description: '为处理学生问题提供专业的家长沟通话术和策略',
    category: EduToolCategory.PARENT_COMMUNICATION,
    status: 'active',
    icon: 'MessageOutlined',
    tags: ['敏感问题', '沟通技巧', '家长关系', '问题处理'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.9,
    usageCount: 0,
    config: {
      requiredFields: ['problemType', 'childBehavior', 'parentType', 'communicationGoal'],
      optionalFields: [],
      outputFormat: 'markdown',
      estimatedTime: '2分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        problemType: {
          type: 'string',
          title: '问题类型',
          description: '需要沟通的问题类型',
          enum: ['学习严重落后', '行为问题', '同伴关系问题', '情绪问题', '疑似特殊需求'],
          required: true
        },
        childBehavior: {
          type: 'string',
          title: '孩子表现',
          description: '具体的行为表现',
          placeholder: '请客观描述孩子的具体行为表现',
          multiline: true,
          required: true
        },
        parentType: {
          type: 'string',
          title: '家长特点',
          description: '家长的性格特点',
          enum: ['配合型', '溺爱型', '忙碌型', '推责型', '焦虑型'],
          required: true
        },
        communicationGoal: {
          type: 'string',
          title: '沟通目标',
          description: '希望达到的沟通效果',
          placeholder: '例如：获得家长理解和配合',
          multiline: true,
          required: true
        }
      },
      required: ['problemType', 'childBehavior', 'parentType', 'communicationGoal']
    },
    promptTemplate: 'parent_communication_sensitive_issues',
    outputFormat: 'markdown',
    estimatedTime: '2分钟',
    usageInstructions: [
      '选择问题类型和家长特点',
      '客观描述孩子的具体表现',
      '明确沟通目标',
      '获得开场语、问题描述、建议措施、结束语'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'home_visit_record_generator',
    name: '家访记录生成器',
    description: '整理家访情况，生成正式的家访记录报告',
    category: EduToolCategory.PARENT_COMMUNICATION,
    status: 'active',
    icon: 'HomeOutlined',
    tags: ['家访记录', '家庭情况', '教育协作', '记录整理'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.7,
    usageCount: 0,
    config: {
      requiredFields: ['studentName', 'visitDate', 'familySituation', 'visitKeyPoints'],
      optionalFields: [],
      outputFormat: 'markdown',
      estimatedTime: '1-2分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        studentName: {
          type: 'string',
          title: '学生姓名',
          description: '被访学生姓名',
          placeholder: '例如：王小明',
          required: true
        },
        visitDate: {
          type: 'string',
          title: '访问时间',
          description: '家访的具体时间',
          placeholder: '例如：2024年3月15日',
          required: true
        },
        familySituation: {
          type: 'string',
          title: '家庭情况',
          description: '家庭结构、经济状况、教育环境等',
          placeholder: '例如：三口之家，父母双职工，重视教育',
          multiline: true,
          required: true
        },
        visitKeyPoints: {
          type: 'string',
          title: '访谈要点',
          description: '家访过程中的重要内容',
          placeholder: '- 学生在家表现：\n- 家长反映问题：\n- 教师反馈内容：\n- 达成共识：',
          multiline: true,
          required: true
        }
      },
      required: ['studentName', 'visitDate', 'familySituation', 'visitKeyPoints']
    },
    promptTemplate: 'parent_communication_home_visit_record',
    outputFormat: 'markdown',
    estimatedTime: '1-2分钟',
    usageInstructions: [
      '填写学生基本信息和访问时间',
      '描述家庭情况',
      '记录访谈要点',
      '生成300字正式家访记录'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'class_notice_optimizer',
    name: '班级通知优化器',
    description: '将普通通知改写为更专业得体的家长通知',
    category: EduToolCategory.PARENT_COMMUNICATION,
    status: 'active',
    icon: 'NotificationOutlined',
    tags: ['班级通知', '文字优化', '家长沟通', '专业表达'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.6,
    usageCount: 0,
    config: {
      requiredFields: ['originalNotice', 'noticeType', 'targetAudience'],
      optionalFields: [],
      outputFormat: 'text',
      estimatedTime: '30秒',
    },
    inputSchema: {
      type: 'object',
      properties: {
        originalNotice: {
          type: 'string',
          title: '原始通知',
          description: '需要优化的通知内容',
          placeholder: '例如：明天交班费50元',
          multiline: true,
          required: true
        },
        noticeType: {
          type: 'string',
          title: '通知类型',
          description: '通知的具体类型',
          enum: ['收费通知', '活动通知', '配合要求', '重要提醒', '其他'],
          required: true
        },
        targetAudience: {
          type: 'string',
          title: '目标群体',
          description: '通知的对象范围',
          enum: ['全体家长', '部分家长'],
          default: '全体家长',
          required: true
        }
      },
      required: ['originalNotice', 'noticeType', 'targetAudience']
    },
    promptTemplate: 'parent_communication_notice_optimizer',
    outputFormat: 'text',
    estimatedTime: '30秒',
    usageInstructions: [
      '粘贴需要优化的原始通知',
      '选择通知类型和目标群体',
      '系统将优化为专业得体的表达',
      '包含原因说明、用途、礼貌用语'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'praise_letter_customizer',
    name: '表扬信个性定制器',
    description: '为学生的优秀表现写个性化的家长表扬信',
    category: EduToolCategory.PARENT_COMMUNICATION,
    status: 'active',
    icon: 'TrophyOutlined',
    tags: ['表扬信', '正向激励', '家校协作', '学生表扬'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.9,
    usageCount: 0,
    config: {
      requiredFields: ['studentName', 'praiseReason', 'specificExample', 'letterGoal'],
      optionalFields: ['childUsualPerformance', 'letterLength', 'letterTone'],
      outputFormat: 'markdown',
      estimatedTime: '1分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        studentName: {
          type: 'string',
          title: '学生姓名',
          description: '要表扬的学生姓名',
          placeholder: '例如：李小华',
          required: true
        },
        praiseReason: {
          type: 'string',
          title: '表扬原因',
          description: '值得表扬的具体原因',
          enum: ['学习进步明显', '优秀表现', '帮助他人', '品德表现', '特长展示', '其他'],
          required: true
        },
        specificExample: {
          type: 'string',
          title: '具体事例',
          description: '具体的表现事例',
          placeholder: '请详细描述学生的具体表现',
          multiline: true,
          required: true
        },
        childUsualPerformance: {
          type: 'string',
          title: '孩子平时表现',
          description: '学生平时的表现情况',
          placeholder: '例如：平时比较内向，这次主动发言很难得',
          multiline: true
        },
        letterGoal: {
          type: 'string',
          title: '写信目的',
          description: '写这封表扬信的目的',
          enum: ['激励孩子', '感谢家长', '分享喜悦', '增进沟通'],
          default: '激励孩子',
          required: true
        },
        letterLength: {
          type: 'string',
          title: '信件长度',
          description: '表扬信的篇幅',
          enum: ['150字', '200字'],
          default: '200字'
        },
        letterTone: {
          type: 'string',
          title: '语气风格',
          description: '表扬信的语气',
          enum: ['正式', '亲切', '热情'],
          default: '亲切'
        }
      },
      required: ['studentName', 'praiseReason', 'specificExample', 'letterGoal']
    },
    promptTemplate: 'parent_communication_praise_letter',
    outputFormat: 'markdown',
    estimatedTime: '1分钟',
    usageInstructions: [
      '填写学生姓名和表扬原因',
      '详细描述具体事例',
      '选择写信目的和语气风格',
      '生成个性化的表扬信'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'family_education_advisor',
    name: '家庭教育指导建议生成器',
    description: '针对孩子的具体问题，提供专业的家庭教育指导建议',
    category: EduToolCategory.PARENT_COMMUNICATION,
    status: 'active',
    icon: 'BulbOutlined',
    tags: ['家庭教育', '指导建议', '问题解决', '教育咨询'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.8,
    usageCount: 0,
    config: {
      requiredFields: ['problemType', 'childAge', 'problemBehavior', 'parentConcern'],
      optionalFields: [],
      outputFormat: 'markdown',
      estimatedTime: '2分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        problemType: {
          type: 'string',
          title: '问题类型',
          description: '孩子遇到的问题类型',
          enum: ['沉迷手机', '不爱读书', '拖延症', '注意力不集中', '社交问题', '情绪管理', '其他'],
          required: true
        },
        childAge: {
          type: 'string',
          title: '孩子年龄',
          description: '孩子的年龄',
          enum: ['6-8岁', '9-11岁', '12-14岁', '15-17岁'],
          required: true
        },
        problemBehavior: {
          type: 'string',
          title: '问题表现',
          description: '孩子的具体行为表现',
          placeholder: '请详细描述孩子的具体问题行为',
          multiline: true,
          required: true
        },
        parentConcern: {
          type: 'string',
          title: '家长困扰',
          description: '家长的具体困扰和担心',
          placeholder: '例如：担心影响学习成绩',
          multiline: true,
          required: true
        }
      },
      required: ['problemType', 'childAge', 'problemBehavior', 'parentConcern']
    },
    promptTemplate: 'parent_communication_family_education_advisor',
    outputFormat: 'markdown',
    estimatedTime: '2分钟',
    usageInstructions: [
      '选择问题类型和孩子年龄',
      '详细描述问题行为',
      '说明家长的困扰',
      '获得专业的教育指导建议'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  // 🌟 学生个性化支持类 (6个工具)
  {
    id: 'student_observation_assistant',
    name: '学生观察记录助手',
    description: '整理学生成长记录，生成行为模式分析和发展建议',
    category: EduToolCategory.STUDENT_SUPPORT,
    status: 'active',
    icon: 'EyeOutlined',
    tags: ['观察记录', '成长档案', '行为分析', '个性发展'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.7,
    usageCount: 0,
    config: {
      requiredFields: ['studentName', 'observationPeriod', 'behaviorPerformance'],
      optionalFields: [],
      outputFormat: 'markdown',
      estimatedTime: '1-2分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        studentName: {
          type: 'string',
          title: '学生姓名',
          description: '被观察学生的姓名',
          placeholder: '例如：张小明',
          required: true
        },
        observationPeriod: {
          type: 'string',
          title: '观察时段',
          description: '观察记录的时间范围',
          enum: ['本周', '本月', '本学期'],
          required: true
        },
        behaviorPerformance: {
          type: 'string',
          title: '行为表现',
          description: '学生在各方面的具体表现',
          placeholder: '学习方面：\n纪律方面：\n人际交往：\n特殊事件：',
          multiline: true,
          required: true
        }
      },
      required: ['studentName', 'observationPeriod', 'behaviorPerformance']
    },
    promptTemplate: 'student_support_observation_assistant',
    outputFormat: 'markdown',
    estimatedTime: '1-2分钟',
    usageInstructions: [
      '填写学生姓名和观察时段',
      '详细描述学生的行为表现',
      '系统将生成专业的观察分析报告',
      '包含行为模式总结和发展建议'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'individual_education_planner',
    name: '个别教育方案设计器',
    description: '为特殊需求学生制定个性化教育辅导计划',
    category: EduToolCategory.STUDENT_SUPPORT,
    status: 'active',
    icon: 'UserOutlined',
    tags: ['个别教育', '特殊需求', '辅导计划', '因材施教'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.8,
    usageCount: 0,
    config: {
      requiredFields: ['studentType', 'studentSituation', 'planPeriod'],
      optionalFields: ['triedMethods', 'availableResources'],
      outputFormat: 'markdown',
      estimatedTime: '2-3分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        studentType: {
          type: 'string',
          title: '特殊需求类型',
          description: '学生的特殊需求类型',
          enum: ['注意力缺陷', '学习困难', '情绪问题', '行为问题', '其他'],
          required: true
        },
        studentSituation: {
          type: 'string',
          title: '学生情况',
          description: '学生的年龄、性别、具体表现',
          placeholder: '请详细描述学生的基本情况和具体表现',
          multiline: true,
          required: true
        },
        planPeriod: {
          type: 'string',
          title: '计划周期',
          description: '教育方案的实施周期',
          enum: ['一个月', '一学期'],
          required: true
        },
        triedMethods: {
          type: 'string',
          title: '已尝试方法',
          description: '之前已经尝试过的教育方法',
          placeholder: '列出之前尝试过但效果不佳的方法',
          multiline: true
        },
        availableResources: {
          type: 'string',
          title: '可用资源',
          description: '可以利用的教育资源',
          placeholder: '例如：心理老师、特教资源、家长配合等',
          multiline: true
        }
      },
      required: ['studentType', 'studentSituation', 'planPeriod']
    },
    promptTemplate: 'student_support_individual_education_planner',
    outputFormat: 'markdown',
    estimatedTime: '2-3分钟',
    usageInstructions: [
      '选择学生的特殊需求类型',
      '详细描述学生的具体情况',
      '设置计划实施周期',
      '系统将生成个性化的教育方案'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'final_comment_generator',
    name: '期末评语智能生成器',
    description: '基于学生表现生成个性化的期末评语',
    category: EduToolCategory.STUDENT_SUPPORT,
    status: 'active',
    icon: 'FormOutlined',
    tags: ['期末评语', '个性化', '学生评价', '综合素质'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.9,
    usageCount: 0,
    config: {
      requiredFields: ['studentName', 'gender', 'personalityTraits', 'learningPerformance'],
      optionalFields: ['specialTalents', 'progressAreas', 'improvementAreas', 'commentLength', 'styleRequirement'],
      outputFormat: 'text',
      estimatedTime: '30秒',
    },
    inputSchema: {
      type: 'object',
      properties: {
        studentName: {
          type: 'string',
          title: '学生姓名',
          description: '学生的姓名',
          placeholder: '例如：李小华',
          required: true
        },
        gender: {
          type: 'string',
          title: '性别',
          description: '学生性别',
          enum: ['男', '女'],
          required: true
        },
        personalityTraits: {
          type: 'string',
          title: '性格特点',
          description: '学生的性格特征',
          enum: ['活泼', '内向', '认真', '马虎'],
          required: true
        },
        learningPerformance: {
          type: 'string',
          title: '学习表现',
          description: '学生的学习情况',
          enum: ['优秀', '良好', '一般', '需努力'],
          required: true
        },
        specialTalents: {
          type: 'string',
          title: '特长爱好',
          description: '学生的特长和爱好',
          placeholder: '例如：绘画、体育、音乐等',
          multiline: true
        },
        progressAreas: {
          type: 'string',
          title: '进步之处',
          description: '本学期明显进步的方面',
          placeholder: '具体描述学生的进步表现',
          multiline: true
        },
        improvementAreas: {
          type: 'string',
          title: '需改进处',
          description: '需要改进的方面',
          placeholder: '指出需要努力的方向',
          multiline: true
        },
        commentLength: {
          type: 'string',
          title: '评语字数',
          description: '评语的长度要求',
          enum: ['100-150字'],
          default: '100-150字'
        },
        styleRequirement: {
          type: 'string',
          title: '风格要求',
          description: '评语的人称风格',
          enum: ['用第二人称"你"', '用第三人称"该生"'],
          default: '用第二人称"你"'
        }
      },
      required: ['studentName', 'gender', 'personalityTraits', 'learningPerformance']
    },
    promptTemplate: 'student_support_final_comment_generator',
    outputFormat: 'text',
    estimatedTime: '30秒',
    usageInstructions: [
      '填写学生基本信息',
      '描述学生性格和学习表现',
      '可选填特长和进步情况',
      '生成个性化的期末评语'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'student_conversation_planner',
    name: '学生谈话提纲设计器',
    description: '为不同原因的师生谈话设计专业的谈话提纲',
    category: EduToolCategory.STUDENT_SUPPORT,
    status: 'active',
    icon: 'MessageOutlined',
    tags: ['师生谈话', '心理疏导', '问题解决', '沟通技巧'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.6,
    usageCount: 0,
    config: {
      requiredFields: ['conversationReason', 'studentCharacteristics', 'conversationGoal'],
      optionalFields: ['timeArrangement'],
      outputFormat: 'markdown',
      estimatedTime: '1分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        conversationReason: {
          type: 'string',
          title: '谈话原因',
          description: '进行师生谈话的原因',
          enum: ['学习退步', '违纪', '心理问题', '生涯规划'],
          required: true
        },
        studentCharacteristics: {
          type: 'string',
          title: '学生特点',
          description: '学生的性格描述',
          placeholder: '例如：内向敏感、外向活泼、固执己见等',
          multiline: true,
          required: true
        },
        conversationGoal: {
          type: 'string',
          title: '谈话目标',
          description: '希望通过谈话达到的目标',
          placeholder: '例如：帮助学生认识问题、制定改进计划等',
          multiline: true,
          required: true
        },
        timeArrangement: {
          type: 'string',
          title: '时间安排',
          description: '谈话的预计时长',
          enum: ['10-15分钟'],
          default: '10-15分钟'
        }
      },
      required: ['conversationReason', 'studentCharacteristics', 'conversationGoal']
    },
    promptTemplate: 'student_support_conversation_planner',
    outputFormat: 'markdown',
    estimatedTime: '1分钟',
    usageInstructions: [
      '选择谈话原因',
      '描述学生特点',
      '明确谈话目标',
      '获得结构化的谈话提纲'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'special_student_care_planner',
    name: '特殊学生关爱计划设计器',
    description: '为留守儿童、单亲家庭等特殊学生制定系统的关爱计划',
    category: EduToolCategory.STUDENT_SUPPORT,
    status: 'active',
    icon: 'HeartFilled',
    tags: ['特殊学生', '关爱计划', '留守儿童', '心理支持'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.8,
    usageCount: 0,
    config: {
      requiredFields: ['studentType', 'basicSituation', 'currentDifficulties', 'termGoals'],
      optionalFields: [],
      outputFormat: 'markdown',
      estimatedTime: '2分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        studentType: {
          type: 'string',
          title: '特殊学生类型',
          description: '学生的特殊情况类型',
          enum: ['留守儿童', '单亲家庭', '贫困生', '其他'],
          required: true
        },
        basicSituation: {
          type: 'string',
          title: '学生基本情况',
          description: '学生的基本情况描述',
          placeholder: '包括家庭情况、性格特点、学习状况等',
          multiline: true,
          required: true
        },
        currentDifficulties: {
          type: 'string',
          title: '现有困难',
          description: '学生目前面临的主要困难',
          placeholder: '学习/生活/心理方面的具体困难',
          multiline: true,
          required: true
        },
        termGoals: {
          type: 'string',
          title: '学期目标',
          description: '本学期希望帮助学生达到的目标',
          placeholder: '具体可达成的关爱目标',
          multiline: true,
          required: true
        }
      },
      required: ['studentType', 'basicSituation', 'currentDifficulties', 'termGoals']
    },
    promptTemplate: 'student_support_special_care_planner',
    outputFormat: 'markdown',
    estimatedTime: '2分钟',
    usageInstructions: [
      '选择特殊学生类型',
      '详细描述学生基本情况',
      '说明现有困难和学期目标',
      '生成系统的关爱计划'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  {
    id: 'student_interest_discoverer',
    name: '学生兴趣发现器',
    description: '通过系统观察和测评发现学生的兴趣特长',
    category: EduToolCategory.STUDENT_SUPPORT,
    status: 'active',
    icon: 'StarOutlined',
    tags: ['兴趣发现', '特长挖掘', '个性发展', '多元评价'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.7,
    usageCount: 0,
    config: {
      requiredFields: ['grade', 'observationPeriod'],
      optionalFields: [],
      outputFormat: 'markdown',
      estimatedTime: '2分钟',
    },
    inputSchema: {
      type: 'object',
      properties: {
        grade: {
          type: 'string',
          title: '年级',
          description: '学生所在年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        observationPeriod: {
          type: 'string',
          title: '观察周期',
          description: '进行兴趣观察的时间周期',
          enum: ['2周', '1个月'],
          default: '1个月',
          required: true
        }
      },
      required: ['grade', 'observationPeriod']
    },
    promptTemplate: 'student_support_interest_discoverer',
    outputFormat: 'markdown',
    estimatedTime: '2分钟',
    usageInstructions: [
      '选择学生年级',
      '设置观察周期',
      '获得系统的兴趣发现方案',
      '包含观察记录表和评价建议'
    ],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },

  // 📊 班级管理类 (6个工具)
  {
    id: 'class_rules_assistant',
    name: '班规制定助手',
    description: '结合学校文化和班级特点，制定符合学生年龄特征的班级管理制度和行为规范',
    category: EduToolCategory.CLASS_MANAGEMENT,
    status: 'active',
    icon: 'SettingOutlined',
    tags: ['班规制定', '班级制度', '行为规范', '管理体系'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.7,
    usageCount: 0,
    config: {
      requiredFields: ['grade', 'classSize', 'managementFocus'],
      optionalFields: ['schoolCulture', 'existingRules', 'specialNeeds'],
      outputFormat: 'markdown',
      estimatedTime: '3-5分钟'
    },
    inputSchema: {
      type: 'object',
      properties: {
        grade: {
          type: 'string',
          title: '年级',
          description: '班级所在年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        classSize: {
          type: 'number',
          title: '班级人数',
          description: '班级学生总人数',
          default: 40,
          required: true
        },
        managementFocus: {
          type: 'string',
          title: '管理重点',
          description: '班级管理的主要关注点',
          enum: ['学习习惯', '纪律秩序', '品德培养', '团队合作', '个性发展', '综合素质'],
          required: true
        },
        schoolCulture: {
          type: 'string',
          title: '学校文化特色',
          description: '学校的办学理念或文化特色',
          placeholder: '如：和谐发展、创新教育、传统文化等',
          multiline: true
        },
        existingRules: {
          type: 'string',
          title: '现有规章制度',
          description: '学校已有的相关制度要求',
          placeholder: '如有学校统一要求可在此填写',
          multiline: true
        },
        specialNeeds: {
          type: 'string',
          title: '特殊需求',
          description: '班级特殊情况说明',
          placeholder: '如特殊学生、特色班级等需要考虑的因素',
          multiline: true
        }
      },
      required: ['grade', 'classSize', 'managementFocus']
    },
    promptTemplate: 'class_management_rules',
    outputFormat: 'markdown',
    estimatedTime: '3-5分钟',
    usageInstructions: [
      '选择班级年级和规模',
      '明确管理重点和方向',
      '补充学校文化和特殊需求',
      '获得完整的班规制度体系'
    ],
    examples: [{
      title: '小学三年级班规制定',
      input: { grade: '三年级', classSize: 38, managementFocus: '学习习惯', schoolCulture: '和谐发展，快乐成长' },
      output: '# 三年级班级管理制度\n\n## 总则\n基于和谐发展理念...',
      description: '为三年级制定以学习习惯培养为重点的班规'
    }],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },
  {
    id: 'seating_arrangement_optimizer',
    name: '座位安排优化器',
    description: '综合考虑学生身高、视力、学习状况、性格特点等因素，制定科学合理的座位安排方案',
    category: EduToolCategory.CLASS_MANAGEMENT,
    status: 'active',
    icon: 'TableOutlined',
    tags: ['座位安排', '班级布局', '因材施教', '空间管理'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.6,
    usageCount: 0,
    config: {
      requiredFields: ['classSize', 'classroomLayout', 'arrangementPrinciple'],
      optionalFields: ['studentInfo', 'specialRequirements', 'rotationPeriod'],
      outputFormat: 'html',
      estimatedTime: '2-3分钟'
    },
    inputSchema: {
      type: 'object',
      properties: {
        classSize: {
          type: 'number',
          title: '班级人数',
          description: '班级学生总人数',
          default: 40,
          required: true
        },
        classroomLayout: {
          type: 'string',
          title: '教室布局',
          description: '教室的座位排列方式',
          enum: ['传统排列(6排6-8列)', '小组合作(4-6人桌)', 'U形排列', 'L形排列', '其他'],
          required: true
        },
        arrangementPrinciple: {
          type: 'string',
          title: '排座原则',
          description: '座位安排的主要考虑因素',
          enum: ['身高优先', '视力保护', '学习互助', '纪律管理', '性格互补', '综合考量'],
          required: true
        },
        studentInfo: {
          type: 'string',
          title: '学生基本信息',
          description: '学生特殊情况说明(可选)',
          placeholder: '如：张三-近视-需坐前排；李四-性格内向-需配外向同桌',
          multiline: true
        },
        specialRequirements: {
          type: 'string',
          title: '特殊要求',
          description: '其他需要考虑的因素',
          placeholder: '如：左撇子学生、行动不便学生等特殊需求',
          multiline: true
        },
        rotationPeriod: {
          type: 'string',
          title: '轮换周期',
          description: '座位调整的频率',
          enum: ['每周', '每两周', '每月', '每学期', '固定不变'],
          default: '每月'
        }
      },
      required: ['classSize', 'classroomLayout', 'arrangementPrinciple']
    },
    promptTemplate: 'class_management_seating',
    outputFormat: 'html',
    estimatedTime: '2-3分钟',
    usageInstructions: [
      '输入班级人数和教室布局',
      '选择座位安排的主要原则',
      '可选择性添加学生特殊情况',
      '生成座位图和调整建议'
    ],
    examples: [{
      title: '40人班级座位优化',
      input: { classSize: 40, classroomLayout: '传统排列(6排6-8列)', arrangementPrinciple: '综合考量', rotationPeriod: '每月' },
      output: '座位安排图表和调整策略...',
      description: '为40人班级制定综合考量的座位安排'
    }],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },
  {
    id: 'class_committee_election_planner',
    name: '班委选举策划师',
    description: '设计民主透明的班干部选举流程，包含岗位设置、选举规则、候选人演讲等环节',
    category: EduToolCategory.CLASS_MANAGEMENT,
    status: 'active',
    icon: 'TeamOutlined',
    tags: ['班委选举', '民主管理', '学生自治', '岗位设置'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.5,
    usageCount: 0,
    config: {
      requiredFields: ['grade', 'classSize', 'electionType'],
      optionalFields: ['existingPositions', 'specialRequirements', 'electionGoals'],
      outputFormat: 'markdown',
      estimatedTime: '4-6分钟'
    },
    inputSchema: {
      type: 'object',
      properties: {
        grade: {
          type: 'string',
          title: '年级',
          description: '班级所在年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        classSize: {
          type: 'number',
          title: '班级人数',
          description: '班级学生总人数',
          default: 40,
          required: true
        },
        electionType: {
          type: 'string',
          title: '选举类型',
          description: '班委选举的性质',
          enum: ['新班组建', '换届选举', '补充选举', '调整改选'],
          required: true
        },
        existingPositions: {
          type: 'string',
          title: '现有班委岗位',
          description: '当前班级已有的班委岗位',
          placeholder: '如：班长、学习委员、纪律委员等',
          multiline: true
        },
        specialRequirements: {
          type: 'string',
          title: '特殊要求',
          description: '选举过程中的特殊考虑',
          placeholder: '如：性别平衡、轮岗制度、能力要求等',
          multiline: true
        },
        electionGoals: {
          type: 'string',
          title: '选举目标',
          description: '希望通过选举达到的目标',
          enum: ['提高班级凝聚力', '培养学生责任感', '完善班级管理', '促进民主意识', '发现学生特长'],
          default: '完善班级管理'
        }
      },
      required: ['grade', 'classSize', 'electionType']
    },
    promptTemplate: 'class_management_election',
    outputFormat: 'markdown',
    estimatedTime: '4-6分钟',
    usageInstructions: [
      '填写班级基本信息和选举类型',
      '说明现有岗位和特殊要求',
      '明确选举目标和期望',
      '获得完整的选举策划方案'
    ],
    examples: [{
      title: '初一新班班委选举',
      input: { grade: '初一', classSize: 42, electionType: '新班组建', electionGoals: '培养学生责任感' },
      output: '# 初一新班班委选举方案\n\n## 岗位设置\n...',
      description: '为初一新班制定班委选举完整流程'
    }],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },
  {
    id: 'theme_class_meeting_designer',
    name: '主题班会设计师',
    description: '围绕德育目标和时事热点，设计富有教育意义的主题班会活动方案',
    category: EduToolCategory.CLASS_MANAGEMENT,
    status: 'active',
    icon: 'BulbOutlined',
    tags: ['主题班会', '德育教育', '班级活动', '价值观培养'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.8,
    usageCount: 0,
    config: {
      requiredFields: ['grade', 'meetingTheme', 'educationGoal'],
      optionalFields: ['timeLength', 'availableResources', 'studentCharacteristics'],
      outputFormat: 'markdown',
      estimatedTime: '5-8分钟'
    },
    inputSchema: {
      type: 'object',
      properties: {
        grade: {
          type: 'string',
          title: '年级',
          description: '班级所在年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        meetingTheme: {
          type: 'string',
          title: '班会主题',
          description: '主题班会的核心议题',
          enum: ['感恩教育', '诚信品格', '团队合作', '理想信念', '安全教育', '环保意识', '传统文化', '生涯规划', '心理健康', '自定义主题'],
          required: true
        },
        customTheme: {
          type: 'string',
          title: '自定义主题',
          description: '如选择"自定义主题"，请具体说明',
          placeholder: '请输入具体的主题内容',
        },
        educationGoal: {
          type: 'string',
          title: '教育目标',
          description: '希望通过班会达到的教育效果',
          placeholder: '如：培养学生的感恩意识，提高团队合作能力等',
          multiline: true,
          required: true
        },
        timeLength: {
          type: 'string',
          title: '活动时长',
          description: '班会活动的预计时间',
          enum: ['20-30分钟', '40-45分钟', '1小时', '1.5小时'],
          default: '40-45分钟'
        },
        availableResources: {
          type: 'string',
          title: '可用资源',
          description: '班会可使用的资源条件',
          placeholder: '如：多媒体设备、道具、场地等',
          multiline: true
        },
        studentCharacteristics: {
          type: 'string',
          title: '学生特点',
          description: '班级学生的整体特征',
          placeholder: '如：活泼好动、内向安静、基础较好等',
          multiline: true
        }
      },
      required: ['grade', 'meetingTheme', 'educationGoal']
    },
    promptTemplate: 'class_management_meeting',
    outputFormat: 'markdown',
    estimatedTime: '5-8分钟',
    usageInstructions: [
      '选择班级年级和班会主题',
      '明确教育目标和期望效果',
      '补充时间、资源等限制条件',
      '获得完整的主题班会设计方案'
    ],
    examples: [{
      title: '高一感恩教育主题班会',
      input: { grade: '高一', meetingTheme: '感恩教育', educationGoal: '培养学生感恩父母、感恩老师、感恩社会的意识', timeLength: '40-45分钟' },
      output: '# 感恩教育主题班会设计方案\n\n## 活动目标\n...',
      description: '为高一学生设计感恩教育主题班会'
    }],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },
  {
    id: 'class_culture_builder',
    name: '班级文化建设师',
    description: '打造独特的班级文化氛围，包含班级口号、文化墙、精神标识等文化元素设计',
    category: EduToolCategory.CLASS_MANAGEMENT,
    status: 'active',
    icon: 'StarOutlined',
    tags: ['班级文化', '文化建设', '班级特色', '精神文明'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.6,
    usageCount: 0,
    config: {
      requiredFields: ['grade', 'cultureTheme', 'buildingFocus'],
      optionalFields: ['classCharacteristics', 'existingCulture', 'budgetRange'],
      outputFormat: 'markdown',
      estimatedTime: '6-10分钟'
    },
    inputSchema: {
      type: 'object',
      properties: {
        grade: {
          type: 'string',
          title: '年级',
          description: '班级所在年级',
          enum: ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级', '初一', '初二', '初三', '高一', '高二', '高三'],
          required: true
        },
        cultureTheme: {
          type: 'string',
          title: '文化主题',
          description: '班级文化的核心主题',
          enum: ['学习进取', '团结友爱', '创新探索', '诚信品格', '阳光向上', '传统文化', '国际视野', '自定义主题'],
          required: true
        },
        customTheme: {
          type: 'string',
          title: '自定义主题',
          description: '如选择"自定义主题"，请具体描述',
          placeholder: '请描述您希望的班级文化主题'
        },
        buildingFocus: {
          type: 'string',
          title: '建设重点',
          description: '班级文化建设的主要方向',
          enum: ['环境布置', '制度文化', '活动文化', '精神文化', '综合建设'],
          required: true
        },
        classCharacteristics: {
          type: 'string',
          title: '班级特色',
          description: '班级现有的特点和优势',
          placeholder: '如：学习氛围浓厚、文艺特长突出、体育成绩优秀等',
          multiline: true
        },
        existingCulture: {
          type: 'string',
          title: '现有文化基础',
          description: '班级已有的文化元素',
          placeholder: '如：现有标语、装饰、传统活动等',
          multiline: true
        },
        budgetRange: {
          type: 'string',
          title: '预算范围',
          description: '文化建设的大致预算',
          enum: ['100元以下', '100-300元', '300-500元', '500-1000元', '1000元以上', '暂无预算'],
          default: '暂无预算'
        }
      },
      required: ['grade', 'cultureTheme', 'buildingFocus']
    },
    promptTemplate: 'class_management_culture',
    outputFormat: 'markdown',
    estimatedTime: '6-10分钟',
    usageInstructions: [
      '选择班级年级和文化主题',
      '明确建设重点和方向',
      '补充班级特色和现有基础',
      '获得全方位的文化建设方案'
    ],
    examples: [{
      title: '四年级创新探索文化建设',
      input: { grade: '四年级', cultureTheme: '创新探索', buildingFocus: '综合建设', classCharacteristics: '学生想象力丰富，喜欢动手实验' },
      output: '# 创新探索班级文化建设方案\n\n## 总体设计\n...',
      description: '为四年级打造创新探索主题的班级文化'
    }],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  },
  {
    id: 'emergency_incident_handler',
    name: '突发事件处理助手',
    description: '针对班级管理中的各类突发事件，提供快速有效的处理流程和应对策略',
    category: EduToolCategory.CLASS_MANAGEMENT,
    status: 'active',
    icon: 'AlertOutlined',
    tags: ['突发事件', '应急处理', '危机管理', '预案制定'],
    version: '1.0.0',
    author: 'EduAI Team',
    rating: 4.7,
    usageCount: 0,
    config: {
      requiredFields: ['incidentType', 'urgencyLevel', 'involvedPersons'],
      optionalFields: ['incidentDescription', 'availableResources', 'timeConstraints'],
      outputFormat: 'markdown',
      estimatedTime: '3-5分钟'
    },
    inputSchema: {
      type: 'object',
      properties: {
        incidentType: {
          type: 'string',
          title: '事件类型',
          description: '突发事件的性质分类',
          enum: ['学生冲突', '意外伤害', '心理危机', '家长投诉', '学习问题', '纪律违规', '安全隐患', '其他紧急情况'],
          required: true
        },
        urgencyLevel: {
          type: 'string',
          title: '紧急程度',
          description: '事件的紧急和严重程度',
          enum: ['极度紧急(需立即处理)', '比较紧急(1小时内)', '一般紧急(当天处理)', '不太紧急(近期处理)'],
          required: true
        },
        involvedPersons: {
          type: 'string',
          title: '涉及人员',
          description: '事件涉及的人员情况',
          enum: ['单个学生', '多个学生', '师生关系', '家校关系', '同事关系', '外部人员'],
          required: true
        },
        incidentDescription: {
          type: 'string',
          title: '事件描述',
          description: '具体事件情况说明(可选)',
          placeholder: '简要描述事件的具体情况、时间、地点等',
          multiline: true
        },
        availableResources: {
          type: 'string',
          title: '可用资源',
          description: '处理事件时可以调用的资源',
          placeholder: '如：学校管理层支持、家长配合、同事协助等',
          multiline: true
        },
        timeConstraints: {
          type: 'string',
          title: '时间限制',
          description: '处理事件的时间约束',
          placeholder: '如：需要在家长到校前解决、需要在放学前处理等',
          multiline: true
        }
      },
      required: ['incidentType', 'urgencyLevel', 'involvedPersons']
    },
    promptTemplate: 'class_management_emergency',
    outputFormat: 'markdown',
    estimatedTime: '3-5分钟',
    usageInstructions: [
      '准确判断事件类型和紧急程度',
      '明确涉及人员和影响范围',
      '可选择性补充具体情况',
      '获得针对性的处理方案和预防措施'
    ],
    examples: [{
      title: '学生冲突处理方案',
      input: { incidentType: '学生冲突', urgencyLevel: '比较紧急(1小时内)', involvedPersons: '多个学生', incidentDescription: '课间两组学生因为篮球发生争执' },
      output: '# 学生冲突处理方案\n\n## 立即行动\n1. 分离冲突学生...',
      description: '处理学生间篮球争执的冲突事件'
    }],
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z'
  }
];

// 工具ID到工具映射
export const toolDefinitionsMap = new Map(
  eduToolDefinitions.map(tool => [tool.id, tool])
);

// 按分类获取工具
export function getToolsByCategory(category: EduToolCategory): EduTool[] {
  return eduToolDefinitions.filter(tool => tool.category === category);
}

// 获取工具定义
export function getToolDefinition(toolId: string): EduTool | undefined {
  return toolDefinitionsMap.get(toolId);
}

// 验证工具输入
export function validateToolInput(toolId: string, input: any): { isValid: boolean; errors: string[] } {
  const tool = getToolDefinition(toolId);
  if (!tool) {
    return { isValid: false, errors: ['工具不存在'] };
  }

  const errors: string[] = [];
  const { properties, required } = tool.inputSchema;

  // 检查必填字段
  for (const field of required) {
    if (!input[field] || (typeof input[field] === 'string' && input[field].trim() === '')) {
      errors.push(`${properties[field]?.title || field} 是必填字段`);
    }
  }

  // 检查字段类型和枚举值
  for (const [field, value] of Object.entries(input)) {
    if (value !== undefined && value !== null) {
      const fieldSchema = properties[field];
      if (fieldSchema) {
        // 检查枚举值
        if (fieldSchema.enum && !fieldSchema.enum.includes(value)) {
          errors.push(`${fieldSchema.title} 的值无效`);
        }
        
        // 检查字符串长度
        if (fieldSchema.type === 'string' && typeof value === 'string') {
          if (fieldSchema.maxLength && value.length > fieldSchema.maxLength) {
            errors.push(`${fieldSchema.title} 长度不能超过 ${fieldSchema.maxLength} 个字符`);
          }
          if (fieldSchema.minLength && value.length < fieldSchema.minLength) {
            errors.push(`${fieldSchema.title} 长度不能少于 ${fieldSchema.minLength} 个字符`);
          }
        }
      }
    }
  }

  return { isValid: errors.length === 0, errors };
}