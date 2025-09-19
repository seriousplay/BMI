import { Router, Request, Response } from 'express';
import { Template } from '@/models/Template';
import { Tool } from '@/models/Tool';
import { validationRules, validateRequest } from '@/middleware/validation';
import { userRateLimit } from '@/middleware/auth';
import { AuthenticatedRequest } from '@/types';
import { ApiError } from '@/utils/errors';
import { logger } from '@/utils/logger';
import db from '@/config/database';

const router = Router();

// 获取模板列表
router.get('/',
  [
    ...validationRules.paginationQuery,
    ...validationRules.searchQuery,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const {
      toolId,
      category,
      q: search,
      tags,
      sortBy = 'createdAt',
      sortOrder = 'desc',
      page = 1,
      limit = 20,
      isPublic
    } = req.query;

    const result = await Template.search({
      toolId: toolId as string,
      category: category as any,
      keyword: search as string,
      tags: tags ? (tags as string).split(',') : undefined,
      sortBy: sortBy as any,
      sortOrder: sortOrder as any,
      page: Number(page),
      limit: Number(limit),
      isPublic: isPublic !== undefined ? isPublic === 'true' : undefined
    }, db);

    res.json({
      success: true,
      message: 'Templates retrieved successfully',
      data: result.templates,
      pagination: {
        page: Number(page),
        limit: Number(limit),
        total: result.total,
        totalPages: Math.ceil(result.total / Number(limit)),
        hasNext: Number(page) * Number(limit) < result.total,
        hasPrev: Number(page) > 1
      },
      timestamp: new Date().toISOString()
    });
  }
);

// 创建模板
router.post('/',
  [
    userRateLimit(20, 60 * 60 * 1000), // 每小时20个
    ...validationRules.createTemplate,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    // 验证工具是否存在
    const tool = await Tool.findById(req.body.toolId, db);
    if (!tool) {
      throw new ApiError(404, 'Tool not found');
    }

    const template = await Template.create({
      ...req.body,
      creatorId: req.user.id,
      category: tool.category
    }, db);

    logger.info('Template created successfully', {
      templateId: template.id,
      name: template.name,
      toolId: template.toolId,
      creatorId: template.creatorId
    });

    res.status(201).json({
      success: true,
      message: 'Template created successfully',
      data: template,
      timestamp: new Date().toISOString()
    });
  }
);

// 获取模板详情
router.get('/:id',
  [
    ...validationRules.uuidParam,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const template = await Template.findById(req.params.id, db);
    if (!template) {
      throw new ApiError(404, 'Template not found');
    }

    // 检查访问权限
    if (!template.isPublic && template.creatorId !== req.user.id && req.user.role !== 'admin') {
      throw new ApiError(403, 'Access denied to this template');
    }

    res.json({
      success: true,
      message: 'Template retrieved successfully',
      data: template,
      timestamp: new Date().toISOString()
    });
  }
);

// 更新模板
router.put('/:id',
  [
    ...validationRules.uuidParam,
    ...validationRules.updateTemplate,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const template = await Template.findById(req.params.id, db);
    if (!template) {
      throw new ApiError(404, 'Template not found');
    }

    // 权限检查
    if (template.creatorId !== req.user.id && req.user.role !== 'admin') {
      throw new ApiError(403, 'Permission denied');
    }

    await template.update(req.body, db);

    logger.info('Template updated successfully', {
      templateId: template.id,
      userId: req.user.id,
      updatedFields: Object.keys(req.body)
    });

    res.json({
      success: true,
      message: 'Template updated successfully',
      data: template,
      timestamp: new Date().toISOString()
    });
  }
);

// 使用模板
router.post('/:id/use',
  [
    ...validationRules.uuidParam,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const template = await Template.findById(req.params.id, db);
    if (!template) {
      throw new ApiError(404, 'Template not found');
    }

    // 检查访问权限
    if (!template.isPublic && template.creatorId !== req.user.id && req.user.role !== 'admin') {
      throw new ApiError(403, 'Access denied to this template');
    }

    const { customVariables = {} } = req.body;

    // 渲染模板
    const renderedContent = template.render(customVariables);

    // 增加使用次数
    await template.incrementUsage(db);

    logger.info('Template used', {
      templateId: template.id,
      userId: req.user.id
    });

    res.json({
      success: true,
      message: 'Template rendered successfully',
      data: {
        content: renderedContent,
        template: {
          id: template.id,
          name: template.name,
          variables: template.variables
        }
      },
      timestamp: new Date().toISOString()
    });
  }
);

// 复制模板
router.post('/:id/duplicate',
  [
    ...validationRules.uuidParam,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const template = await Template.findById(req.params.id, db);
    if (!template) {
      throw new ApiError(404, 'Template not found');
    }

    // 检查访问权限
    if (!template.isPublic && template.creatorId !== req.user.id && req.user.role !== 'admin') {
      throw new ApiError(403, 'Access denied to this template');
    }

    const { name } = req.body;
    const duplicatedTemplate = await template.duplicate(req.user.id, name, db);

    logger.info('Template duplicated', {
      originalId: template.id,
      newId: duplicatedTemplate.id,
      userId: req.user.id
    });

    res.status(201).json({
      success: true,
      message: 'Template duplicated successfully',
      data: duplicatedTemplate,
      timestamp: new Date().toISOString()
    });
  }
);

// 删除模板
router.delete('/:id',
  [
    ...validationRules.uuidParam,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const template = await Template.findById(req.params.id, db);
    if (!template) {
      throw new ApiError(404, 'Template not found');
    }

    // 权限检查
    if (template.creatorId !== req.user.id && req.user.role !== 'admin') {
      throw new ApiError(403, 'Permission denied');
    }

    await template.deactivate(db);

    logger.info('Template deleted', {
      templateId: template.id,
      userId: req.user.id
    });

    res.json({
      success: true,
      message: 'Template deleted successfully',
      timestamp: new Date().toISOString()
    });
  }
);

export default router;