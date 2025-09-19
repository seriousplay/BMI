import { Request, Response, NextFunction } from 'express';
import jwt from 'jsonwebtoken';
import { config } from '@/config/env';
import { User } from '@/models/User';
import { AuthenticatedRequest, JwtPayload } from '@/types';
import { ApiError } from '@/utils/errors';
import { redisService, CacheKeys } from '@/utils/redis';
import { logger } from '@/utils/logger';
import db from '@/config/database';

// JWT Token验证中间件
export const authMiddleware = async (
  req: Request,
  _res: Response,
  next: NextFunction
): Promise<void> => {
  try {
    const authHeader = req.headers.authorization;
    
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      throw new ApiError(401, 'Access token is required');
    }

    const token = authHeader.substring(7);
    
    if (!token) {
      throw new ApiError(401, 'Access token is required');
    }

    // 验证JWT token
    const decoded = jwt.verify(token, config.JWT_SECRET) as JwtPayload;
    
    if (!decoded.userId) {
      throw new ApiError(401, 'Invalid token payload');
    }

    // 从缓存获取用户信息
    let user: User | null = null;
    const cacheKey = CacheKeys.user(decoded.userId);
    
    try {
      const cachedUser = await redisService.getJSON<any>(cacheKey);
      if (cachedUser) {
        user = new User(cachedUser);
      }
    } catch (error) {
      logger.warn('Failed to get user from cache:', error);
    }

    // 如果缓存中没有，从数据库获取
    if (!user) {
      user = await User.findById(decoded.userId, db);
      
      if (!user) {
        throw new ApiError(401, 'User not found');
      }

      // 缓存用户信息 (5分钟)
      try {
        await redisService.setJSON(cacheKey, user.toSafeObject(), 300);
      } catch (error) {
        logger.warn('Failed to cache user:', error);
      }
    }

    if (!user.isActive) {
      throw new ApiError(403, 'Account is deactivated');
    }

    // 将用户信息添加到请求对象
    (req as AuthenticatedRequest).user = user;
    
    next();
  } catch (error) {
    if (error instanceof jwt.JsonWebTokenError) {
      next(new ApiError(401, 'Invalid token'));
    } else if (error instanceof jwt.TokenExpiredError) {
      next(new ApiError(401, 'Token has expired'));
    } else {
      next(error);
    }
  }
};

// 角色验证中间件
export const requireRole = (roles: string | string[]) => {
  return (req: Request, _res: Response, next: NextFunction): void => {
    const user = (req as AuthenticatedRequest).user;
    
    if (!user) {
      return next(new ApiError(401, 'Authentication required'));
    }

    const allowedRoles = Array.isArray(roles) ? roles : [roles];
    
    if (!allowedRoles.includes(user.role)) {
      return next(new ApiError(403, 'Insufficient permissions'));
    }

    next();
  };
};

// 管理员权限中间件
export const requireAdmin = requireRole(['admin']);

// 校长权限中间件  
export const requirePrincipal = requireRole(['admin', 'principal']);

// 资源所有者验证中间件
export const requireOwnership = (resourceIdParam = 'id', resourceCreatorField = 'creatorId') => {
  return async (req: Request, _res: Response, next: NextFunction): Promise<void> => {
    try {
      const user = (req as AuthenticatedRequest).user;
      const resourceId = req.params[resourceIdParam];

      if (!user) {
        return next(new ApiError(401, 'Authentication required'));
      }

      // 管理员可以访问所有资源
      if (user.role === 'admin') {
        return next();
      }

      // 这里需要根据具体的资源类型来查询
      // 示例实现，实际使用时需要根据具体情况调整
      const query = `
        SELECT ${resourceCreatorField} as creator_id 
        FROM ${getTableName(req.route.path)} 
        WHERE id = $1 AND is_active = true
      `;
      
      const result = await db.query(query, [resourceId]);
      
      if (result.rows.length === 0) {
        return next(new ApiError(404, 'Resource not found'));
      }

      const resource = result.rows[0];
      
      if (resource.creator_id !== user.id) {
        return next(new ApiError(403, 'Access denied: You are not the owner of this resource'));
      }

      next();
    } catch (error) {
      next(error);
    }
  };
};

// 可选认证中间件（用于可匿名访问但需要用户信息的端点）
export const optionalAuth = async (
  req: Request,
  _res: Response,
  next: NextFunction
): Promise<void> => {
  try {
    const authHeader = req.headers.authorization;
    
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      return next();
    }

    const token = authHeader.substring(7);
    
    if (!token) {
      return next();
    }

    try {
      const decoded = jwt.verify(token, config.JWT_SECRET) as JwtPayload;
      
      if (decoded.userId) {
        const user = await User.findById(decoded.userId, db);
        
        if (user && user.isActive) {
          (req as AuthenticatedRequest).user = user;
        }
      }
    } catch (error) {
      // 静默处理token错误，不影响请求继续
      logger.debug('Optional auth token error:', error);
    }

    next();
  } catch (error) {
    next(error);
  }
};

