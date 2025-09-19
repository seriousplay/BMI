import { v4 as uuidv4 } from 'uuid';
import { ITool, ToolCategory, ToolInputSchema } from '@/types';
import { DatabasePool } from '@/types/database';

export class Tool {
  public id: string;
  public name: string;
  public description: string;
  public category: ToolCategory;
  public icon?: string;
  public promptTemplate: string;
  public inputSchema: ToolInputSchema;
  public outputFormat: 'text' | 'markdown' | 'html' | 'json';
  public creatorId: string;
  public isPublic: boolean;
  public usageCount: number;
  public avgRating: number;
  public timeSaved: number;
  public tags: string[];
  public isOfficial: boolean;
  public version: number;
  public isActive: boolean;
  public createdAt: Date;
  public updatedAt: Date;

  constructor(data: Partial<ITool> & { version?: number; isActive?: boolean }) {
    this.id = data.id || uuidv4();
    this.name = data.name!;
    this.description = data.description!;
    this.category = data.category!;
    this.icon = data.icon;
    this.promptTemplate = data.promptTemplate!;
    this.inputSchema = data.inputSchema!;
    this.outputFormat = data.outputFormat || 'text';
    this.creatorId = data.creatorId!;
    this.isPublic = data.isPublic ?? false;
    this.usageCount = data.usageCount || 0;
    this.avgRating = data.avgRating || 0;
    this.timeSaved = data.timeSaved || 0;
    this.tags = data.tags || [];
    this.isOfficial = data.isOfficial ?? false;
    this.version = data.version || 1;
    this.isActive = data.isActive ?? true;
    this.createdAt = data.createdAt || new Date();
    this.updatedAt = data.updatedAt || new Date();
  }

  // 静态方法 - 创建新工具
  static async create(
    toolData: {
      name: string;
      description: string;
      category: ToolCategory;
      promptTemplate: string;
      inputSchema: ToolInputSchema;
      outputFormat?: 'text' | 'markdown' | 'html' | 'json';
      creatorId: string;
      isPublic?: boolean;
      tags?: string[];
      icon?: string;
    },
    db: DatabasePool
  ): Promise<Tool> {
    const tool = new Tool(toolData);

    const query = `
      INSERT INTO tools (
        id, name, description, category, icon, prompt_template, 
        input_schema, output_format, creator_id, is_public, 
        usage_count, avg_rating, time_saved, tags, is_official,
        version, is_active, created_at, updated_at
      ) VALUES (
        $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, 
        $11, $12, $13, $14, $15, $16, $17, $18, $19
      ) RETURNING *
    `;

    const values = [
      tool.id,
      tool.name,
      tool.description,
      tool.category,
      tool.icon,
      tool.promptTemplate,
      JSON.stringify(tool.inputSchema),
      tool.outputFormat,
      tool.creatorId,
      tool.isPublic,
      tool.usageCount,
      tool.avgRating,
      tool.timeSaved,
      JSON.stringify(tool.tags),
      tool.isOfficial,
      tool.version,
      tool.isActive,
      tool.createdAt,
      tool.updatedAt
    ];

    const result = await db.query(query, values);
    return Tool.fromDatabase(result.rows[0]);
  }

  // 静态方法 - 根据ID查找工具
  static async findById(id: string, db: DatabasePool): Promise<Tool | null> {
    const query = 'SELECT * FROM tools WHERE id = $1 AND is_active = true';
    const result = await db.query(query, [id]);
    
    if (result.rows.length === 0) return null;
    return Tool.fromDatabase(result.rows[0]);
  }

