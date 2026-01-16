// ========================================
// 设计系统（Design System）
// ========================================
export * from './design-system';

// ========================================
// 用户角色常量
// ========================================

export const USER_ROLES = {
  TEACHER: 'teacher',
  HEAD_TEACHER: 'head_teacher',
  SUBJECT_LEAD: 'subject_lead',
  PRINCIPAL: 'principal',
  ADMIN: 'admin',
  STUDENT: 'student',
  PARENT: 'parent',
} as const;

export const USER_ROLE_NAMES = {
  teacher: '教师',
  head_teacher: '班主任',
  subject_lead: '学科负责人',
  principal: '校长',
  admin: '管理员',
  student: '学生',
  parent: '家长',
} as const;

// ========================================
// 权限常量
// ========================================

export const PERMISSIONS = {
  // 作业管理
  ASSIGNMENT_CREATE: 'assignment:create',
  ASSIGNMENT_READ: 'assignment:read',
  ASSIGNMENT_UPDATE: 'assignment:update',
  ASSIGNMENT_DELETE: 'assignment:delete',
  ASSIGNMENT_GRADE: 'assignment:grade',
  ASSIGNMENT_PUBLISH: 'assignment:publish',

  // 学生管理
  STUDENT_READ: 'student:read',
  STUDENT_UPDATE: 'student:update',
  STUDENT_DELETE: 'student:delete',

  // 班级管理
  CLASS_CREATE: 'class:create',
  CLASS_READ: 'class:read',
  CLASS_UPDATE: 'class:update',
  CLASS_DELETE: 'class:delete',

  // 内容管理
  CONTENT_CREATE: 'content:create',
  CONTENT_READ: 'content:read',
  CONTENT_UPDATE: 'content:update',
  CONTENT_DELETE: 'content:delete',
  CONTENT_PUBLISH: 'content:publish',

  // 题库管理
  QUESTION_CREATE: 'question:create',
  QUESTION_READ: 'question:read',
  QUESTION_UPDATE: 'question:update',
  QUESTION_DELETE: 'question:delete',
  QUESTION_IMPORT: 'question:import',
  QUESTION_EXPORT: 'question:export',

  // 数据分析
  INSIGHTS_READ: 'insights:read',
  INSIGHTS_EXPORT: 'insights:export',

  // 系统管理
  USER_MANAGE: 'user:manage',
  ROLE_MANAGE: 'role:manage',
  SETTINGS_MANAGE: 'settings:manage',
} as const;

// ========================================
// API状态码
// ========================================

export const HTTP_STATUS = {
  OK: 200,
  CREATED: 201,
  NO_CONTENT: 204,
  BAD_REQUEST: 400,
  UNAUTHORIZED: 401,
  FORBIDDEN: 403,
  NOT_FOUND: 404,
  CONFLICT: 409,
  UNPROCESSABLE_ENTITY: 422,
  INTERNAL_SERVER_ERROR: 500,
  SERVICE_UNAVAILABLE: 503,
} as const;

// ========================================
// 错误码
// ========================================

export const ERROR_CODES = {
  // 通用错误
  UNKNOWN_ERROR: 'UNKNOWN_ERROR',
  VALIDATION_ERROR: 'VALIDATION_ERROR',
  NOT_FOUND: 'NOT_FOUND',

  // 认证授权
  UNAUTHORIZED: 'UNAUTHORIZED',
  FORBIDDEN: 'FORBIDDEN',
  TOKEN_EXPIRED: 'TOKEN_EXPIRED',
  TOKEN_INVALID: 'TOKEN_INVALID',

  // 资源
  RESOURCE_NOT_FOUND: 'RESOURCE_NOT_FOUND',
  RESOURCE_ALREADY_EXISTS: 'RESOURCE_ALREADY_EXISTS',
  RESOURCE_CONFLICT: 'RESOURCE_CONFLICT',

  // 业务逻辑
  INVALID_OPERATION: 'INVALID_OPERATION',
  OPERATION_NOT_ALLOWED: 'OPERATION_NOT_ALLOWED',

  // 外部服务
  EXTERNAL_SERVICE_ERROR: 'EXTERNAL_SERVICE_ERROR',
  AI_SERVICE_ERROR: 'AI_SERVICE_ERROR',
  DATABASE_ERROR: 'DATABASE_ERROR',
} as const;

