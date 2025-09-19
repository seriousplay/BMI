import { v4 as uuidv4 } from 'uuid';
import { IUsageLog } from '@/types';
import { DatabasePool } from '@/types/database';

export class UsageLog {
  public id: string;
  public userId: string;
  public toolId: string;
  public inputData: Record<string, any>;
  public outputData: string;
  public timeSaved?: number;
  public feedbackScore?: number;
  public feedbackComment?: string;
  public sessionId?: string;
  public ipAddress?: string;
  public userAgent?: string;
  public createdAt: Date;
  public updatedAt: Date;

  constructor(data: Partial<IUsageLog> & { ipAddress?: string; userAgent?: string }) {
    this.id = data.id || uuidv4();
    this.userId = data.userId!;
    this.toolId = data.toolId!;
    this.inputData = data.inputData!;
    this.outputData = data.outputData!;
    this.timeSaved = data.timeSaved;
    this.feedbackScore = data.feedbackScore;
    this.feedbackComment = data.feedbackComment;
    this.sessionId = data.sessionId;
    this.ipAddress = data.ipAddress;
    this.userAgent = data.userAgent;
    this.createdAt = data.createdAt || new Date();
    this.updatedAt = data.updatedAt || new Date();
  }

  // 静态方法 - 创建新的使用记录
  static async create(
    logData: {
      userId: string;
      toolId: string;
      inputData: Record<string, any>;
      outputData: string;
      timeSaved?: number;
      sessionId?: string;
      ipAddress?: string;
      userAgent?: string;
    },
    db: DatabasePool
  ): Promise<UsageLog> {
    const usageLog = new UsageLog(logData);

    const query = `
      INSERT INTO usage_logs (
        id, user_id, tool_id, input_data, output_data, time_saved,
        session_id, ip_address, user_agent, created_at, updated_at
      ) VALUES (
        $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11
      ) RETURNING *
    `;

    const values = [
      usageLog.id,
      usageLog.userId,
      usageLog.toolId,
      JSON.stringify(usageLog.inputData),
      usageLog.outputData,
      usageLog.timeSaved,
      usageLog.sessionId,
      usageLog.ipAddress,
      usageLog.userAgent,
      usageLog.createdAt,
      usageLog.updatedAt
    ];

    const result = await db.query(query, values);
    return UsageLog.fromDatabase(result.rows[0]);
  }

  // 静态方法 - 根据ID查找使用记录
  static async findById(id: string, db: DatabasePool): Promise<UsageLog | null> {
    const query = 'SELECT * FROM usage_logs WHERE id = $1';
    const result = await db.query(query, [id]);
    
    if (result.rows.length === 0) return null;
    return UsageLog.fromDatabase(result.rows[0]);
  }

  // 静态方法 - 根据用户ID查找使用记录
  static async findByUserId(
    userId: string,
    params: {
      toolId?: string;
      startDate?: Date;
      endDate?: Date;
      page?: number;
      limit?: number;
      sortOrder?: 'asc' | 'desc';
    } = {},
    db: DatabasePool
  ): Promise<{ logs: UsageLog[]; total: number }> {
    const conditions = ['user_id = $1'];
    const values: any[] = [userId];
    let paramIndex = 2;

    if (params.toolId) {
      conditions.push(`tool_id = $${paramIndex}`);
      values.push(params.toolId);
      paramIndex++;
    }

    if (params.startDate) {
      conditions.push(`created_at >= $${paramIndex}`);
      values.push(params.startDate);
      paramIndex++;
    }

    if (params.endDate) {
      conditions.push(`created_at <= $${paramIndex}`);
      values.push(params.endDate);
      paramIndex++;
    }

    // 分页
    const page = params.page || 1;
    const limit = params.limit || 20;
    const offset = (page - 1) * limit;

    // 排序
    const sortOrder = params.sortOrder || 'desc';

    // 查询总数
    const countQuery = `SELECT COUNT(*) FROM usage_logs WHERE ${conditions.join(' AND ')}`;
    const countResult = await db.query(countQuery, values);
    const total = parseInt(countResult.rows[0].count);

    // 查询数据
    const dataQuery = `
      SELECT ul.*, t.name as tool_name, t.category as tool_category
      FROM usage_logs ul
      LEFT JOIN tools t ON ul.tool_id = t.id
      WHERE ${conditions.join(' AND ')}
      ORDER BY ul.created_at ${sortOrder.toUpperCase()}
      LIMIT $${paramIndex} OFFSET $${paramIndex + 1}
    `;
    values.push(limit, offset);

    const result = await db.query(dataQuery, values);
    const logs = result.rows.map((row: any) => {
      const log = UsageLog.fromDatabase(row);
      (log as any).toolName = row.tool_name;
      (log as any).toolCategory = row.tool_category;
      return log;
    });

    return { logs, total };
  }

