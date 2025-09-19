import { Router, Request, Response } from 'express';
import { User } from '@/models/User';
import { toolService } from '@/services/toolService';
import { authService } from '@/services/authService';
import { validationRules, validateRequest } from '@/middleware/validation';
import { requireRole, checkPermission } from '@/middleware/auth';
import { AuthenticatedRequest, UpdateUserRequest, ChangePasswordRequest } from '@/types';
import { ApiError } from '@/utils/errors';
import { logger } from '@/utils/logger';
import db from '@/config/database';

const router = Router();

// 获取当前用户信息
router.get('/me',
  async (req: AuthenticatedRequest, res: Response) => {
    const user = req.user;
    const stats = await user.getStats(db);

    res.json({
      success: true,
      message: 'User profile retrieved successfully',
      data: {
        ...user.toSafeObject(),
        stats
      },
      timestamp: new Date().toISOString()
    });
  }
);

// 更新当前用户信息
router.put('/me',
  [
    ...validationRules.updateUser,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const updates: UpdateUserRequest = req.body;
    
    await req.user.update(updates, db);

    logger.info('User profile updated', { 
      userId: req.user.id,
      fields: Object.keys(updates)
    });

    res.json({
      success: true,
      message: 'Profile updated successfully',
      data: req.user.toSafeObject(),
      timestamp: new Date().toISOString()
    });
  }
);

// 修改密码
router.put('/me/password',
  [
    ...validationRules.changePassword,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const { currentPassword, newPassword }: ChangePasswordRequest = req.body;
    
    await authService.changePassword(req.user.id, currentPassword, newPassword);

    logger.info('Password changed', { userId: req.user.id });

    res.json({
      success: true,
      message: 'Password changed successfully',
      timestamp: new Date().toISOString()
    });
  }
);

// 获取用户收藏的工具
router.get('/me/favorites/tools',
  [
    ...validationRules.paginationQuery,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const { page = 1, limit = 20 } = req.query;

    const result = await toolService.getUserFavoriteTools(
      req.user.id,
      Number(page),
      Number(limit)
    );

    res.json({
      success: true,
      message: 'Favorite tools retrieved successfully',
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

// 获取用户创建的工具
router.get('/me/tools',
  [
    ...validationRules.paginationQuery,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const { page = 1, limit = 20 } = req.query;

    const result = await toolService.getTools({
      creatorId: req.user.id,
      page: Number(page),
      limit: Number(limit),
      sortBy: 'createdAt',
      sortOrder: 'desc'
    });

    res.json({
      success: true,
      message: 'User tools retrieved successfully',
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

// 获取用户统计信息
router.get('/me/stats',
  async (req: AuthenticatedRequest, res: Response) => {
    const stats = await req.user.getStats(db);

    res.json({
      success: true,
      message: 'User stats retrieved successfully',
      data: stats,
      timestamp: new Date().toISOString()
    });
  }
);

// 管理员功能：获取用户列表
router.get('/',
  requireRole('admin'),
  [
    ...validationRules.paginationQuery,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const { 
      page = 1, 
      limit = 20, 
      search,
      role,
      isActive = true
    } = req.query;

    const offset = (Number(page) - 1) * Number(limit);
    
    let query = 'SELECT * FROM users WHERE 1=1';
    const values: any[] = [];
    let paramIndex = 1;

    if (search) {
      query += ` AND (name ILIKE $${paramIndex} OR email ILIKE $${paramIndex})`;
      values.push(`%${search}%`);
      paramIndex++;
    }

    if (role) {
      query += ` AND role = $${paramIndex}`;
      values.push(role);
      paramIndex++;
    }

    if (isActive !== undefined) {
      query += ` AND is_active = $${paramIndex}`;
      values.push(isActive === 'true');
      paramIndex++;
    }

    query += ` ORDER BY created_at DESC LIMIT $${paramIndex} OFFSET $${paramIndex + 1}`;
    values.push(Number(limit), offset);

    const [dataResult, countResult] = await Promise.all([
      db.query(query, values),
      db.query(
        query.replace('SELECT *', 'SELECT COUNT(*)').replace(/LIMIT.*/, ''),
        values.slice(0, -2)
      )
    ]);

    const users = dataResult.rows.map((row: any) => User.fromDatabase(row).toSafeObject());
    const total = parseInt(countResult.rows[0].count);

    res.json({
      success: true,
      message: 'Users retrieved successfully',
      data: users,
      pagination: {
        page: Number(page),
        limit: Number(limit),
        total,
        totalPages: Math.ceil(total / Number(limit)),
        hasNext: Number(page) * Number(limit) < total,
        hasPrev: Number(page) > 1
      },
      timestamp: new Date().toISOString()
    });
  }
);

// 管理员功能：获取特定用户信息
router.get('/:id',
  requireRole('admin'),
  [
    ...validationRules.uuidParam,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const user = await User.findById(req.params.id, db);
    if (!user) {
      throw new ApiError(404, 'User not found');
    }

    const stats = await user.getStats(db);

    res.json({
      success: true,
      message: 'User retrieved successfully',
      data: {
        ...user.toSafeObject(),
        stats
      },
      timestamp: new Date().toISOString()
    });
  }
);

// 管理员功能：更新用户状态
router.patch('/:id/status',
  requireRole('admin'),
  [
    ...validationRules.uuidParam,
    validateRequest
  ],
  async (req: AuthenticatedRequest, res: Response) => {
    const { isActive } = req.body;
    
    if (typeof isActive !== 'boolean') {
      throw new ApiError(400, 'isActive must be boolean');
    }

    const user = await User.findById(req.params.id, db);
    if (!user) {
      throw new ApiError(404, 'User not found');
    }

    if (isActive) {
      // 激活用户的逻辑可能需要额外处理
      await db.query(
        'UPDATE users SET is_active = true, updated_at = CURRENT_TIMESTAMP WHERE id = $1',
        [user.id]
      );
    } else {
      await user.deactivate(db);
    }

    logger.info('User status updated', { 
      userId: user.id,
      isActive,
      updatedBy: req.user.id
    });

    res.json({
      success: true,
      message: `User ${isActive ? 'activated' : 'deactivated'} successfully`,
      timestamp: new Date().toISOString()
    });
  }
);

// 删除用户账户（软删除）
router.delete('/me',
  async (req: AuthenticatedRequest, res: Response) => {
    // 用户只能删除自己的账户
    await req.user.deactivate(db);

    logger.info('User account deleted', { userId: req.user.id });

    res.json({
      success: true,
      message: 'Account deleted successfully',
      timestamp: new Date().toISOString()
    });
  }
);

export default router;