// ========================================
// AI相关常量
// ========================================

export const AI_MODELS = {
  // 通义千问
  QWEN_TURBO: 'qwen-turbo',
  QWEN_PLUS: 'qwen-plus',
  QWEN_MAX: 'qwen-max',
  QWEN_VL: 'qwen-vl-max',

  // 文心一言
  ERNIE_BOT_TURBO: 'ernie-bot-turbo',
  ERNIE_BOT: 'ernie-bot',
  ERNIE_BOT_4: 'ernie-bot-4',

  // Gemini
  GEMINI_PRO: 'gemini-pro',
  GEMINI_PRO_VISION: 'gemini-pro-vision',
  GEMINI_ULTRA: 'gemini-ultra',
} as const;

export const AI_PROVIDERS = {
  DASHSCOPE: 'dashscope', // 通义千问
  BAIDU: 'baidu', // 文心一言
  GEMINI: 'gemini', // Google Gemini
} as const;

export const AI_DEFAULT_CONFIG = {
  TEMPERATURE: 0.7,
  MAX_TOKENS: 2000,
  TOP_P: 0.9,
} as const;

// ========================================
// 分页常量
// ========================================

export const PAGINATION = {
  DEFAULT_PAGE: 1,
  DEFAULT_PAGE_SIZE: 20,
  MAX_PAGE_SIZE: 100,
} as const;

// ========================================
// 文件上传常量
// ========================================

export const FILE_UPLOAD = {
  MAX_FILE_SIZE: 10 * 1024 * 1024, // 10MB
  ALLOWED_IMAGE_TYPES: ['image/jpeg', 'image/png', 'image/jpg', 'image/gif'],
  ALLOWED_DOCUMENT_TYPES: [
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/vnd.ms-excel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  ],
} as const;

// ========================================
// 事件类型常量
// ========================================

export const EVENT_TYPES = {
  // 作业相关
  ASSIGNMENT_CREATED: 'AssignmentCreated',
  ASSIGNMENT_PUBLISHED: 'AssignmentPublished',
  ASSIGNMENT_UPDATED: 'AssignmentUpdated',
  ASSIGNMENT_DELETED: 'AssignmentDeleted',

  // 提交相关
  SUBMISSION_CREATED: 'SubmissionCreated',
  SUBMISSION_UPDATED: 'SubmissionUpdated',
  SUBMISSION_GRADED: 'SubmissionGraded',

  // 题目相关
  QUESTION_CREATED: 'QuestionCreated',
  QUESTION_UPDATED: 'QuestionUpdated',
  QUESTION_DELETED: 'QuestionDeleted',

  // 内容相关
  CONTENT_CREATED: 'ContentCreated',
  CONTENT_PUBLISHED: 'ContentPublished',
  CONTENT_UPDATED: 'ContentUpdated',
  CONTENT_DELETED: 'ContentDeleted',

  // 用户相关
  USER_CREATED: 'UserCreated',
  USER_UPDATED: 'UserUpdated',
  USER_DELETED: 'UserDeleted',
} as const;

// ========================================
// 缓存键常量
// ========================================

export const CACHE_KEYS = {
  USER_PREFIX: 'user:',
  CLASS_PREFIX: 'class:',
  ASSIGNMENT_PREFIX: 'assignment:',
  SUBMISSION_PREFIX: 'submission:',
  SESSION_PREFIX: 'session:',
  TOKEN_PREFIX: 'token:',
} as const;

// ========================================
// 时间常量
// ========================================

export const TIME = {
  SECOND: 1000,
  MINUTE: 60 * 1000,
  HOUR: 60 * 60 * 1000,
  DAY: 24 * 60 * 60 * 1000,
  WEEK: 7 * 24 * 60 * 60 * 1000,
  MONTH: 30 * 24 * 60 * 60 * 1000,
} as const;

// ========================================
// 环境常量
// ========================================

export const ENVIRONMENTS = {
  DEVELOPMENT: 'development',
  STAGING: 'staging',
  PRODUCTION: 'production',
} as const;

// ========================================
// 结束
// ========================================
