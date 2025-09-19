import { Tool } from '@/models/Tool';
import { Template } from '@/models/Template';
import { UsageLog } from '@/models/UsageLog';
import { User } from '@/models/User';
import { ToolCategory, UseToolRequest, UseToolResponse } from '@/types';
import { ApiError } from '@/utils/errors';
import { logger } from '@/utils/logger';
import { redisService, CacheKeys } from '@/utils/redis';
import { aiService } from './aiService';
import db from '@/config/database';
import { v4 as uuidv4 } from 'uuid';

// 工具服务类
export class ToolService {
  // 创建工具
  async createTool(
    toolData: {
      name: string;
      description: string;
      category: ToolCategory;
      promptTemplate: string;
      inputSchema: any;
      outputFormat?: 'text' | 'markdown' | 'html' | 'json';
      creatorId: string;
      isPublic?: boolean;
      tags?: string[];
      icon?: string;
    }
  ): Promise<Tool> {
    try {
      // 验证输入模式
      this.validateInputSchema(toolData.inputSchema);

      // 创建工具
      const tool = await Tool.create(toolData, db);

      // 更新标签统计
      if (toolData.tags && toolData.tags.length > 0) {
        await this.updateTagsUsage(toolData.tags);
      }

      // 清除相关缓存
      await this.clearRelatedCaches(tool.category, tool.creatorId);

      logger.info('Tool created successfully', {
        toolId: tool.id,
        name: tool.name,
        creatorId: tool.creatorId,
        category: tool.category
      });

      return tool;
    } catch (error) {
      logger.error('Tool creation failed:', error);
      throw error;
    }
  }

  // 更新工具
  async updateTool(
    toolId: string,
    updates: Partial<{
      name: string;
      description: string;
      category: ToolCategory;
      promptTemplate: string;
      inputSchema: any;
      outputFormat: 'text' | 'markdown' | 'html' | 'json';
      isPublic: boolean;
      tags: string[];
      icon: string;
    }>,
    userId: string
  ): Promise<Tool> {
    try {
      const tool = await Tool.findById(toolId, db);
      if (!tool) {
        throw new ApiError(404, 'Tool not found');
      }

      // 权限检查
      if (tool.creatorId !== userId) {
        const user = await User.findById(userId, db);
        if (!user || user.role !== 'admin') {
          throw new ApiError(403, 'Permission denied');
        }
      }

      // 验证输入模式（如果提供）
      if (updates.inputSchema) {
        this.validateInputSchema(updates.inputSchema);
      }

      // 更新工具
      await tool.update(updates, db);

      // 更新标签统计
      if (updates.tags) {
        await this.updateTagsUsage(updates.tags);
      }

      // 清除相关缓存
      await this.clearRelatedCaches(tool.category, tool.creatorId, toolId);

      logger.info('Tool updated successfully', {
        toolId: tool.id,
        userId,
        updatedFields: Object.keys(updates)
      });

      return tool;
    } catch (error) {
      logger.error('Tool update failed:', error);
      throw error;
    }
  }