  // 静态方法 - 根据工具ID查找使用记录
  static async findByToolId(
    toolId: string,
    params: {
      userId?: string;
      startDate?: Date;
      endDate?: Date;
      page?: number;
      limit?: number;
      includeUserInfo?: boolean;
    } = {},
    db: DatabasePool
  ): Promise<{ logs: UsageLog[]; total: number }> {
    const conditions = ['tool_id = $1'];
    const values: any[] = [toolId];
    let paramIndex = 2;

    if (params.userId) {
      conditions.push(`user_id = $${paramIndex}`);
      values.push(params.userId);
      paramIndex++;
    }

    if (params.startDate) {
      conditions.push(`created_at >= $${paramIndex}`);
      values.push(params.startDate);
      paramIndex++;
    }

    if (params.endDate) {
      conditions.push(`created_at <= $${paramIndex}`);
      values.push(params.endDate);
      paramIndex++;
    }

    // 分页
    const page = params.page || 1;
    const limit = params.limit || 20;
    const offset = (page - 1) * limit;

    // 查询总数
    const countQuery = `SELECT COUNT(*) FROM usage_logs WHERE ${conditions.join(' AND ')}`;
    const countResult = await db.query(countQuery, values);
    const total = parseInt(countResult.rows[0].count);

    // 查询数据
    let dataQuery = '';
    if (params.includeUserInfo) {
      dataQuery = `
        SELECT ul.*, u.name as user_name, u.role as user_role
        FROM usage_logs ul
        LEFT JOIN users u ON ul.user_id = u.id
        WHERE ${conditions.join(' AND ')}
        ORDER BY ul.created_at DESC
        LIMIT $${paramIndex} OFFSET $${paramIndex + 1}
      `;
    } else {
      dataQuery = `
        SELECT * FROM usage_logs
        WHERE ${conditions.join(' AND ')}
        ORDER BY created_at DESC
        LIMIT $${paramIndex} OFFSET $${paramIndex + 1}
      `;
    }
    values.push(limit, offset);

    const result = await db.query(dataQuery, values);
    const logs = result.rows.map((row: any) => {
      const log = UsageLog.fromDatabase(row);
      if (params.includeUserInfo) {
        (log as any).userName = row.user_name;
        (log as any).userRole = row.user_role;
      }
      return log;
    });

    return { logs, total };
  }

  // 静态方法 - 获取使用统计
  static async getUsageStats(
    params: {
      userId?: string;
      toolId?: string;
      startDate?: Date;
      endDate?: Date;
      granularity?: 'day' | 'week' | 'month';
    },
    db: DatabasePool
  ): Promise<{
    totalUsage: number;
    totalTimeSaved: number;
    avgTimeSaved: number;
    timeline: Array<{ date: string; count: number; timeSaved: number }>;
  }> {
    const conditions = ['1=1'];
    const values: any[] = [];
    let paramIndex = 1;

    if (params.userId) {
      conditions.push(`user_id = $${paramIndex}`);
      values.push(params.userId);
      paramIndex++;
    }

    if (params.toolId) {
      conditions.push(`tool_id = $${paramIndex}`);
      values.push(params.toolId);
      paramIndex++;
    }

    if (params.startDate) {
      conditions.push(`created_at >= $${paramIndex}`);
      values.push(params.startDate);
      paramIndex++;
    }

    if (params.endDate) {
      conditions.push(`created_at <= $${paramIndex}`);
      values.push(params.endDate);
      paramIndex++;
    }

    // 基础统计
    const basicStatsQuery = `
      SELECT 
        COUNT(*) as total_usage,
        SUM(COALESCE(time_saved, 0)) as total_time_saved,
        AVG(COALESCE(time_saved, 0)) as avg_time_saved
      FROM usage_logs
      WHERE ${conditions.join(' AND ')}
    `;

    const basicResult = await db.query(basicStatsQuery, values);
    const {
      total_usage: totalUsage,
      total_time_saved: totalTimeSaved,
      avg_time_saved: avgTimeSaved
    } = basicResult.rows[0];

    // 时间线统计
    const granularity = params.granularity || 'day';
    let dateFormat = 'YYYY-MM-DD';
    let dateTrunc = 'day';

    if (granularity === 'week') {
      dateFormat = 'YYYY-"W"WW';
      dateTrunc = 'week';
    } else if (granularity === 'month') {
      dateFormat = 'YYYY-MM';
      dateTrunc = 'month';
    }

    const timelineQuery = `
      SELECT 
        TO_CHAR(DATE_TRUNC('${dateTrunc}', created_at), '${dateFormat}') as date,
        COUNT(*) as count,
        SUM(COALESCE(time_saved, 0)) as time_saved
      FROM usage_logs
      WHERE ${conditions.join(' AND ')}
      GROUP BY DATE_TRUNC('${dateTrunc}', created_at)
      ORDER BY DATE_TRUNC('${dateTrunc}', created_at)
    `;

    const timelineResult = await db.query(timelineQuery, values);
    const timeline = timelineResult.rows.map(row => ({
      date: row.date,
      count: parseInt(row.count),
      timeSaved: parseInt(row.time_saved || 0)
    }));

    return {
      totalUsage: parseInt(totalUsage || 0),
      totalTimeSaved: parseInt(totalTimeSaved || 0),
      avgTimeSaved: parseFloat(avgTimeSaved || 0),
      timeline
    };
  }

