import { Request } from 'express';

// 用户角色枚举
export enum UserRole {
  TEACHER = 'teacher',
  PRINCIPAL = 'principal',
  ADMIN = 'admin'
}

// 工具分类枚举
export enum ToolCategory {
  // 教学工作
  LESSON_PLANNING = 'lesson_planning',          // 备课教案
  CLASSROOM_INTERACTION = 'classroom_interaction', // 课堂互动
  HOMEWORK_EVALUATION = 'homework_evaluation',    // 作业评价
  RESOURCE_DEVELOPMENT = 'resource_development',   // 资源开发
  
  // 班级管理
  DAILY_MANAGEMENT = 'daily_management',        // 日常管理
  PARENT_COMMUNICATION = 'parent_communication', // 家校沟通
  STUDENT_CARE = 'student_care',               // 学生关怀
  ACTIVITY_ORGANIZATION = 'activity_organization', // 活动组织
  
  // 专业发展
  TEACHING_RESEARCH = 'teaching_research',      // 教研活动
  PERSONAL_GROWTH = 'personal_growth',         // 个人成长
  EXPERIENCE_SUMMARY = 'experience_summary',    // 经验总结
  
  // 行政管理(校长专属)
  MEETING_MANAGEMENT = 'meeting_management',    // 会议管理
  PLAN_SUMMARY = 'plan_summary',              // 计划总结
  SYSTEM_BUILDING = 'system_building',         // 制度建设
  DATA_ANALYSIS = 'data_analysis'             // 数据分析
}

// 基础实体接口
export interface BaseEntity {
  id: string;
  createdAt: Date;
  updatedAt: Date;
}

// 用户接口
export interface IUser extends BaseEntity {
  email: string;
  name: string;
  avatar?: string;
  role: UserRole;
  schoolId?: string;
  schoolName?: string;
  isActive: boolean;
  lastLoginAt?: Date;
  preferences: UserPreferences;
}

// 用户偏好设置
export interface UserPreferences {
  theme: 'light' | 'dark';
  language: 'zh' | 'en';
  notifications: {
    email: boolean;
    push: boolean;
  };
  defaultToolCategories: ToolCategory[];
}

// 工具接口
export interface ITool extends BaseEntity {
  name: string;
  description: string;
  category: ToolCategory;
  icon?: string;
  promptTemplate: string;
  inputSchema: ToolInputSchema;
  outputFormat: 'text' | 'markdown' | 'html' | 'json';
  creatorId: string;
  isPublic: boolean;
  usageCount: number;
  avgRating: number;
  timeSaved: number; // 平均节省时间(分钟)
  tags: string[];
  isOfficial: boolean; // 官方工具标识
}

// 工具输入模式
export interface ToolInputSchema {
  fields: ToolField[];
}

export interface ToolField {
  name: string;
  label: string;
  type: 'text' | 'textarea' | 'select' | 'multiselect' | 'number' | 'date' | 'file';
  required: boolean;
  placeholder?: string;
  options?: string[];
  validation?: {
    min?: number;
    max?: number;
    pattern?: string;
  };
}

// 模板接口
export interface ITemplate extends BaseEntity {
  toolId: string;
  name: string;
  description?: string;
  content: string;
  variables: Record<string, any>;
  creatorId: string;
  isPublic: boolean;
  usageCount: number;
  category: ToolCategory;
  tags: string[];
}

// 使用记录接口
export interface IUsageLog extends BaseEntity {
  userId: string;
  toolId: string;
  inputData: Record<string, any>;
  outputData: string;
  timeSaved?: number;
  feedbackScore?: number; // 1-5评分
  feedbackComment?: string;
  sessionId?: string;
}

// 学校接口
export interface ISchool extends BaseEntity {
  name: string;
  address: string;
  contactEmail: string;
  contactPhone?: string;
  adminUserId: string;
  isActive: boolean;
  settings: SchoolSettings;
}

export interface SchoolSettings {
  allowPublicSharing: boolean;
  customDomain?: string;
  branding?: {
    logo?: string;
    primaryColor?: string;
  };
}

// API响应接口
export interface ApiResponse<T = any> {
  success: boolean;
  message: string;
  data?: T;
  error?: string;
  timestamp: string;
}

export interface PaginatedResponse<T> extends ApiResponse<T[]> {
  pagination: {
    page: number;
    limit: number;
    total: number;
    totalPages: number;
    hasNext: boolean;
    hasPrev: boolean;
  };
}

// 请求接口扩展
export interface AuthenticatedRequest extends Request {
  user: IUser;
}

// JWT载荷
export interface JwtPayload {
  userId: string;
  email: string;
  role: UserRole;
  schoolId?: string;
}

// AI服务接口
export interface AIGenerateOptions {
  temperature?: number;
  maxTokens?: number;
  stream?: boolean;
  model?: string;
}

export interface AIGenerateResult {
  content: string;
  usage?: {
    promptTokens: number;
    completionTokens: number;
    totalTokens: number;
  };
  model: string;
}

// 统计接口
export interface UserStats {
  totalUsage: number;
  timeSaved: number;
  favoriteTools: string[];
  createdTemplates: number;
  avgRating: number;
  streak: number; // 连续使用天数
}

export interface ToolStats {
  usageCount: number;
  avgRating: number;
  avgTimeSaved: number;
  userCount: number;
  recentUsage: number[]; // 最近7天使用量
}

// 搜索接口
export interface SearchQuery {
  keyword?: string;
  category?: ToolCategory;
  tags?: string[];
  creatorId?: string;
  isPublic?: boolean;
  page?: number;
  limit?: number;
  sortBy?: 'createdAt' | 'usageCount' | 'avgRating' | 'name';
  sortOrder?: 'asc' | 'desc';
}

// 批量操作接口
export interface BatchOperation<T> {
  action: 'create' | 'update' | 'delete';
  items: T[];
}

export interface BatchResult<T> {
  success: T[];
  failed: Array<{
    item: T;
    error: string;
  }>;
}

// 事件接口
export interface SystemEvent {
  type: string;
  userId?: string;
  resourceId?: string;
  resourceType?: string;
  data?: Record<string, any>;
  timestamp: Date;
}

// 导出类型
export * from './database';
export * from './api';