  // 使用工具
  async useTool(
    request: UseToolRequest,
    userId: string,
    ipAddress?: string,
    userAgent?: string
  ): Promise<UseToolResponse> {
    const sessionId = request.sessionId || uuidv4();
    
    try {
      // 获取工具信息
      const tool = await Tool.findById(request.toolId, db);
      if (!tool) {
        throw new ApiError(404, 'Tool not found');
      }

      // 检查工具访问权限
      const user = await User.findById(userId, db);
      if (!user) {
        throw new ApiError(404, 'User not found');
      }

      if (!this.canAccessTool(user, tool)) {
        throw new ApiError(403, 'Access denied to this tool');
      }

      logger.info('Starting tool usage', {
        toolId: tool.id,
        toolName: tool.name,
        userId,
        sessionId
      });

      // 验证输入数据
      this.validateToolInputs(tool.inputSchema, request.inputs);

      // 解析模板
      const prompt = aiService.parseTemplate(tool.promptTemplate, request.inputs);

      // 优化提示词
      const optimizedPrompt = await aiService.optimizePrompt(prompt, {
        toolCategory: tool.category,
        userRole: user.role
      });

      // 生成AI响应
      const startTime = Date.now();
      const aiResult = await aiService.generateText(optimizedPrompt, {
        temperature: 0.7,
        maxTokens: 2000
      });
      const processingTime = Date.now() - startTime;

      // 计算节省时间（基于工具的历史数据或估算）
      const timeSaved = this.calculateTimeSaved(tool, request.inputs, aiResult.content);

      // 生成使用建议
      const suggestions = await this.generateUsageSuggestions(tool, request.inputs, aiResult.content);

      // 记录使用日志
      await UsageLog.create({
        userId,
        toolId: tool.id,
        inputData: request.inputs,
        outputData: aiResult.content,
        timeSaved,
        sessionId,
        ipAddress,
        userAgent
      }, db);

      // 更新工具使用统计
      await tool.incrementUsage(timeSaved, db);

      // 更新缓存统计
      await this.updateUsageStats(userId, tool.id, tool.category, timeSaved);

      const response: UseToolResponse = {
        output: aiResult.content,
        sessionId,
        timeSaved,
        suggestions
      };

      logger.info('Tool usage completed', {
        toolId: tool.id,
        userId,
        sessionId,
        processingTime,
        timeSaved,
        outputLength: aiResult.content.length
      });

      return response;
    } catch (error) {
      logger.error('Tool usage failed:', {
        toolId: request.toolId,
        userId,
        sessionId,
        error: (error as Error).message
      });
      throw error;
    }
  }

  // 批量使用工具
  async batchUseTool(
    toolId: string,
    inputsList: Array<{ inputs: Record<string, any>; sessionId?: string }>,
    userId: string
  ): Promise<Array<{
    sessionId: string;
    success: boolean;
    output?: string;
    error?: string;
    timeSaved?: number;
  }>> {
    try {
      const tool = await Tool.findById(toolId, db);
      if (!tool) {
        throw new ApiError(404, 'Tool not found');
      }

      const user = await User.findById(userId, db);
      if (!user || !this.canAccessTool(user, tool)) {
        throw new ApiError(403, 'Access denied to this tool');
      }

      logger.info('Starting batch tool usage', {
        toolId,
        userId,
        batchSize: inputsList.length
      });

      // 限制批量大小
      if (inputsList.length > 10) {
        throw new ApiError(400, 'Batch size cannot exceed 10 items');
      }

      const results = [];
      
      // 逐个处理（避免并发过高）
      for (const item of inputsList) {
        const sessionId = item.sessionId || uuidv4();
        
        try {
          const response = await this.useTool({
            toolId,
            inputs: item.inputs,
            sessionId
          }, userId);

          results.push({
            sessionId,
            success: true,
            output: response.output,
            timeSaved: response.timeSaved
          });
        } catch (error) {
          results.push({
            sessionId,
            success: false,
            error: error instanceof Error ? error.message : 'Unknown error'
          });
        }

        // 批次间延迟
        await new Promise(resolve => setTimeout(resolve, 100));
      }

      logger.info('Batch tool usage completed', {
        toolId,
        userId,
        total: inputsList.length,
        success: results.filter(r => r.success).length,
        failed: results.filter(r => !r.success).length
      });

      return results;
    } catch (error) {
      logger.error('Batch tool usage failed:', error);
      throw error;
    }
  }

  // 获取工具列表
  async getTools(params: {
    category?: ToolCategory;
    search?: string;
    tags?: string[];
    isPublic?: boolean;
    creatorId?: string;
    sortBy?: 'name' | 'usageCount' | 'avgRating' | 'createdAt';
    sortOrder?: 'asc' | 'desc';
    page?: number;
    limit?: number;
  } = {}): Promise<{ tools: Tool[]; total: number }> {
    try {
      // 生成缓存键
      const cacheKey = this.generateToolListCacheKey(params);
      
      // 尝试从缓存获取
      const cachedResult = await redisService.getJSON<{ tools: any[]; total: number }>(cacheKey);
      if (cachedResult) {
        return {
          tools: cachedResult.tools.map(data => Tool.fromDatabase(data)),
          total: cachedResult.total
        };
      }

      // 从数据库查询
      const result = await Tool.search(params, db);

      // 缓存结果 (5分钟)
      await redisService.setJSON(cacheKey, {
        tools: result.tools.map(tool => tool.toApiResponse()),
        total: result.total
      }, 300);

      return result;
    } catch (error) {
      logger.error('Get tools failed:', error);
      throw error;
    }
  }

