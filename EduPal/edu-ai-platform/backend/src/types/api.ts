// API相关类型定义
import { ToolCategory, UserRole } from './index';

// 认证相关API类型
export interface LoginRequest {
  email: string;
  password: string;
  rememberMe?: boolean;
}

export interface LoginResponse {
  user: {
    id: string;
    email: string;
    name: string;
    role: UserRole;
    schoolId?: string;
    avatar?: string;
  };
  token: string;
  refreshToken: string;
  expiresIn: number;
}

export interface RegisterRequest {
  email: string;
  password: string;
  name: string;
  role: UserRole;
  schoolName?: string;
  inviteCode?: string;
}

export interface RefreshTokenRequest {
  refreshToken: string;
}

export interface ForgotPasswordRequest {
  email: string;
}

export interface ResetPasswordRequest {
  token: string;
  newPassword: string;
}

// 用户相关API类型
export interface UpdateUserRequest {
  name?: string;
  avatar?: string;
  preferences?: {
    theme?: 'light' | 'dark';
    language?: 'zh' | 'en';
    notifications?: {
      email?: boolean;
      push?: boolean;
    };
  };
}

export interface ChangePasswordRequest {
  currentPassword: string;
  newPassword: string;
}

// 工具相关API类型
export interface CreateToolRequest {
  name: string;
  description: string;
  category: ToolCategory;
  promptTemplate: string;
  inputSchema: {
    fields: Array<{
      name: string;
      label: string;
      type: string;
      required: boolean;
      placeholder?: string;
      options?: string[];
    }>;
  };
  outputFormat: string;
  tags?: string[];
  isPublic?: boolean;
}

export interface UpdateToolRequest {
  name?: string;
  description?: string;
  category?: ToolCategory;
  promptTemplate?: string;
  inputSchema?: any;
  outputFormat?: string;
  tags?: string[];
  isPublic?: boolean;
}

export interface UseToolRequest {
  toolId: string;
  inputs: Record<string, any>;
  sessionId?: string;
}

export interface UseToolResponse {
  output: string;
  sessionId: string;
  timeSaved?: number;
  suggestions?: string[];
}

export interface ToolListQuery {
  category?: ToolCategory;
  search?: string;
  tags?: string[];
  isPublic?: boolean;
  creatorId?: string;
  sortBy?: 'name' | 'usageCount' | 'avgRating' | 'createdAt';
  sortOrder?: 'asc' | 'desc';
  page?: number;
  limit?: number;
}

// 模板相关API类型
export interface CreateTemplateRequest {
  toolId: string;
  name: string;
  description?: string;
  content: string;
  variables: Record<string, any>;
  tags?: string[];
  isPublic?: boolean;
}

export interface UpdateTemplateRequest {
  name?: string;
  description?: string;
  content?: string;
  variables?: Record<string, any>;
  tags?: string[];
  isPublic?: boolean;
}

export interface TemplateListQuery {
  toolId?: string;
  category?: ToolCategory;
  search?: string;
  tags?: string[];
  isPublic?: boolean;
  creatorId?: string;
  sortBy?: 'name' | 'usageCount' | 'createdAt';
  sortOrder?: 'asc' | 'desc';
  page?: number;
  limit?: number;
}

// 统计相关API类型
export interface DashboardStatsResponse {
  user: {
    totalUsage: number;
    timeSaved: number;
    favoriteTools: number;
    createdTemplates: number;
    loginStreak: number;
  };
  tools: {
    totalCount: number;
    publicCount: number;
    myToolsCount: number;
    avgRating: number;
  };
  recent: {
    tools: Array<{
      id: string;
      name: string;
      usageCount: number;
      lastUsedAt: Date;
    }>;
    templates: Array<{
      id: string;
      name: string;
      toolName: string;
      usageCount: number;
      lastUsedAt: Date;
    }>;
  };
}

export interface UsageStatsQuery {
  startDate?: Date;
  endDate?: Date;
  granularity?: 'day' | 'week' | 'month';
  toolIds?: string[];
  categories?: ToolCategory[];
}

export interface UsageStatsResponse {
  timeline: Array<{
    date: Date;
    usage: number;
    timeSaved: number;
    uniqueUsers: number;
  }>;
  categories: Array<{
    category: ToolCategory;
    usage: number;
    percentage: number;
  }>;
  topTools: Array<{
    id: string;
    name: string;
    usage: number;
    avgRating: number;
  }>;
}

// 搜索相关API类型
export interface SearchRequest {
  query: string;
  type?: 'tools' | 'templates' | 'all';
  category?: ToolCategory;
  filters?: {
    isPublic?: boolean;
    minRating?: number;
    tags?: string[];
  };
  page?: number;
  limit?: number;
}

export interface SearchResponse {
  tools: Array<{
    id: string;
    name: string;
    description: string;
    category: ToolCategory;
    avgRating: number;
    usageCount: number;
    highlight?: string;
  }>;
  templates: Array<{
    id: string;
    name: string;
    description?: string;
    toolName: string;
    category: ToolCategory;
    usageCount: number;
    highlight?: string;
  }>;
  total: number;
  suggestions?: string[];
}

// 反馈相关API类型
export interface FeedbackRequest {
  resourceId: string;
  resourceType: 'tool' | 'template';
  rating: number;
  comment?: string;
  timeSaved?: number;
}

export interface ReportIssueRequest {
  resourceId: string;
  resourceType: 'tool' | 'template';
  issueType: 'bug' | 'inappropriate' | 'spam' | 'other';
  description: string;
}

// 批量操作API类型
export interface BatchToolRequest {
  action: 'delete' | 'publish' | 'unpublish' | 'archive';
  toolIds: string[];
}

export interface BatchTemplateRequest {
  action: 'delete' | 'publish' | 'unpublish' | 'archive';
  templateIds: string[];
}

// 导入导出API类型
export interface ExportRequest {
  type: 'tools' | 'templates' | 'usage_logs';
  filters?: any;
  format?: 'json' | 'csv' | 'xlsx';
}

export interface ImportRequest {
  type: 'tools' | 'templates';
  data: any[];
  options?: {
    overwrite?: boolean;
    validate?: boolean;
  };
}

// 通知相关API类型
export interface NotificationResponse {
  id: string;
  type: 'info' | 'success' | 'warning' | 'error';
  title: string;
  message: string;
  data?: any;
  read: boolean;
  createdAt: Date;
}

export interface UpdateNotificationRequest {
  read?: boolean;
}

// 系统配置API类型
export interface SystemConfigResponse {
  version: string;
  environment: string;
  features: {
    aiService: boolean;
    fileUpload: boolean;
    emailService: boolean;
    analytics: boolean;
  };
  limits: {
    maxFileSize: number;
    maxToolsPerUser: number;
    maxTemplatesPerUser: number;
    rateLimit: {
      windowMs: number;
      maxRequests: number;
    };
  };
}

// 健康检查API类型
export interface HealthCheckResponse {
  status: 'healthy' | 'unhealthy';
  version: string;
  uptime: number;
  services: {
    database: 'up' | 'down';
    redis: 'up' | 'down';
    aiService: 'up' | 'down';
    emailService: 'up' | 'down';
  };
  timestamp: Date;
}