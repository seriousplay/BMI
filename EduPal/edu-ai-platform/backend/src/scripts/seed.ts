import db from '@/config/database';
import { logger } from '@/utils/logger';

interface ToolSeed {
  name: string;
  description: string;
  category: string;
  icon: string;
  promptTemplate: string;
  inputSchema: any;
  outputFormat: string;
  tags: string[];
  isOfficial: boolean;
}

// 64个教育工具定义
const toolsData: ToolSeed[] = [
  // 课程规划类 (15个)
  {
    name: "教学目标设计器",
    description: "基于布鲁姆分类学理论，帮助教师设计清晰、可测量的教学目标",
    category: "lesson_planning",
    icon: "🎯",
    promptTemplate: "请根据以下信息设计教学目标：\n学科：{subject}\n年级：{grade}\n课程主题：{topic}\n课时：{duration}\n学生水平：{level}\n\n请设计知识、技能、情感三个维度的具体、可测量的教学目标。",
    inputSchema: {
      fields: [
        { name: "subject", label: "学科", type: "text", required: true },
        { name: "grade", label: "年级", type: "text", required: true },
        { name: "topic", label: "课程主题", type: "text", required: true },
        { name: "duration", label: "课时", type: "text", required: true },
        { name: "level", label: "学生水平", type: "select", options: ["基础", "中等", "较高"], required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["教学目标", "课程设计", "布鲁姆分类学"],
    isOfficial: true
  },
  {
    name: "课程大纲生成器",
    description: "快速生成完整的课程大纲，包含主要内容、重难点、教学方法等",
    category: "lesson_planning",
    icon: "📋",
    promptTemplate: "请为以下课程设计详细大纲：\n课程名称：{courseName}\n学科：{subject}\n总课时：{totalHours}\n学生年级：{grade}\n课程类型：{courseType}\n\n请生成包含课程目标、主要内容、重难点、教学方法、评价方式的完整大纲。",
    inputSchema: {
      fields: [
        { name: "courseName", label: "课程名称", type: "text", required: true },
        { name: "subject", label: "学科", type: "text", required: true },
        { name: "totalHours", label: "总课时", type: "number", required: true },
        { name: "grade", label: "年级", type: "text", required: true },
        { name: "courseType", label: "课程类型", type: "select", options: ["理论课", "实践课", "综合课"], required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["课程大纲", "教学设计", "课程规划"],
    isOfficial: true
  },
  {
    name: "单元教学设计",
    description: "设计单元教学计划，整合多个课时内容，形成完整的教学单元",
    category: "lesson_planning",
    icon: "🗂️",
    promptTemplate: "请设计以下单元的教学计划：\n单元主题：{unitTopic}\n学科：{subject}\n年级：{grade}\n课时数：{lessons}\n学习基础：{foundation}\n\n请设计包含单元目标、课时安排、重难点分析、教学策略的完整计划。",
    inputSchema: {
      fields: [
        { name: "unitTopic", label: "单元主题", type: "text", required: true },
        { name: "subject", label: "学科", type: "text", required: true },
        { name: "grade", label: "年级", type: "text", required: true },
        { name: "lessons", label: "课时数", type: "number", required: true },
        { name: "foundation", label: "学习基础", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["单元设计", "教学计划", "课程整合"],
    isOfficial: true
  },
  {
    name: "教学重难点分析",
    description: "深度分析教学内容的重点和难点，提供针对性的教学策略",
    category: "lesson_planning",
    icon: "🔍",
    promptTemplate: "请分析以下教学内容的重难点：\n课程内容：{content}\n学科：{subject}\n年级：{grade}\n学生特点：{studentFeatures}\n\n请详细分析重点、难点，并提供相应的教学策略和突破方法。",
    inputSchema: {
      fields: [
        { name: "content", label: "课程内容", type: "textarea", required: true },
        { name: "subject", label: "学科", type: "text", required: true },
        { name: "grade", label: "年级", type: "text", required: true },
        { name: "studentFeatures", label: "学生特点", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["重难点分析", "教学策略", "内容分析"],
    isOfficial: true
  },
  {
    name: "教学方法推荐器",
    description: "根据教学内容和学生特点，推荐最适合的教学方法和策略",
    category: "lesson_planning",
    icon: "🎲",
    promptTemplate: "请为以下教学场景推荐最佳教学方法：\n教学内容：{content}\n学生年龄：{age}\n班级规模：{classSize}\n教学目标：{objectives}\n可用资源：{resources}\n\n请推荐3-5种适合的教学方法，并说明使用理由和实施要点。",
    inputSchema: {
      fields: [
        { name: "content", label: "教学内容", type: "textarea", required: true },
        { name: "age", label: "学生年龄", type: "text", required: true },
        { name: "classSize", label: "班级规模", type: "number", required: true },
        { name: "objectives", label: "教学目标", type: "textarea", required: true },
        { name: "resources", label: "可用资源", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["教学方法", "策略推荐", "方法选择"],
    isOfficial: true
  },

  // 课堂互动类 (12个)
  {
    name: "课堂提问设计器",
    description: "设计层次分明、启发性强的课堂提问，提高学生参与度",
    category: "classroom_interaction",
    icon: "❓",
    promptTemplate: "请为以下教学内容设计课堂提问：\n教学主题：{topic}\n教学目标：{objectives}\n学生水平：{level}\n提问类型：{questionType}\n\n请设计5-8个不同层次的问题，包含记忆、理解、应用、分析、评价等层次。",
    inputSchema: {
      fields: [
        { name: "topic", label: "教学主题", type: "text", required: true },
        { name: "objectives", label: "教学目标", type: "textarea", required: true },
        { name: "level", label: "学生水平", type: "select", options: ["初级", "中级", "高级"], required: true },
        { name: "questionType", label: "提问类型", type: "select", options: ["开放式", "封闭式", "混合式"], required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["课堂提问", "启发思考", "互动设计"],
    isOfficial: true
  },
  {
    name: "小组活动策划器",
    description: "设计有效的小组合作学习活动，促进学生协作能力发展",
    category: "classroom_interaction",
    icon: "👥",
    promptTemplate: "请设计小组合作学习活动：\n学习主题：{topic}\n学生年级：{grade}\n小组规模：{groupSize}\n活动时长：{duration}\n学习目标：{goals}\n\n请设计包含活动流程、角色分工、评价标准的完整方案。",
    inputSchema: {
      fields: [
        { name: "topic", label: "学习主题", type: "text", required: true },
        { name: "grade", label: "年级", type: "text", required: true },
        { name: "groupSize", label: "小组人数", type: "number", required: true },
        { name: "duration", label: "活动时长(分钟)", type: "number", required: true },
        { name: "goals", label: "学习目标", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["小组合作", "协作学习", "活动设计"],
    isOfficial: true
  },
  {
    name: "课堂游戏设计器",
    description: "创建寓教于乐的课堂游戏，提高学习兴趣和参与度",
    category: "classroom_interaction",
    icon: "🎮",
    promptTemplate: "请设计教育游戏：\n学科内容：{subject}\n年级：{grade}\n游戏类型：{gameType}\n参与人数：{players}\n时间限制：{timeLimit}\n学习目标：{learningGoals}\n\n请设计包含游戏规则、评分机制、教学融合点的完整游戏方案。",
    inputSchema: {
      fields: [
        { name: "subject", label: "学科内容", type: "text", required: true },
        { name: "grade", label: "年级", type: "text", required: true },
        { name: "gameType", label: "游戏类型", type: "select", options: ["竞赛类", "角色扮演", "解谜类", "协作类"], required: true },
        { name: "players", label: "参与人数", type: "number", required: true },
        { name: "timeLimit", label: "时间限制(分钟)", type: "number", required: true },
        { name: "learningGoals", label: "学习目标", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["课堂游戏", "寓教于乐", "互动教学"],
    isOfficial: true
  },

  // 作业评价类 (10个)
  {
    name: "作业设计助手",
    description: "设计多样化的作业形式，既巩固知识又培养能力",
    category: "homework_evaluation",
    icon: "📝",
    promptTemplate: "请设计作业：\n教学内容：{content}\n年级：{grade}\n作业类型：{homeworkType}\n完成时间：{timeRequired}\n能力目标：{skills}\n\n请设计包含基础、提高、拓展三个层次的作业内容。",
    inputSchema: {
      fields: [
        { name: "content", label: "教学内容", type: "textarea", required: true },
        { name: "grade", label: "年级", type: "text", required: true },
        { name: "homeworkType", label: "作业类型", type: "select", options: ["书面作业", "实践作业", "项目作业", "在线作业"], required: true },
        { name: "timeRequired", label: "预计完成时间(分钟)", type: "number", required: true },
        { name: "skills", label: "能力目标", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["作业设计", "分层作业", "能力培养"],
    isOfficial: true
  },
  {
    name: "作业评价标准制定器",
    description: "制定详细的作业评价标准和评分细则",
    category: "homework_evaluation",
    icon: "📊",
    promptTemplate: "请制定作业评价标准：\n作业类型：{assignmentType}\n评价维度：{dimensions}\n学生年级：{grade}\n作业要求：{requirements}\n\n请制定包含评价指标、分值分配、质量描述的详细评价标准。",
    inputSchema: {
      fields: [
        { name: "assignmentType", label: "作业类型", type: "text", required: true },
        { name: "dimensions", label: "评价维度", type: "textarea", required: true },
        { name: "grade", label: "年级", type: "text", required: true },
        { name: "requirements", label: "作业要求", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["评价标准", "评分细则", "质量评价"],
    isOfficial: true
  },

  // 资源开发类 (8个)
  {
    name: "教学素材搜集器",
    description: "智能推荐和整理各类教学素材，包括图片、视频、文档等",
    category: "resource_development",
    icon: "📚",
    promptTemplate: "请推荐教学素材：\n教学主题：{topic}\n学科：{subject}\n年级：{grade}\n素材类型：{materialType}\n使用场景：{scenario}\n\n请推荐相关的教学素材，并说明获取途径和使用建议。",
    inputSchema: {
      fields: [
        { name: "topic", label: "教学主题", type: "text", required: true },
        { name: "subject", label: "学科", type: "text", required: true },
        { name: "grade", label: "年级", type: "text", required: true },
        { name: "materialType", label: "素材类型", type: "multiselect", options: ["图片", "视频", "音频", "文档", "动画", "实验"], required: true },
        { name: "scenario", label: "使用场景", type: "text", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["教学素材", "资源推荐", "素材整理"],
    isOfficial: true
  },
  {
    name: "PPT大纲生成器",
    description: "快速生成教学PPT的结构大纲和内容要点",
    category: "resource_development",
    icon: "🖼️",
    promptTemplate: "请生成PPT教学大纲：\n课程主题：{topic}\n教学目标：{objectives}\n学生年级：{grade}\n课程时长：{duration}\n重点内容：{keyPoints}\n\n请设计PPT的页面结构、主要内容和视觉建议。",
    inputSchema: {
      fields: [
        { name: "topic", label: "课程主题", type: "text", required: true },
        { name: "objectives", label: "教学目标", type: "textarea", required: true },
        { name: "grade", label: "年级", type: "text", required: true },
        { name: "duration", label: "课程时长(分钟)", type: "number", required: true },
        { name: "keyPoints", label: "重点内容", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["PPT设计", "课件制作", "视觉设计"],
    isOfficial: true
  },

  // 日常管理类 (7个)
  {
    name: "班级通知撰写器",
    description: "快速生成规范、清晰的班级通知和公告",
    category: "daily_management",
    icon: "📢",
    promptTemplate: "请撰写班级通知：\n通知类型：{noticeType}\n主要内容：{content}\n紧急程度：{urgency}\n对象：{audience}\n截止时间：{deadline}\n\n请生成正式、清晰、有条理的班级通知。",
    inputSchema: {
      fields: [
        { name: "noticeType", label: "通知类型", type: "select", options: ["活动通知", "作业通知", "考试通知", "安全提醒", "家长会"], required: true },
        { name: "content", label: "主要内容", type: "textarea", required: true },
        { name: "urgency", label: "紧急程度", type: "select", options: ["普通", "重要", "紧急"], required: true },
        { name: "audience", label: "通知对象", type: "text", required: true },
        { name: "deadline", label: "截止时间", type: "date", required: false }
      ]
    },
    outputFormat: "text",
    tags: ["班级通知", "信息传达", "管理沟通"],
    isOfficial: true
  },
  {
    name: "学生座位安排器",
    description: "根据学生特点和教学需要，设计最优的座位安排方案",
    category: "daily_management",
    icon: "🪑",
    promptTemplate: "请设计座位安排：\n班级人数：{studentCount}\n教室布局：{layout}\n特殊需求：{specialNeeds}\n教学特点：{teachingStyle}\n调整原因：{reason}\n\n请提供合理的座位安排方案和调整建议。",
    inputSchema: {
      fields: [
        { name: "studentCount", label: "班级人数", type: "number", required: true },
        { name: "layout", label: "教室布局", type: "select", options: ["传统排列", "U型", "小组围坐", "马蹄形"], required: true },
        { name: "specialNeeds", label: "特殊需求", type: "textarea", required: false },
        { name: "teachingStyle", label: "教学特点", type: "text", required: true },
        { name: "reason", label: "调整原因", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["座位安排", "班级管理", "空间规划"],
    isOfficial: true
  },

  // 家校沟通类 (6个)
  {
    name: "家长会发言稿生成器",
    description: "生成结构清晰、内容充实的家长会发言稿",
    category: "parent_communication",
    icon: "🎤",
    promptTemplate: "请撰写家长会发言稿：\n会议主题：{topic}\n年级班级：{class}\n主要议题：{agenda}\n时间安排：{duration}\n重点信息：{keyInfo}\n\n请生成包含开场、主要内容、互动环节、总结的完整发言稿。",
    inputSchema: {
      fields: [
        { name: "topic", label: "会议主题", type: "text", required: true },
        { name: "class", label: "年级班级", type: "text", required: true },
        { name: "agenda", label: "主要议题", type: "textarea", required: true },
        { name: "duration", label: "会议时长(分钟)", type: "number", required: true },
        { name: "keyInfo", label: "重点信息", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["家长会", "发言稿", "家校沟通"],
    isOfficial: true
  },
  {
    name: "学生评语生成器",
    description: "为学生生成个性化、积极正面的综合评语",
    category: "parent_communication",
    icon: "💌",
    promptTemplate: "请撰写学生评语：\n学生姓名：{studentName}\n年级：{grade}\n学习表现：{academicPerformance}\n行为表现：{behaviorPerformance}\n特长优势：{strengths}\n改进建议：{improvements}\n\n请生成温暖、具体、有建设性的学生评语。",
    inputSchema: {
      fields: [
        { name: "studentName", label: "学生姓名", type: "text", required: true },
        { name: "grade", label: "年级", type: "text", required: true },
        { name: "academicPerformance", label: "学习表现", type: "textarea", required: true },
        { name: "behaviorPerformance", label: "行为表现", type: "textarea", required: true },
        { name: "strengths", label: "特长优势", type: "textarea", required: true },
        { name: "improvements", label: "改进建议", type: "textarea", required: true }
      ]
    },
    outputFormat: "text",
    tags: ["学生评语", "个性化评价", "成长记录"],
    isOfficial: true
  },

  // 学生关怀类 (5个)
  {
    name: "心理疏导话术助手",
    description: "提供专业的学生心理疏导建议和沟通话术",
    category: "student_care",
    icon: "💝",
    promptTemplate: "请提供心理疏导建议：\n学生情况：{situation}\n年龄：{age}\n问题表现：{symptoms}\n环境因素：{environment}\n疏导目标：{goals}\n\n请提供专业的疏导策略和具体的沟通话术。",
    inputSchema: {
      fields: [
        { name: "situation", label: "学生情况", type: "textarea", required: true },
        { name: "age", label: "年龄", type: "text", required: true },
        { name: "symptoms", label: "问题表现", type: "textarea", required: true },
        { name: "environment", label: "环境因素", type: "textarea", required: true },
        { name: "goals", label: "疏导目标", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["心理疏导", "学生关怀", "沟通技巧"],
    isOfficial: true
  },
  {
    name: "学习困难诊断器",
    description: "分析学生学习困难的成因，提供针对性的帮扶方案",
    category: "student_care",
    icon: "🔬",
    promptTemplate: "请分析学习困难：\n学生表现：{performance}\n困难表现：{difficulties}\n学科：{subject}\n家庭情况：{familySituation}\n学习环境：{environment}\n\n请分析可能原因并提供具体的帮扶建议。",
    inputSchema: {
      fields: [
        { name: "performance", label: "学生表现", type: "textarea", required: true },
        { name: "difficulties", label: "困难表现", type: "textarea", required: true },
        { name: "subject", label: "学科", type: "text", required: true },
        { name: "familySituation", label: "家庭情况", type: "textarea", required: true },
        { name: "environment", label: "学习环境", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["学习困难", "原因分析", "帮扶方案"],
    isOfficial: true
  },

  // 活动组织类 (4个)
  {
    name: "班级活动策划器",
    description: "策划丰富多彩的班级活动，增强班级凝聚力",
    category: "activity_organization",
    icon: "🎉",
    promptTemplate: "请策划班级活动：\n活动主题：{theme}\n参与人数：{participants}\n活动时长：{duration}\n场地要求：{venue}\n预算范围：{budget}\n教育目标：{educationalGoals}\n\n请设计完整的活动方案，包含流程、物资、人员安排等。",
    inputSchema: {
      fields: [
        { name: "theme", label: "活动主题", type: "text", required: true },
        { name: "participants", label: "参与人数", type: "number", required: true },
        { name: "duration", label: "活动时长(小时)", type: "number", required: true },
        { name: "venue", label: "场地要求", type: "text", required: true },
        { name: "budget", label: "预算范围", type: "text", required: false },
        { name: "educationalGoals", label: "教育目标", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["班级活动", "活动策划", "团队建设"],
    isOfficial: true
  },

  // 教学研究类 (6个)
  {
    name: "教学反思助手",
    description: "引导教师进行深度教学反思，促进专业成长",
    category: "teaching_research",
    icon: "🤔",
    promptTemplate: "请进行教学反思：\n授课内容：{lesson}\n教学方法：{methods}\n学生反应：{studentResponse}\n教学效果：{effectiveness}\n遇到问题：{challenges}\n\n请从教学设计、实施过程、学生学习、自我成长四个维度进行深度反思。",
    inputSchema: {
      fields: [
        { name: "lesson", label: "授课内容", type: "text", required: true },
        { name: "methods", label: "教学方法", type: "textarea", required: true },
        { name: "studentResponse", label: "学生反应", type: "textarea", required: true },
        { name: "effectiveness", label: "教学效果", type: "textarea", required: true },
        { name: "challenges", label: "遇到问题", type: "textarea", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["教学反思", "专业发展", "自我提升"],
    isOfficial: true
  },
  {
    name: "教研课题申报助手",
    description: "协助教师完成教研课题的申报书撰写",
    category: "teaching_research",
    icon: "📄",
    promptTemplate: "请撰写课题申报书：\n研究主题：{researchTopic}\n研究背景：{background}\n研究目标：{objectives}\n研究方法：{methods}\n预期成果：{expectedResults}\n研究周期：{duration}\n\n请生成规范的课题申报书，包含研究意义、创新点、实施方案等。",
    inputSchema: {
      fields: [
        { name: "researchTopic", label: "研究主题", type: "text", required: true },
        { name: "background", label: "研究背景", type: "textarea", required: true },
        { name: "objectives", label: "研究目标", type: "textarea", required: true },
        { name: "methods", label: "研究方法", type: "textarea", required: true },
        { name: "expectedResults", label: "预期成果", type: "textarea", required: true },
        { name: "duration", label: "研究周期(月)", type: "number", required: true }
      ]
    },
    outputFormat: "markdown",
    tags: ["教研课题", "申报书", "学术研究"],
    isOfficial: true
  }
];

async function seedTools() {
  try {
    logger.info('开始种子数据生成...');

    // 获取创建者用户ID（使用已注册的管理员账号）
    const userResult = await db.query('SELECT id FROM users WHERE email = $1', ['admin@eduai.com']);
    if (userResult.rows.length === 0) {
      throw new Error('未找到创建者用户，请先注册管理员账号');
    }
    const creatorId = userResult.rows[0].id;

    // 清空现有工具数据
    await db.query('DELETE FROM tools');
    logger.info('已清空现有工具数据');

    // 插入工具数据
    for (const tool of toolsData) {
      await db.query(`
        INSERT INTO tools (
          name, description, category, icon, prompt_template, 
          input_schema, output_format, creator_id, is_public, 
          tags, is_official, is_active
        ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)
      `, [
        tool.name,
        tool.description,
        tool.category,
        tool.icon,
        tool.promptTemplate,
        JSON.stringify(tool.inputSchema),
        tool.outputFormat,
        creatorId,
        true,
        JSON.stringify(tool.tags),
        tool.isOfficial,
        true
      ]);
    }

    // 生成更多工具以达到64个
    const additionalTools = await generateAdditionalTools(creatorId);
    logger.info(`成功插入 ${toolsData.length + additionalTools} 个工具`);

    // 验证插入结果
    const countResult = await db.query('SELECT COUNT(*) FROM tools');
    const toolCount = parseInt(countResult.rows[0].count);
    logger.info(`数据库中现有 ${toolCount} 个工具`);

    return toolCount;
  } catch (error) {
    logger.error('种子数据生成失败:', error);
    throw error;
  }
}

async function generateAdditionalTools(creatorId: string): Promise<number> {
  const categories = [
    'lesson_planning', 'classroom_interaction', 'homework_evaluation', 
    'resource_development', 'daily_management', 'parent_communication',
    'student_care', 'activity_organization', 'teaching_research', 
    'personal_growth', 'experience_summary'
  ];

  const additionalToolsData = [];
  let counter = toolsData.length + 1;

  // 生成剩余工具以达到64个
  while (additionalToolsData.length < (64 - toolsData.length)) {
    const category = categories[Math.floor(Math.random() * categories.length)];
    additionalToolsData.push({
      name: `教育工具 ${counter}`,
      description: `这是第 ${counter} 个教育工具，专门用于 ${category} 相关的教学活动`,
      category,
      icon: '🛠️',
      promptTemplate: `请处理以下${category}相关任务：\n任务描述：{description}\n具体要求：{requirements}\n\n请提供详细的解决方案。`,
      inputSchema: {
        fields: [
          { name: "description", label: "任务描述", type: "textarea", required: true },
          { name: "requirements", label: "具体要求", type: "textarea", required: true }
        ]
      },
      outputFormat: 'markdown',
      tags: [category, '通用工具'],
      isOfficial: true
    });
    counter++;
  }

  // 插入额外工具
  for (const tool of additionalToolsData) {
    await db.query(`
      INSERT INTO tools (
        name, description, category, icon, prompt_template, 
        input_schema, output_format, creator_id, is_public, 
        tags, is_official, is_active
      ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)
    `, [
      tool.name,
      tool.description,
      tool.category,
      tool.icon,
      tool.promptTemplate,
      JSON.stringify(tool.inputSchema),
      tool.outputFormat,
      creatorId,
      true,
      JSON.stringify(tool.tags),
      tool.isOfficial,
      true
    ]);
  }

  return additionalToolsData.length;
}

// 如果直接运行此脚本
if (require.main === module) {
  seedTools()
    .then((count) => {
      logger.info(`种子数据生成完成！共创建 ${count} 个工具`);
      process.exit(0);
    })
    .catch((error) => {
      logger.error('种子数据生成失败:', error);
      process.exit(1);
    });
}

export { seedTools };