  // 获取热门工具
  async getPopularTools(limit = 10): Promise<Tool[]> {
    try {
      const cacheKey = CacheKeys.popularTools();
      
      // 尝试从缓存获取
      const cachedTools = await redisService.getJSON<any[]>(cacheKey);
      if (cachedTools) {
        return cachedTools.map(data => Tool.fromDatabase(data));
      }

      // 从数据库查询
      const tools = await Tool.getPopular(limit, db);

      // 缓存结果 (10分钟)
      await redisService.setJSON(
        cacheKey,
        tools.map(tool => tool.toApiResponse()),
        600
      );

      return tools;
    } catch (error) {
      logger.error('Get popular tools failed:', error);
      throw error;
    }
  }

  // 获取工具详情
  async getToolById(toolId: string, userId?: string): Promise<Tool> {
    try {
      const cacheKey = CacheKeys.tool(toolId);
      
      // 尝试从缓存获取
      let tool = await redisService.getJSON<any>(cacheKey);
      if (tool) {
        tool = Tool.fromDatabase(tool);
      } else {
        // 从数据库查询
        tool = await Tool.findById(toolId, db);
        if (!tool) {
          throw new ApiError(404, 'Tool not found');
        }

        // 缓存工具信息 (10分钟)
        await redisService.setJSON(cacheKey, tool.toApiResponse(), 600);
      }

      // 检查访问权限
      if (userId) {
        const user = await User.findById(userId, db);
        if (user && !this.canAccessTool(user, tool)) {
          throw new ApiError(403, 'Access denied to this tool');
        }
      } else if (!tool.isPublic) {
        throw new ApiError(403, 'This tool is not publicly accessible');
      }

      return tool;
    } catch (error) {
      logger.error('Get tool by ID failed:', error);
      throw error;
    }
  }

  // 删除工具
  async deleteTool(toolId: string, userId: string): Promise<void> {
    try {
      const tool = await Tool.findById(toolId, db);
      if (!tool) {
        throw new ApiError(404, 'Tool not found');
      }

      // 权限检查
      if (tool.creatorId !== userId) {
        const user = await User.findById(userId, db);
        if (!user || user.role !== 'admin') {
          throw new ApiError(403, 'Permission denied');
        }
      }

      // 软删除工具
      await tool.deactivate(db);

      // 清除相关缓存
      await this.clearRelatedCaches(tool.category, tool.creatorId, toolId);

      logger.info('Tool deleted successfully', { toolId, userId });
    } catch (error) {
      logger.error('Tool deletion failed:', error);
      throw error;
    }
  }

  // 收藏/取消收藏工具
  async toggleFavorite(toolId: string, userId: string): Promise<{ isFavorited: boolean }> {
    try {
      // 检查工具是否存在
      const tool = await Tool.findById(toolId, db);
      if (!tool) {
        throw new ApiError(404, 'Tool not found');
      }

      // 检查是否已收藏
      const existingFavorite = await db.query(
        'SELECT id FROM favorites WHERE user_id = $1 AND resource_id = $2 AND resource_type = $3',
        [userId, toolId, 'tool']
      );

      let isFavorited: boolean;

      if (existingFavorite.rows.length > 0) {
        // 取消收藏
        await db.query(
          'DELETE FROM favorites WHERE user_id = $1 AND resource_id = $2 AND resource_type = $3',
          [userId, toolId, 'tool']
        );
        isFavorited = false;
        logger.info('Tool unfavorited', { toolId, userId });
      } else {
        // 添加收藏
        await db.query(
          'INSERT INTO favorites (user_id, resource_id, resource_type) VALUES ($1, $2, $3)',
          [userId, toolId, 'tool']
        );
        isFavorited = true;
        logger.info('Tool favorited', { toolId, userId });
      }

      // 清除用户相关缓存
      await redisService.del(CacheKeys.userTools(userId));

      return { isFavorited };
    } catch (error) {
      logger.error('Toggle favorite failed:', error);
      throw error;
    }
  }

