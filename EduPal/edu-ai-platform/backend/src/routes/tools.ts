import { Router, Request, Response } from 'express';
import { toolService } from '@/services/toolService';
import { validationRules, validateRequest } from '@/middleware/validation';
import { requireRole, userRateLimit, checkPermission } from '@/middleware/auth';
import { AuthenticatedRequest } from '@/types';
import { ApiError } from '@/utils/errors';
import { logger } from '@/utils/logger';

const router = Router();

// 获取工具列表
router.get('/',
  [
    ...validationRules.paginationQuery,
    ...validationRules.searchQuery,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const {
      category,
      q: search,
      tags,
      sortBy = 'createdAt',
      sortOrder = 'desc',
      page = 1,
      limit = 20,
      isPublic
    } = req.query;

    const result = await toolService.getTools({
      category: category as any,
      search: search as string,
      tags: tags ? (tags as string).split(',') : undefined,
      sortBy: sortBy as any,
      sortOrder: sortOrder as any,
      page: Number(page),
      limit: Number(limit),
      isPublic: isPublic !== undefined ? isPublic === 'true' : undefined
    });

    res.json({
      success: true,
      message: 'Tools retrieved successfully',
      data: result.tools,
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

// 获取热门工具
router.get('/popular',
  async (req: Request, res: Response) => {
    const limit = Math.min(Number(req.query.limit) || 10, 50);
    const tools = await toolService.getPopularTools(limit);

    res.json({
      success: true,
      message: 'Popular tools retrieved successfully',
      data: tools,
      timestamp: new Date().toISOString()
    });
  }
);

// 创建工具
router.post('/',
  [
    userRateLimit(10, 60 * 60 * 1000), // 每小时10个
    ...validationRules.createTool,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const tool = await toolService.createTool({
      ...req.body,
      creatorId: req.user.id
    });

    res.status(201).json({
      success: true,
      message: 'Tool created successfully',
      data: tool,
      timestamp: new Date().toISOString()
    });
  }
);

// 获取工具详情
router.get('/:id',
  [
    ...validationRules.uuidParam,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const tool = await toolService.getToolById(req.params.id, req.user?.id);

    res.json({
      success: true,
      message: 'Tool retrieved successfully',
      data: tool,
      timestamp: new Date().toISOString()
    });
  }
);

// 更新工具
router.put('/:id',
  [
    ...validationRules.uuidParam,
    ...validationRules.updateTool,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const tool = await toolService.updateTool(req.params.id, req.body, req.user.id);

    res.json({
      success: true,
      message: 'Tool updated successfully',
      data: tool,
      timestamp: new Date().toISOString()
    });
  }
);

// 使用工具
router.post('/:id/use',
  [
    userRateLimit(50, 60 * 60 * 1000), // 每小时50次
    ...validationRules.uuidParam,
    ...validationRules.useTool,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const result = await toolService.useTool(
      {
        toolId: req.params.id,
        inputs: req.body.inputs,
        sessionId: req.body.sessionId
      },
      req.user.id,
      req.ip,
      req.get('User-Agent')
    );

    res.json({
      success: true,
      message: 'Tool used successfully',
      data: result,
      timestamp: new Date().toISOString()
    });
  }
);

// 批量使用工具
router.post('/:id/batch-use',
  [
    userRateLimit(5, 60 * 60 * 1000), // 每小时5次批量操作
    ...validationRules.uuidParam,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const { inputsList } = req.body;

    if (!Array.isArray(inputsList) || inputsList.length === 0) {
      throw new ApiError(400, 'inputsList must be a non-empty array');
    }

    const results = await toolService.batchUseTool(
      req.params.id,
      inputsList,
      req.user.id
    );

    res.json({
      success: true,
      message: 'Batch tool usage completed',
      data: results,
      timestamp: new Date().toISOString()
    });
  }
);

// 收藏/取消收藏工具
router.post('/:id/favorite',
  [
    ...validationRules.uuidParam,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const result = await toolService.toggleFavorite(req.params.id, req.user.id);

    res.json({
      success: true,
      message: result.isFavorited ? 'Tool favorited' : 'Tool unfavorited',
      data: result,
      timestamp: new Date().toISOString()
    });
  }
);

// 删除工具
router.delete('/:id',
  [
    ...validationRules.uuidParam,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    await toolService.deleteTool(req.params.id, req.user.id);

    res.json({
      success: true,
      message: 'Tool deleted successfully',
      timestamp: new Date().toISOString()
    });
  }
);

export default router;