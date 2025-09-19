import { EduToolCategory } from './toolDefinitions';

// 工具分类界面配置
export interface ToolCategoryConfig {
  key: EduToolCategory;
  label: string;
  description: string;
  icon: string;
  color: string;
  gradient: string;
  toolCount: number;
  popularityScore: number; // 1-10，用于排序
  targetUsers: string[];
  usageScenarios: string[];
}

// 工具分类配置
export const toolCategoryConfigs: ToolCategoryConfig[] = [
  {
    key: EduToolCategory.TEACHING_DESIGN,
    label: '教学设计与备课类',
    description: '智能备课助手，涵盖教案生成、教学目标细化、导入设计等核心备课环节',
    icon: 'FileTextOutlined',
    color: '#1890ff',
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    toolCount: 6,
    popularityScore: 9,
    targetUsers: ['各学科教师', '教研组长', '教学主任'],
    usageScenarios: ['新课备课', '公开课准备', '教学设计优化', '跨学科整合']
  },
  {
    key: EduToolCategory.CLASSROOM_INTERACTION,
    label: '课堂互动与活动类',
    description: '激发课堂活力，提供游戏设计、小组合作、互动讨论等多样化教学活动方案',
    icon: 'TeamOutlined',
    color: '#52c41a',
    gradient: 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
    toolCount: 6,
    popularityScore: 8,
    targetUsers: ['小学教师', '初中教师', '班主任'],
    usageScenarios: ['课堂活跃氛围', '小组合作学习', '复习课设计', '思维训练']
  },
  {
    key: EduToolCategory.HOMEWORK_EVALUATION,
    label: '作业与评价类',
    description: '智能作业设计与评价，支持分层布置、个性评语、错题分析等功能',
    icon: 'EditOutlined',
    color: '#fa541c',
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    toolCount: 6,
    popularityScore: 9,
    targetUsers: ['所有任课教师', '教务主任'],
    usageScenarios: ['差异化作业', '学业评价', '学情诊断', '考试命题']
  },
  {
    key: EduToolCategory.PARENT_COMMUNICATION,
    label: '家校沟通类',
    description: '优化家校关系，提供家长会材料、沟通话术、表扬信等沟通工具',
    icon: 'MessageOutlined',
    color: '#eb2f96',
    gradient: 'linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)',
    toolCount: 6,
    popularityScore: 8,
    targetUsers: ['班主任', '任课教师', '年级主任'],
    usageScenarios: ['家长会准备', '问题沟通', '正向激励', '家访记录']
  },
  {
    key: EduToolCategory.STUDENT_SUPPORT,
    label: '学生个性化支持类',
    description: '关注每个学生成长，提供观察记录、个别辅导、心理支持等个性化服务',
    icon: 'HeartOutlined',
    color: '#722ed1',
    gradient: 'linear-gradient(135deg, #d299c2 0%, #fef9d7 100%)',
    toolCount: 6,
    popularityScore: 7,
    targetUsers: ['班主任', '心理教师', '特教老师'],
    usageScenarios: ['学困生帮扶', '特殊学生关爱', '心理疏导', '个性发展']
  },
  {
    key: EduToolCategory.CLASS_MANAGEMENT,
    label: '班级管理类',
    description: '高效班级管理，包含班规制定、座位安排、班委选举等管理工具',
    icon: 'SettingOutlined',
    color: '#13c2c2',
    gradient: 'linear-gradient(135deg, #89f7fe 0%, #66a6ff 100%)',
    toolCount: 6,
    popularityScore: 8,
    targetUsers: ['班主任', '年级主任', '学工干事'],
    usageScenarios: ['新班建设', '常规管理', '突发处理', '班级文化']
  },
  {
    key: EduToolCategory.ACTIVITY_PLANNING,
    label: '活动策划类',
    description: '丰富校园生活，提供节日活动、研学旅行、文体赛事等活动策划方案',
    icon: 'CalendarOutlined',
    color: '#fa8c16',
    gradient: 'linear-gradient(135deg, #ffd89b 0%, #19547b 100%)',
    toolCount: 6,
    popularityScore: 6,
    targetUsers: ['德育主任', '团队干部', '活动组织者'],
    usageScenarios: ['节日庆典', '主题教育', '文体活动', '研学实践']
  },
  {
    key: EduToolCategory.PROFESSIONAL_DEVELOPMENT,
    label: '教研与专业发展类',
    description: '促进教师成长，支持听评课记录、教研论文、课题研究等专业发展需求',
    icon: 'ExperimentOutlined',
    color: '#2f54eb',
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    toolCount: 6,
    popularityScore: 7,
    targetUsers: ['教研组长', '骨干教师', '学科带头人'],
    usageScenarios: ['教研活动', '论文写作', '课题研究', '专业培训']
  },
  {
    key: EduToolCategory.PRINCIPAL_MANAGEMENT,
    label: '校长管理专属类',
    description: '学校管理利器，涵盖会议组织、制度制定、数据分析等管理决策工具',
    icon: 'CrownOutlined',
    color: '#ad4e00',
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    toolCount: 10,
    popularityScore: 5,
    targetUsers: ['校长', '副校长', '中层管理者'],
    usageScenarios: ['战略规划', '制度建设', '质量监控', '对外宣传']
  },
  {
    key: EduToolCategory.RESOURCE_DEVELOPMENT,
    label: '教学资源开发类',
    description: '创新教学资源，提供微课制作、课件设计、题库建设等资源开发工具',
    icon: 'BuildOutlined',
    color: '#7cb305',
    gradient: 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
    toolCount: 6,
    popularityScore: 6,
    targetUsers: ['信息技术教师', '学科教师', '资源管理员'],
    usageScenarios: ['微课制作', '课件美化', '题库建设', '资源整合']
  }
];