  // 静态方法 - 搜索工具
  static async search(
    params: {
      keyword?: string;
      category?: ToolCategory;
      tags?: string[];
      creatorId?: string;
      isPublic?: boolean;
      page?: number;
      limit?: number;
      sortBy?: 'name' | 'usageCount' | 'avgRating' | 'createdAt';
      sortOrder?: 'asc' | 'desc';
    },
    db: DatabasePool
  ): Promise<{ tools: Tool[]; total: number }> {
    const conditions = ['is_active = true'];
    const values: any[] = [];
    let paramIndex = 1;

    // 构建查询条件
    if (params.keyword) {
      conditions.push(`(name ILIKE $${paramIndex} OR description ILIKE $${paramIndex})`);
      values.push(`%${params.keyword}%`);
      paramIndex++;
    }

    if (params.category) {
      conditions.push(`category = $${paramIndex}`);
      values.push(params.category);
      paramIndex++;
    }

    if (params.tags && params.tags.length > 0) {
      conditions.push(`tags @> $${paramIndex}`);
      values.push(JSON.stringify(params.tags));
      paramIndex++;
    }

    if (params.creatorId) {
      conditions.push(`creator_id = $${paramIndex}`);
      values.push(params.creatorId);
      paramIndex++;
    }

    if (params.isPublic !== undefined) {
      conditions.push(`is_public = $${paramIndex}`);
      values.push(params.isPublic);
      paramIndex++;
    }

    // 构建排序
    const sortBy = params.sortBy || 'createdAt';
    const sortOrder = params.sortOrder || 'desc';
    
    // 映射前端字段到数据库字段
    const columnMap: Record<string, string> = {
      'name': 'name',
      'usageCount': 'usage_count',
      'avgRating': 'avg_rating',
      'createdAt': 'created_at'
    };
    
    const dbColumn = columnMap[sortBy] || 'created_at';
    const orderBy = `ORDER BY ${dbColumn} ${sortOrder.toUpperCase()}`;

    // 分页
    const page = params.page || 1;
    const limit = params.limit || 20;
    const offset = (page - 1) * limit;

    // 查询总数
    const countQuery = `SELECT COUNT(*) FROM tools WHERE ${conditions.join(' AND ')}`;
    const countResult = await db.query(countQuery, values);
    const total = parseInt(countResult.rows[0].count);

    // 查询数据
    const dataQuery = `
      SELECT * FROM tools 
      WHERE ${conditions.join(' AND ')}
      ${orderBy}
      LIMIT $${paramIndex} OFFSET $${paramIndex + 1}
    `;
    values.push(limit, offset);

    const result = await db.query(dataQuery, values);
    const tools = result.rows.map((row: any) => Tool.fromDatabase(row));

    return { tools, total };
  }

  // 静态方法 - 获取热门工具
  static async getPopular(limit = 10, db: DatabasePool): Promise<Tool[]> {
    const query = `
      SELECT * FROM tools 
      WHERE is_active = true AND is_public = true
      ORDER BY usage_count DESC, avg_rating DESC
      LIMIT $1
    `;
    
    const result = await db.query(query, [limit]);
    return result.rows.map((row: any) => Tool.fromDatabase(row));
  }

  // 静态方法 - 获取最新工具
  static async getLatest(limit = 10, db: DatabasePool): Promise<Tool[]> {
    const query = `
      SELECT * FROM tools 
      WHERE is_active = true AND is_public = true
      ORDER BY created_at DESC
      LIMIT $1
    `;
    
    const result = await db.query(query, [limit]);
    return result.rows.map((row: any) => Tool.fromDatabase(row));
  }

  // 静态方法 - 根据分类获取工具
  static async getByCategory(
    category: ToolCategory,
    limit = 20,
    db: DatabasePool
  ): Promise<Tool[]> {
    const query = `
      SELECT * FROM tools 
      WHERE category = $1 AND is_active = true AND is_public = true
      ORDER BY usage_count DESC
      LIMIT $2
    `;
    
    const result = await db.query(query, [category, limit]);
    return result.rows.map((row: any) => Tool.fromDatabase(row));
  }

  // 更新工具信息
  async update(
    updates: Partial<Pick<ITool, 'name' | 'description' | 'category' | 'promptTemplate' 
      | 'inputSchema' | 'outputFormat' | 'isPublic' | 'tags' | 'icon'>>,
    db: DatabasePool
  ): Promise<void> {
    const fields = [];
    const values = [];
    let paramIndex = 1;

    const updateableFields = [
      'name', 'description', 'category', 'promptTemplate', 
      'inputSchema', 'outputFormat', 'isPublic', 'tags', 'icon'
    ];

    for (const [key, value] of Object.entries(updates)) {
      if (updateableFields.includes(key) && value !== undefined) {
        let dbKey = key;
        let dbValue = value;

        // 转换字段名
        if (key === 'promptTemplate') dbKey = 'prompt_template';
        else if (key === 'inputSchema') dbKey = 'input_schema';
        else if (key === 'outputFormat') dbKey = 'output_format';
        else if (key === 'isPublic') dbKey = 'is_public';

        // JSON字段需要序列化
        if (key === 'inputSchema' || key === 'tags') {
          dbValue = JSON.stringify(value);
        }

        fields.push(`${dbKey} = $${paramIndex++}`);
        values.push(dbValue);
        (this as any)[key] = value;
      }
    }

    if (fields.length === 0) return;

    // 更新版本号和时间戳
    this.version++;
    this.updatedAt = new Date();
    fields.push(`version = $${paramIndex++}`);
    fields.push(`updated_at = $${paramIndex++}`);
    values.push(this.version, this.updatedAt);

    const query = `
      UPDATE tools 
      SET ${fields.join(', ')}
      WHERE id = $${paramIndex}
    `;
    values.push(this.id);

    await db.query(query, values);
  }

