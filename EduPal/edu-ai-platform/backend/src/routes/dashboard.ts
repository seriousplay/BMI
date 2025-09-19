import { Router, Response } from 'express';
import { UsageLog } from '@/models/UsageLog';
import { toolService } from '@/services/toolService';
import { AuthenticatedRequest } from '@/types';
import { logger } from '@/utils/logger';
import db from '@/config/database';

const router = Router();

// 获取仪表板统计数据
router.get('/stats',
  async (req: AuthenticatedRequest, res: Response) => {
    try {
      const userId = req.user.id;

      // 获取用户基本统计
      const userStats = await req.user.getStats(db);

      // 获取最近使用的工具
      const recentTools = await UsageLog.getToolRanking({
        userId,
        limit: 5
      }, db);

      // 获取使用趋势（最近7天）
      const endDate = new Date();
      const startDate = new Date();
      startDate.setDate(endDate.getDate() - 7);

      const usageTrend = await UsageLog.getUsageStats({
        userId,
        startDate,
        endDate,
        granularity: 'day'
      }, db);

      // 获取热门工具推荐
      const popularTools = await toolService.getPopularTools(5);

      const dashboardData = {
        userStats: {
          totalUsage: userStats.totalUsage,
          timeSaved: userStats.timeSaved,
          createdTools: userStats.createdTools,
          createdTemplates: userStats.createdTemplates,
          avgRating: userStats.avgRating
        },
        recentTools,
        usageTrend: usageTrend.timeline,
        popularTools: popularTools.slice(0, 5)
      };

      res.json({
        success: true,
        message: 'Dashboard stats retrieved successfully',
        data: dashboardData,
        timestamp: new Date().toISOString()
      });
    } catch (error) {
      logger.error('Dashboard stats error:', error);
      throw error;
    }
  }
);

// 获取使用历史
router.get('/usage-history',
  async (req: AuthenticatedRequest, res: Response) => {
    const { 
      startDate, 
      endDate, 
      page = 1, 
      limit = 20 
    } = req.query;

    const result = await UsageLog.findByUserId(req.user.id, {
      startDate: startDate ? new Date(startDate as string) : undefined,
      endDate: endDate ? new Date(endDate as string) : undefined,
      page: Number(page),
      limit: Number(limit)
    }, db);

    res.json({
      success: true,
      message: 'Usage history retrieved successfully',
      data: result.logs,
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

export default router;