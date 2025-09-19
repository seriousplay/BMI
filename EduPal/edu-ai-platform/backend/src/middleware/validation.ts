import { Request, Response, NextFunction } from 'express';
import { body, param, query, validationResult } from 'express-validator';
import { ApiError } from './errorHandler';

// 验证结果处理中间件
export const validateRequest = (req: Request, res: Response, next: NextFunction): void => {
  const errors = validationResult(req);
  
  if (!errors.isEmpty()) {
    const errorMessages = errors.array().map(error => ({
      field: error.type === 'field' ? (error as any).path : error.type,
      message: error.msg,
      value: error.type === 'field' ? (error as any).value : undefined
    }));

    throw new ApiError(400, 'Validation failed', errorMessages as any);
  }

  next();
};

// 通用验证规则
export const validationRules = {
  // 用户相关验证
  registerUser: [
    body('email').isEmail().normalizeEmail().withMessage('Valid email is required'),
    body('password')
      .isLength({ min: 8 })
      .withMessage('Password must be at least 8 characters')
      .matches(/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/)
      .withMessage('Password must contain at least one lowercase letter, one uppercase letter, and one number'),
    body('name').trim().isLength({ min: 2, max: 100 }).withMessage('Name must be between 2 and 100 characters'),
    body('role').isIn(['teacher', 'principal']).withMessage('Role must be teacher or principal'),
    body('schoolName').optional().trim().isLength({ max: 255 }).withMessage('School name must not exceed 255 characters')
  ],

  loginUser: [
    body('email').isEmail().normalizeEmail().withMessage('Valid email is required'),
    body('password').notEmpty().withMessage('Password is required')
  ],

  updateUser: [
    body('name').optional().trim().isLength({ min: 2, max: 100 }).withMessage('Name must be between 2 and 100 characters'),
    body('avatar').optional().isURL().withMessage('Avatar must be a valid URL'),
    body('preferences').optional().isObject().withMessage('Preferences must be an object'),
    body('preferences.theme').optional().isIn(['light', 'dark']).withMessage('Theme must be light or dark'),
    body('preferences.language').optional().isIn(['zh', 'en']).withMessage('Language must be zh or en')
  ],

  changePassword: [
    body('currentPassword').notEmpty().withMessage('Current password is required'),
    body('newPassword')
      .isLength({ min: 8 })
      .withMessage('Password must be at least 8 characters')
      .matches(/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/)
      .withMessage('Password must contain at least one lowercase letter, one uppercase letter, and one number')
  ],

  // 工具相关验证
  createTool: [
    body('name').trim().isLength({ min: 1, max: 200 }).withMessage('Tool name must be between 1 and 200 characters'),
    body('description').trim().isLength({ min: 10, max: 5000 }).withMessage('Description must be between 10 and 5000 characters'),
    body('category').isIn([
      'lesson_planning', 'classroom_interaction', 'homework_evaluation', 'resource_development',
      'daily_management', 'parent_communication', 'student_care', 'activity_organization',
      'teaching_research', 'personal_growth', 'experience_summary',
      'meeting_management', 'plan_summary', 'system_building', 'data_analysis'
    ]).withMessage('Invalid category'),
    body('promptTemplate').trim().isLength({ min: 10 }).withMessage('Prompt template must be at least 10 characters'),
    body('inputSchema').isObject().withMessage('Input schema must be an object'),
    body('inputSchema.fields').isArray().withMessage('Input schema fields must be an array'),
    body('outputFormat').optional().isIn(['text', 'markdown', 'html', 'json']).withMessage('Invalid output format'),
    body('tags').optional().isArray().withMessage('Tags must be an array'),
    body('tags.*').optional().trim().isLength({ min: 1, max: 50 }).withMessage('Each tag must be between 1 and 50 characters'),
    body('isPublic').optional().isBoolean().withMessage('isPublic must be boolean')
  ],

  updateTool: [
    body('name').optional().trim().isLength({ min: 1, max: 200 }).withMessage('Tool name must be between 1 and 200 characters'),
    body('description').optional().trim().isLength({ min: 10, max: 5000 }).withMessage('Description must be between 10 and 5000 characters'),
    body('category').optional().isIn([
      'lesson_planning', 'classroom_interaction', 'homework_evaluation', 'resource_development',
      'daily_management', 'parent_communication', 'student_care', 'activity_organization',
      'teaching_research', 'personal_growth', 'experience_summary',
      'meeting_management', 'plan_summary', 'system_building', 'data_analysis'
    ]).withMessage('Invalid category'),
    body('promptTemplate').optional().trim().isLength({ min: 10 }).withMessage('Prompt template must be at least 10 characters'),
    body('inputSchema').optional().isObject().withMessage('Input schema must be an object'),
    body('outputFormat').optional().isIn(['text', 'markdown', 'html', 'json']).withMessage('Invalid output format'),
    body('tags').optional().isArray().withMessage('Tags must be an array'),
    body('isPublic').optional().isBoolean().withMessage('isPublic must be boolean')
  ],

  useTool: [
    body('inputs').isObject().withMessage('Inputs must be an object'),
    body('sessionId').optional().isUUID().withMessage('Session ID must be a valid UUID')
  ],

  // 模板相关验证
  createTemplate: [
    body('toolId').isUUID().withMessage('Tool ID must be a valid UUID'),
    body('name').trim().isLength({ min: 1, max: 200 }).withMessage('Template name must be between 1 and 200 characters'),
    body('description').optional().trim().isLength({ max: 1000 }).withMessage('Description must not exceed 1000 characters'),
    body('content').trim().isLength({ min: 10 }).withMessage('Content must be at least 10 characters'),
    body('variables').optional().isObject().withMessage('Variables must be an object'),
    body('tags').optional().isArray().withMessage('Tags must be an array'),
    body('isPublic').optional().isBoolean().withMessage('isPublic must be boolean')
  ],

  updateTemplate: [
    body('name').optional().trim().isLength({ min: 1, max: 200 }).withMessage('Template name must be between 1 and 200 characters'),
    body('description').optional().trim().isLength({ max: 1000 }).withMessage('Description must not exceed 1000 characters'),
    body('content').optional().trim().isLength({ min: 10 }).withMessage('Content must be at least 10 characters'),
    body('variables').optional().isObject().withMessage('Variables must be an object'),
    body('tags').optional().isArray().withMessage('Tags must be an array'),
    body('isPublic').optional().isBoolean().withMessage('isPublic must be boolean')
  ],

  // 反馈相关验证
  submitFeedback: [
    body('resourceId').isUUID().withMessage('Resource ID must be a valid UUID'),
    body('resourceType').isIn(['tool', 'template']).withMessage('Resource type must be tool or template'),
    body('rating').isInt({ min: 1, max: 5 }).withMessage('Rating must be between 1 and 5'),
    body('comment').optional().trim().isLength({ max: 1000 }).withMessage('Comment must not exceed 1000 characters'),
    body('timeSaved').optional().isInt({ min: 0 }).withMessage('Time saved must be a positive number')
  ],

  // 参数验证
  uuidParam: [
    param('id').isUUID().withMessage('ID must be a valid UUID')
  ],

  // 查询参数验证
  paginationQuery: [
    query('page').optional().isInt({ min: 1 }).withMessage('Page must be a positive integer'),
    query('limit').optional().isInt({ min: 1, max: 100 }).withMessage('Limit must be between 1 and 100')
  ],

  searchQuery: [
    query('q').optional().trim().isLength({ min: 1, max: 100 }).withMessage('Search query must be between 1 and 100 characters'),
    query('category').optional().isIn([
      'lesson_planning', 'classroom_interaction', 'homework_evaluation', 'resource_development',
      'daily_management', 'parent_communication', 'student_care', 'activity_organization',
      'teaching_research', 'personal_growth', 'experience_summary',
      'meeting_management', 'plan_summary', 'system_building', 'data_analysis'
    ]).withMessage('Invalid category'),
    query('sortBy').optional().isIn(['name', 'usageCount', 'avgRating', 'createdAt']).withMessage('Invalid sort field'),
    query('sortOrder').optional().isIn(['asc', 'desc']).withMessage('Sort order must be asc or desc')
  ],

  // 批量操作验证
  batchOperation: [
    body('action').isIn(['delete', 'publish', 'unpublish', 'archive']).withMessage('Invalid action'),
    body('items').isArray({ min: 1, max: 50 }).withMessage('Items must be an array with 1-50 elements'),
    body('items.*').isUUID().withMessage('Each item must be a valid UUID')
  ]
};

// 自定义验证器
export const customValidators = {
  // 验证工具输入模式
  validateToolInputSchema: (schema: any): boolean => {
    if (!schema || typeof schema !== 'object') return false;
    if (!Array.isArray(schema.fields)) return false;

    return schema.fields.every((field: any) => {
      if (!field.name || !field.label || !field.type) return false;
      
      const validTypes = ['text', 'textarea', 'select', 'multiselect', 'number', 'date', 'file'];
      if (!validTypes.includes(field.type)) return false;

      if (typeof field.required !== 'boolean') return false;

      return true;
    });
  },

  // 验证模板变量
  validateTemplateVariables: (variables: any): boolean => {
    if (!variables || typeof variables !== 'object') return false;
    
    // 验证所有值都不是null或undefined
    return Object.values(variables).every(value => value != null);
  },

  // 验证JSON对象
  isValidJSON: (value: string): boolean => {
    try {
      JSON.parse(value);
      return true;
    } catch {
      return false;
    }
  }
};

// 组合验证规则的辅助函数
export const combineValidations = (...validationArrays: any[][]): any[] => {
  return validationArrays.flat();
};

export default validateRequest;