  // 增加使用次数
  async incrementUsage(timeSaved?: number, db?: DatabasePool): Promise<void> {
    this.usageCount++;
    if (timeSaved) {
      const totalTimeSaved = (this.timeSaved * (this.usageCount - 1)) + timeSaved;
      this.timeSaved = Math.round(totalTimeSaved / this.usageCount);
    }
    this.updatedAt = new Date();

    if (db) {
      const query = `
        UPDATE tools 
        SET usage_count = $1, time_saved = $2, updated_at = $3
        WHERE id = $4
      `;
      await db.query(query, [this.usageCount, this.timeSaved, this.updatedAt, this.id]);
    }
  }

  // 更新评分
  async updateRating(newRating: number, db: DatabasePool): Promise<void> {
    // 计算新的平均评分
    const totalRating = this.avgRating * this.usageCount + newRating;
    this.avgRating = Math.round((totalRating / (this.usageCount + 1)) * 100) / 100;
    this.updatedAt = new Date();

    const query = 'UPDATE tools SET avg_rating = $1, updated_at = $2 WHERE id = $3';
    await db.query(query, [this.avgRating, this.updatedAt, this.id]);
  }

  // 软删除工具
  async deactivate(db: DatabasePool): Promise<void> {
    this.isActive = false;
    this.updatedAt = new Date();

    const query = 'UPDATE tools SET is_active = false, updated_at = $1 WHERE id = $2';
    await db.query(query, [this.updatedAt, this.id]);
  }

  // 发布工具
  async publish(db: DatabasePool): Promise<void> {
    this.isPublic = true;
    this.updatedAt = new Date();

    const query = 'UPDATE tools SET is_public = true, updated_at = $1 WHERE id = $2';
    await db.query(query, [this.updatedAt, this.id]);
  }

  // 取消发布工具
  async unpublish(db: DatabasePool): Promise<void> {
    this.isPublic = false;
    this.updatedAt = new Date();

    const query = 'UPDATE tools SET is_public = false, updated_at = $1 WHERE id = $2';
    await db.query(query, [this.updatedAt, this.id]);
  }

  // 获取工具的模板数量
  async getTemplateCount(db: DatabasePool): Promise<number> {
    const query = 'SELECT COUNT(*) FROM templates WHERE tool_id = $1 AND is_active = true';
    const result = await db.query(query, [this.id]);
    return parseInt(result.rows[0].count);
  }

  // 获取工具的最近使用记录
  async getRecentUsage(days = 7, db: DatabasePool): Promise<Array<{ date: string; count: number }>> {
    const query = `
      SELECT 
        DATE(created_at) as date,
        COUNT(*) as count
      FROM usage_logs 
      WHERE tool_id = $1 
        AND created_at >= NOW() - INTERVAL '${days} days'
      GROUP BY DATE(created_at)
      ORDER BY date ASC
    `;
    
    const result = await db.query(query, [this.id]);
    return result.rows.map(row => ({
      date: row.date,
      count: parseInt(row.count)
    }));
  }

  // 转换为API响应格式
  toApiResponse(): ITool {
    return {
      id: this.id,
      name: this.name,
      description: this.description,
      category: this.category,
      icon: this.icon,
      promptTemplate: this.promptTemplate,
      inputSchema: this.inputSchema,
      outputFormat: this.outputFormat,
      creatorId: this.creatorId,
      isPublic: this.isPublic,
      usageCount: this.usageCount,
      avgRating: this.avgRating,
      timeSaved: this.timeSaved,
      tags: this.tags,
      isOfficial: this.isOfficial,
      createdAt: this.createdAt,
      updatedAt: this.updatedAt
    };
  }

  // 从数据库记录创建Tool实例
  static fromDatabase(row: any): Tool {
    return new Tool({
      id: row.id,
      name: row.name,
      description: row.description,
      category: row.category as ToolCategory,
      icon: row.icon,
      promptTemplate: row.prompt_template,
      inputSchema: typeof row.input_schema === 'string' 
        ? JSON.parse(row.input_schema) 
        : row.input_schema,
      outputFormat: row.output_format,
      creatorId: row.creator_id,
      isPublic: row.is_public,
      usageCount: row.usage_count,
      avgRating: parseFloat(row.avg_rating || 0),
      timeSaved: row.time_saved,
      tags: typeof row.tags === 'string' 
        ? JSON.parse(row.tags) 
        : row.tags || [],
      isOfficial: row.is_official,
      version: row.version,
      isActive: row.is_active,
      createdAt: row.created_at,
      updatedAt: row.updated_at
    });
  }
}