  // 获取用户收藏的工具
  async getUserFavoriteTools(userId: string, page = 1, limit = 20): Promise<{
    tools: Tool[];
    total: number;
  }> {
    try {
      const offset = (page - 1) * limit;

      // 查询收藏的工具
      const query = `
        SELECT t.*, f.created_at as favorited_at
        FROM tools t
        INNER JOIN favorites f ON t.id = f.resource_id
        WHERE f.user_id = $1 AND f.resource_type = 'tool' AND t.is_active = true
        ORDER BY f.created_at DESC
        LIMIT $2 OFFSET $3
      `;

      const countQuery = `
        SELECT COUNT(*) as total
        FROM tools t
        INNER JOIN favorites f ON t.id = f.resource_id
        WHERE f.user_id = $1 AND f.resource_type = 'tool' AND t.is_active = true
      `;

      const [dataResult, countResult] = await Promise.all([
        db.query(query, [userId, limit, offset]),
        db.query(countQuery, [userId])
      ]);

      const tools = dataResult.rows.map((row: any) => Tool.fromDatabase(row));
      const total = parseInt(countResult.rows[0].total);

      return { tools, total };
    } catch (error) {
      logger.error('Get user favorite tools failed:', error);
      throw error;
    }
  }

  // 私有方法

  // 验证输入模式
  private validateInputSchema(schema: any): void {
    if (!schema || typeof schema !== 'object') {
      throw new ApiError(400, 'Invalid input schema');
    }

    if (!Array.isArray(schema.fields)) {
      throw new ApiError(400, 'Input schema must have fields array');
    }

    const validTypes = ['text', 'textarea', 'select', 'multiselect', 'number', 'date', 'file'];

    for (const field of schema.fields) {
      if (!field.name || !field.label || !field.type) {
        throw new ApiError(400, 'Each field must have name, label, and type');
      }

      if (!validTypes.includes(field.type)) {
        throw new ApiError(400, `Invalid field type: ${field.type}`);
      }

      if (typeof field.required !== 'boolean') {
        throw new ApiError(400, 'Field required property must be boolean');
      }
    }
  }

  // 验证工具输入
  private validateToolInputs(schema: any, inputs: Record<string, any>): void {
    if (!schema.fields) return;

    for (const field of schema.fields) {
      const value = inputs[field.name];

      // 检查必填字段
      if (field.required && (value === undefined || value === null || value === '')) {
        throw new ApiError(400, `Field '${field.label}' is required`);
      }

      // 类型验证
      if (value !== undefined && value !== null && value !== '') {
        switch (field.type) {
          case 'number':
            if (isNaN(Number(value))) {
              throw new ApiError(400, `Field '${field.label}' must be a number`);
            }
            break;
          case 'select':
            if (field.options && !field.options.includes(value)) {
              throw new ApiError(400, `Field '${field.label}' has invalid option`);
            }
            break;
          case 'multiselect':
            if (!Array.isArray(value)) {
              throw new ApiError(400, `Field '${field.label}' must be an array`);
            }
            break;
        }
      }
    }
  }

  // 检查工具访问权限
  private canAccessTool(user: User, tool: Tool): boolean {
    // 公开工具任何人都可以访问
    if (tool.isPublic) return true;

    // 工具创建者可以访问
    if (tool.creatorId === user.id) return true;

    // 管理员可以访问所有工具
    if (user.role === 'admin') return true;

    // 同校用户可以访问（如果都有schoolId）
    if (user.schoolId && tool.creatorId) {
      // 这里需要查询工具创建者的schoolId，简化处理
      return false;
    }

    return false;
  }