// 获取分类配置
export function getToolCategoryConfig(category: EduToolCategory): ToolCategoryConfig | undefined {
  return toolCategoryConfigs.find(config => config.key === category);
}

// 获取所有分类，按受欢迎程度排序
export function getToolCategoriesByPopularity(): ToolCategoryConfig[] {
  return [...toolCategoryConfigs].sort((a, b) => b.popularityScore - a.popularityScore);
}

// 获取推荐分类（受欢迎程度前5）
export function getRecommendedCategories(): ToolCategoryConfig[] {
  return getToolCategoriesByPopularity().slice(0, 5);
}

// 根据用户角色获取相关分类
export function getCategoriesForUser(userRole: string): ToolCategoryConfig[] {
  return toolCategoryConfigs.filter(config => 
    config.targetUsers.some(user => 
      user.toLowerCase().includes(userRole.toLowerCase()) || 
      userRole.toLowerCase().includes(user.toLowerCase())
    )
  );
}

// 工具使用场景标签
export const usageScenarioTags = [
  { key: 'daily_teaching', label: '日常教学', color: '#108ee9' },
  { key: 'exam_preparation', label: '考试备考', color: '#f50' },
  { key: 'public_class', label: '公开课', color: '#87d068' },
  { key: 'parent_meeting', label: '家长会', color: '#2db7f5' },
  { key: 'class_management', label: '班级管理', color: '#fa541c' },
  { key: 'student_counseling', label: '学生辅导', color: '#722ed1' },
  { key: 'activity_planning', label: '活动策划', color: '#fa8c16' },
  { key: 'professional_development', label: '专业发展', color: '#52c41a' },
  { key: 'school_management', label: '学校管理', color: '#eb2f96' },
  { key: 'resource_creation', label: '资源制作', color: '#13c2c2' }
];

// 工具难度等级
export enum ToolDifficulty {
  BEGINNER = 'beginner',
  INTERMEDIATE = 'intermediate', 
  ADVANCED = 'advanced'
}

export const difficultyConfigs = {
  [ToolDifficulty.BEGINNER]: {
    label: '新手友好',
    description: '操作简单，适合初次使用',
    color: '#52c41a',
    icon: 'SmileOutlined'
  },
  [ToolDifficulty.INTERMEDIATE]: {
    label: '进阶使用',
    description: '需要一定经验，功能较丰富',
    color: '#1890ff',
    icon: 'ExclamationCircleOutlined'
  },
  [ToolDifficulty.ADVANCED]: {
    label: '专业级别',
    description: '功能强大，适合资深用户',
    color: '#fa541c',
    icon: 'TrophyOutlined'
  }
};

// 工具标签系统
export const toolTags = [
  // 教学相关
  { key: 'lesson_planning', label: '教案设计', category: 'teaching' },
  { key: 'classroom_interaction', label: '课堂互动', category: 'teaching' },
  { key: 'homework_design', label: '作业设计', category: 'teaching' },
  { key: 'assessment', label: '教学评价', category: 'teaching' },
  
  // 管理相关
  { key: 'class_management', label: '班级管理', category: 'management' },
  { key: 'student_care', label: '学生关爱', category: 'management' },
  { key: 'parent_communication', label: '家校沟通', category: 'management' },
  
  // 发展相关
  { key: 'professional_growth', label: '专业成长', category: 'development' },
  { key: 'research', label: '教研科研', category: 'development' },
  { key: 'resource_creation', label: '资源开发', category: 'development' },
  
  // 技术相关
  { key: 'ai_powered', label: 'AI赋能', category: 'technology' },
  { key: 'personalized', label: '个性化', category: 'technology' },
  { key: 'intelligent', label: '智能化', category: 'technology' },
  
  // 应用场景
  { key: 'time_saving', label: '省时高效', category: 'benefit' },
  { key: 'quality_improvement', label: '质量提升', category: 'benefit' },
  { key: 'innovation', label: '创新教学', category: 'benefit' }
];

// 获取分类统计信息
export function getCategoryStats(): {
  totalTools: number;
  categoriesCount: number;
  mostPopularCategory: ToolCategoryConfig;
  averageToolsPerCategory: number;
} {
  const totalTools = toolCategoryConfigs.reduce((sum, config) => sum + config.toolCount, 0);
  const categoriesCount = toolCategoryConfigs.length;
  const mostPopularCategory = toolCategoryConfigs.reduce((max, config) => 
    config.popularityScore > max.popularityScore ? config : max
  );
  const averageToolsPerCategory = Math.round(totalTools / categoriesCount * 10) / 10;

  return {
    totalTools,
    categoriesCount,
    mostPopularCategory,
    averageToolsPerCategory
  };
}

// 搜索分类
export function searchCategories(query: string): ToolCategoryConfig[] {
  const searchTerm = query.toLowerCase().trim();
  
  if (!searchTerm) return toolCategoryConfigs;
  
  return toolCategoryConfigs.filter(config =>
    config.label.toLowerCase().includes(searchTerm) ||
    config.description.toLowerCase().includes(searchTerm) ||
    config.targetUsers.some(user => user.toLowerCase().includes(searchTerm)) ||
    config.usageScenarios.some(scenario => scenario.toLowerCase().includes(searchTerm))
  );
}