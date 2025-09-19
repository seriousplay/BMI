import { Router, Response } from 'express';
import { requireRole } from '@/middleware/auth';
import { AuthenticatedRequest } from '@/types';
import { logger } from '@/utils/logger';
import db from '@/config/database';

const router = Router();

// 所有管理员路由都需要管理员权限
router.use(requireRole('admin'));

// 获取系统统计
router.get('/system-stats',
  async (req: AuthenticatedRequest, res: Response) => {
    // 获取系统级别统计数据
    const stats = await db.query(`
      SELECT 
        (SELECT COUNT(*) FROM users WHERE is_active = true) as active_users,
        (SELECT COUNT(*) FROM tools WHERE is_active = true) as total_tools,
        (SELECT COUNT(*) FROM tools WHERE is_active = true AND is_public = true) as public_tools,
        (SELECT COUNT(*) FROM templates WHERE is_active = true) as total_templates,
        (SELECT COUNT(*) FROM usage_logs WHERE created_at >= NOW() - INTERVAL '30 days') as monthly_usage,
        (SELECT SUM(COALESCE(time_saved, 0)) FROM usage_logs WHERE created_at >= NOW() - INTERVAL '30 days') as monthly_time_saved
    `);

    const systemStats = stats.rows[0];

    res.json({
      success: true,
      message: 'System stats retrieved successfully',
      data: {
        users: {
          active: parseInt(systemStats.active_users),
        },
        tools: {
          total: parseInt(systemStats.total_tools),
          public: parseInt(systemStats.public_tools),
          private: parseInt(systemStats.total_tools) - parseInt(systemStats.public_tools)
        },
        templates: {
          total: parseInt(systemStats.total_templates)
        },
        usage: {
          monthlyUsage: parseInt(systemStats.monthly_usage || 0),
          monthlyTimeSaved: parseInt(systemStats.monthly_time_saved || 0)
        }
      },
      timestamp: new Date().toISOString()
    });
  }
);

// 获取平台使用趋势
router.get('/usage-trends',
  async (req: AuthenticatedRequest, res: Response) => {
    const { days = 30 } = req.query;

    const trends = await db.query(`
      SELECT 
        DATE(created_at) as date,
        COUNT(*) as usage_count,
        COUNT(DISTINCT user_id) as unique_users,
        SUM(COALESCE(time_saved, 0)) as time_saved
      FROM usage_logs 
      WHERE created_at >= NOW() - INTERVAL '${days} days'
      GROUP BY DATE(created_at)
      ORDER BY date DESC
    `);

    res.json({
      success: true,
      message: 'Usage trends retrieved successfully',
      data: trends.rows,
      timestamp: new Date().toISOString()
    });
  }
);

// 管理工具（批量操作）
router.patch('/tools/batch',
  async (req: AuthenticatedRequest, res: Response) => {
    const { action, toolIds } = req.body;

    if (!Array.isArray(toolIds) || toolIds.length === 0) {
      return res.status(400).json({
        success: false,
        message: 'toolIds must be a non-empty array'
      });
    }

    let query = '';
    const timestamp = new Date();

    switch (action) {
      case 'activate':
        query = 'UPDATE tools SET is_active = true, updated_at = $1 WHERE id = ANY($2)';
        break;
      case 'deactivate':
        query = 'UPDATE tools SET is_active = false, updated_at = $1 WHERE id = ANY($2)';
        break;
      case 'publish':
        query = 'UPDATE tools SET is_public = true, updated_at = $1 WHERE id = ANY($2) AND is_active = true';
        break;
      case 'unpublish':
        query = 'UPDATE tools SET is_public = false, updated_at = $1 WHERE id = ANY($2)';
        break;
      default:
        return res.status(400).json({
          success: false,
          message: 'Invalid action'
        });
    }

    const result = await db.query(query, [timestamp, toolIds]);

    logger.info('Batch tool operation completed', {
      action,
      toolIds,
      affectedRows: result.rowCount,
      adminId: req.user.id
    });

    res.json({
      success: true,
      message: `${action} operation completed`,
      data: {
        affectedCount: result.rowCount
      },
      timestamp: new Date().toISOString()
    });
  }
);

export default router;