  // 静态方法 - 获取工具使用排行
  static async getToolRanking(
    params: {
      userId?: string;
      startDate?: Date;
      endDate?: Date;
      limit?: number;
    } = {},
    db: DatabasePool
  ): Promise<Array<{
    toolId: string;
    toolName: string;
    category: string;
    usageCount: number;
    totalTimeSaved: number;
    avgTimeSaved: number;
  }>> {
    const conditions = ['1=1'];
    const values: any[] = [];
    let paramIndex = 1;

    if (params.userId) {
      conditions.push(`ul.user_id = $${paramIndex}`);
      values.push(params.userId);
      paramIndex++;
    }

    if (params.startDate) {
      conditions.push(`ul.created_at >= $${paramIndex}`);
      values.push(params.startDate);
      paramIndex++;
    }

    if (params.endDate) {
      conditions.push(`ul.created_at <= $${paramIndex}`);
      values.push(params.endDate);
      paramIndex++;
    }

    const limit = params.limit || 10;

    const query = `
      SELECT 
        ul.tool_id,
        t.name as tool_name,
        t.category,
        COUNT(*) as usage_count,
        SUM(COALESCE(ul.time_saved, 0)) as total_time_saved,
        AVG(COALESCE(ul.time_saved, 0)) as avg_time_saved
      FROM usage_logs ul
      LEFT JOIN tools t ON ul.tool_id = t.id
      WHERE ${conditions.join(' AND ')}
      GROUP BY ul.tool_id, t.name, t.category
      ORDER BY usage_count DESC, total_time_saved DESC
      LIMIT $${paramIndex}
    `;
    values.push(limit);

    const result = await db.query(query, values);
    return result.rows.map(row => ({
      toolId: row.tool_id,
      toolName: row.tool_name,
      category: row.category,
      usageCount: parseInt(row.usage_count),
      totalTimeSaved: parseInt(row.total_time_saved || 0),
      avgTimeSaved: parseFloat(row.avg_time_saved || 0)
    }));
  }

  // 更新反馈信息
  async updateFeedback(
    feedback: {
      feedbackScore?: number;
      feedbackComment?: string;
      timeSaved?: number;
    },
    db: DatabasePool
  ): Promise<void> {
    const fields = [];
    const values = [];
    let paramIndex = 1;

    if (feedback.feedbackScore !== undefined) {
      fields.push(`feedback_score = $${paramIndex++}`);
      values.push(feedback.feedbackScore);
      this.feedbackScore = feedback.feedbackScore;
    }

    if (feedback.feedbackComment !== undefined) {
      fields.push(`feedback_comment = $${paramIndex++}`);
      values.push(feedback.feedbackComment);
      this.feedbackComment = feedback.feedbackComment;
    }

    if (feedback.timeSaved !== undefined) {
      fields.push(`time_saved = $${paramIndex++}`);
      values.push(feedback.timeSaved);
      this.timeSaved = feedback.timeSaved;
    }

    if (fields.length === 0) return;

    this.updatedAt = new Date();
    fields.push(`updated_at = $${paramIndex++}`);
    values.push(this.updatedAt);

    const query = `
      UPDATE usage_logs 
      SET ${fields.join(', ')}
      WHERE id = $${paramIndex}
    `;
    values.push(this.id);

    await db.query(query, values);
  }

  // 删除使用记录
  async delete(db: DatabasePool): Promise<void> {
    const query = 'DELETE FROM usage_logs WHERE id = $1';
    await db.query(query, [this.id]);
  }

  // 导出数据
  toExportFormat(): Record<string, any> {
    return {
      id: this.id,
      userId: this.userId,
      toolId: this.toolId,
      inputData: this.inputData,
      outputData: this.outputData,
      timeSaved: this.timeSaved,
      feedbackScore: this.feedbackScore,
      feedbackComment: this.feedbackComment,
      sessionId: this.sessionId,
      createdAt: this.createdAt,
      updatedAt: this.updatedAt
    };
  }

  // 转换为API响应格式
  toApiResponse(): IUsageLog {
    return {
      id: this.id,
      userId: this.userId,
      toolId: this.toolId,
      inputData: this.inputData,
      outputData: this.outputData,
      timeSaved: this.timeSaved,
      feedbackScore: this.feedbackScore,
      feedbackComment: this.feedbackComment,
      sessionId: this.sessionId,
      createdAt: this.createdAt,
      updatedAt: this.updatedAt
    };
  }

  // 从数据库记录创建UsageLog实例
  static fromDatabase(row: any): UsageLog {
    return new UsageLog({
      id: row.id,
      userId: row.user_id,
      toolId: row.tool_id,
      inputData: typeof row.input_data === 'string' 
        ? JSON.parse(row.input_data) 
        : row.input_data,
      outputData: row.output_data,
      timeSaved: row.time_saved,
      feedbackScore: row.feedback_score,
      feedbackComment: row.feedback_comment,
      sessionId: row.session_id,
      ipAddress: row.ip_address,
      userAgent: row.user_agent,
      createdAt: row.created_at,
      updatedAt: row.updated_at
    });
  }
}