  // 计算节省时间
  private calculateTimeSaved(tool: Tool, inputs: Record<string, any>, output: string): number {
    // 基于工具的历史平均节省时间
    if (tool.timeSaved > 0) {
      return tool.timeSaved;
    }

    // 基于输出内容长度的估算
    const outputWords = output.split(/\s+/).length;
    const estimatedMinutes = Math.max(5, Math.min(60, Math.ceil(outputWords / 100)));

    return estimatedMinutes;
  }

  // 生成使用建议
  private async generateUsageSuggestions(
    tool: Tool,
    inputs: Record<string, any>,
    output: string
  ): Promise<string[]> {
    try {
      return await aiService.generateRecommendations(
        `工具：${tool.name}，输入：${JSON.stringify(inputs)}，输出：${output.substring(0, 200)}`,
        tool.category
      );
    } catch (error) {
      logger.warn('Failed to generate usage suggestions:', error);
      return [];
    }
  }

  // 更新使用统计
  private async updateUsageStats(
    userId: string,
    toolId: string,
    category: ToolCategory,
    timeSaved?: number
  ): Promise<void> {
    try {
      const today = new Date().toISOString().split('T')[0];

      // 更新用户统计
      const userStatsKey = `stats:user:${userId}:${today}`;
      await redisService.pipeline([
        { command: 'hincrby', args: [userStatsKey, 'toolsUsed', 1] },
        { command: 'hincrby', args: [userStatsKey, 'timeSaved', timeSaved || 0] },
        { command: 'expire', args: [userStatsKey, 30 * 24 * 60 * 60] } // 30天
      ]);

      // 更新工具统计
      const toolStatsKey = `stats:tool:${toolId}:${today}`;
      await redisService.pipeline([
        { command: 'hincrby', args: [toolStatsKey, 'usageCount', 1] },
        { command: 'hincrby', args: [toolStatsKey, 'timeSaved', timeSaved || 0] },
        { command: 'expire', args: [toolStatsKey, 30 * 24 * 60 * 60] }
      ]);

      // 更新分类统计
      const categoryStatsKey = `stats:category:${category}:${today}`;
      await redisService.pipeline([
        { command: 'hincrby', args: [categoryStatsKey, 'usageCount', 1] },
        { command: 'hincrby', args: [categoryStatsKey, 'timeSaved', timeSaved || 0] },
        { command: 'expire', args: [categoryStatsKey, 30 * 24 * 60 * 60] }
      ]);
    } catch (error) {
      logger.warn('Failed to update usage stats:', error);
    }
  }

  // 更新标签使用统计
  private async updateTagsUsage(tags: string[]): Promise<void> {
    try {
      if (tags.length === 0) return;

      const query = `
        INSERT INTO tags (name, usage_count) 
        VALUES ${tags.map((_, i) => `($${i + 1}, 1)`).join(', ')}
        ON CONFLICT (name) 
        DO UPDATE SET usage_count = tags.usage_count + 1
      `;

      await db.query(query, tags);
    } catch (error) {
      logger.warn('Failed to update tags usage:', error);
    }
  }

  // 生成工具列表缓存键
  private generateToolListCacheKey(params: any): string {
    const key = JSON.stringify(params);
    const hash = require('crypto').createHash('md5').update(key).digest('hex');
    return `tools:list:${hash}`;
  }

  // 清除相关缓存
  private async clearRelatedCaches(
    category: ToolCategory,
    creatorId: string,
    toolId?: string
  ): Promise<void> {
    try {
      const keysToDelete = [
        CacheKeys.popularTools(),
        CacheKeys.userTools(creatorId),
        `tools:category:${category}`,
        'tools:list:*'
      ];

      if (toolId) {
        keysToDelete.push(CacheKeys.tool(toolId));
      }

      await Promise.all(
        keysToDelete.map(key => 
          key.includes('*') 
            ? redisService.deletePattern(key)
            : redisService.del(key)
        )
      );
    } catch (error) {
      logger.warn('Failed to clear related caches:', error);
    }
  }
}

// 创建工具服务实例
export const toolService = new ToolService();

export default toolService;