// 速率限制中间件（基于用户）
export const userRateLimit = (maxRequests: number, windowMs: number) => {
  return async (req: Request, res: Response, next: NextFunction): Promise<void> => {
    try {
      const user = (req as AuthenticatedRequest).user;
      
      if (!user) {
        return next();
      }

      const key = `ratelimit:user:${user.id}`;
      const current = await redisService.get(key);
      
      if (current && parseInt(current) >= maxRequests) {
        const ttl = await redisService.ttl(key);
        
        res.set({
          'X-RateLimit-Limit': maxRequests.toString(),
          'X-RateLimit-Remaining': '0',
          'X-RateLimit-Reset': (Date.now() + ttl * 1000).toString()
        });

        return next(new ApiError(429, 'Too many requests'));
      }

      // 增加计数器
      if (current) {
        await redisService.set(key, (parseInt(current) + 1).toString());
      } else {
        await redisService.set(key, '1', Math.ceil(windowMs / 1000));
      }

      const remaining = maxRequests - (current ? parseInt(current) + 1 : 1);
      
      res.set({
        'X-RateLimit-Limit': maxRequests.toString(),
        'X-RateLimit-Remaining': remaining.toString(),
        'X-RateLimit-Reset': (Date.now() + windowMs).toString()
      });

      next();
    } catch (error) {
      // 如果Redis出错，不阻塞请求
      logger.error('Rate limiting error:', error);
      next();
    }
  };
};

// 会话管理中间件
export const sessionAuth = async (
  req: Request,
  res: Response,
  next: NextFunction
): Promise<void> => {
  try {
    const sessionId = req.headers['x-session-id'] as string;
    
    if (!sessionId) {
      return next();
    }

    const sessionKey = CacheKeys.userSession(sessionId);
    const sessionData = await redisService.getJSON<{ userId: string; loginTime: string }>(sessionKey);
    
    if (sessionData && sessionData.userId) {
      const user = await User.findById(sessionData.userId, db);
      
      if (user && user.isActive) {
        (req as AuthenticatedRequest).user = user;
        
        // 延长会话有效期
        await redisService.expire(sessionKey, 24 * 60 * 60); // 24小时
        
        res.setHeader('x-session-extended', 'true');
      }
    }

    next();
  } catch (error) {
    logger.error('Session auth error:', error);
    next();
  }
};

// 刷新Token中间件
export const refreshTokenAuth = async (
  req: Request,
  _res: Response,
  next: NextFunction
): Promise<void> => {
  try {
    const { refreshToken } = req.body;
    
    if (!refreshToken) {
      throw new ApiError(400, 'Refresh token is required');
    }

    const decoded = jwt.verify(refreshToken, config.JWT_REFRESH_SECRET) as JwtPayload;
    
    if (!decoded.userId) {
      throw new ApiError(401, 'Invalid refresh token');
    }

    const user = await User.findById(decoded.userId, db);
    
    if (!user || !user.isActive) {
      throw new ApiError(401, 'User not found or inactive');
    }

    (req as AuthenticatedRequest).user = user;
    next();
  } catch (error) {
    if (error instanceof jwt.JsonWebTokenError) {
      next(new ApiError(401, 'Invalid refresh token'));
    } else if (error instanceof jwt.TokenExpiredError) {
      next(new ApiError(401, 'Refresh token has expired'));
    } else {
      next(error);
    }
  }
};

// 辅助函数：根据路由路径获取表名
function getTableName(routePath: string): string {
  if (routePath.includes('tools')) return 'tools';
  if (routePath.includes('templates')) return 'templates';
  if (routePath.includes('users')) return 'users';
  return 'unknown';
}

// 权限检查辅助函数
export const checkPermission = {
  // 检查是否可以编辑工具
  canEditTool: (user: User, tool: { creatorId: string; isPublic: boolean }): boolean => {
    if (user.role === 'admin') return true;
    if (tool.creatorId === user.id) return true;
    return false;
  },

  // 检查是否可以删除工具
  canDeleteTool: (user: User, tool: { creatorId: string; isPublic: boolean }): boolean => {
    if (user.role === 'admin') return true;
    if (tool.creatorId === user.id) return true;
    return false;
  },

  // 检查是否可以查看私有工具
  canViewPrivateTool: (user: User, tool: { creatorId: string; isPublic: boolean }): boolean => {
    if (tool.isPublic) return true;
    if (user.role === 'admin') return true;
    if (tool.creatorId === user.id) return true;
    if (user.schoolId && tool.creatorId) {
      // 这里需要查询创建者的学校ID，简化处理
      return false;
    }
    return false;
  },

  // 检查是否可以编辑模板
  canEditTemplate: (user: User, template: { creatorId: string; isPublic: boolean }): boolean => {
    if (user.role === 'admin') return true;
    if (template.creatorId === user.id) return true;
    return false;
  },

  // 检查是否可以查看用户信息
  canViewUserProfile: (currentUser: User, targetUserId: string): boolean => {
    if (currentUser.role === 'admin') return true;
    if (currentUser.id === targetUserId) return true;
    if (currentUser.role === 'principal' && currentUser.schoolId) {
      // 校长可以查看同校用户
      return true; // 需要额外查询逻辑
    }
    return false;
  }
};

export default authMiddleware;