import { v4 as uuidv4 } from 'uuid';
import { ITemplate, ToolCategory } from '@/types';
import { DatabasePool } from '@/types/database';

export class Template {
  public id: string;
  public toolId: string;
  public name: string;
  public description?: string;
  public content: string;
  public variables: Record<string, any>;
  public creatorId: string;
  public isPublic: boolean;
  public usageCount: number;
  public category: ToolCategory;
  public tags: string[];
  public version: number;
  public isActive: boolean;
  public createdAt: Date;
  public updatedAt: Date;

  constructor(data: Partial<ITemplate> & { version?: number; isActive?: boolean }) {
    this.id = data.id || uuidv4();
    this.toolId = data.toolId!;
    this.name = data.name!;
    this.description = data.description;
    this.content = data.content!;
    this.variables = data.variables || {};
    this.creatorId = data.creatorId!;
    this.isPublic = data.isPublic ?? false;
    this.usageCount = data.usageCount || 0;
    this.category = data.category!;
    this.tags = data.tags || [];
    this.version = data.version || 1;
    this.isActive = data.isActive ?? true;
    this.createdAt = data.createdAt || new Date();
    this.updatedAt = data.updatedAt || new Date();
  }

  // 静态方法 - 创建新模板
  static async create(
    templateData: {
      toolId: string;
      name: string;
      description?: string;
      content: string;
      variables?: Record<string, any>;
      creatorId: string;
      isPublic?: boolean;
      category: ToolCategory;
      tags?: string[];
    },
    db: DatabasePool
  ): Promise<Template> {
    const template = new Template(templateData);

    const query = `
      INSERT INTO templates (
        id, tool_id, name, description, content, variables, 
        creator_id, is_public, usage_count, category, tags,
        version, is_active, created_at, updated_at
      ) VALUES (
        $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, 
        $11, $12, $13, $14, $15
      ) RETURNING *
    `;

    const values = [
      template.id,
      template.toolId,
      template.name,
      template.description,
      template.content,
      JSON.stringify(template.variables),
      template.creatorId,
      template.isPublic,
      template.usageCount,
      template.category,
      JSON.stringify(template.tags),
      template.version,
      template.isActive,
      template.createdAt,
      template.updatedAt
    ];

    const result = await db.query(query, values);
    return Template.fromDatabase(result.rows[0]);
  }

  // 静态方法 - 根据ID查找模板
  static async findById(id: string, db: DatabasePool): Promise<Template | null> {
    const query = 'SELECT * FROM templates WHERE id = $1 AND is_active = true';
    const result = await db.query(query, [id]);
    
    if (result.rows.length === 0) return null;
    return Template.fromDatabase(result.rows[0]);
  }

  // 静态方法 - 根据工具ID查找模板
  static async findByToolId(
    toolId: string,
    params: {
      page?: number;
      limit?: number;
      isPublic?: boolean;
      creatorId?: string;
    } = {},
    db: DatabasePool
  ): Promise<{ templates: Template[]; total: number }> {
    const conditions = ['tool_id = $1', 'is_active = true'];
    const values: any[] = [toolId];
    let paramIndex = 2;

    if (params.isPublic !== undefined) {
      conditions.push(`is_public = $${paramIndex}`);
      values.push(params.isPublic);
      paramIndex++;
    }

    if (params.creatorId) {
      conditions.push(`creator_id = $${paramIndex}`);
      values.push(params.creatorId);
      paramIndex++;
    }

    // 分页
    const page = params.page || 1;
    const limit = params.limit || 20;
    const offset = (page - 1) * limit;

    // 查询总数
    const countQuery = `SELECT COUNT(*) FROM templates WHERE ${conditions.join(' AND ')}`;
    const countResult = await db.query(countQuery, values);
    const total = parseInt(countResult.rows[0].count);

    // 查询数据
    const dataQuery = `
      SELECT t.*, tl.name as tool_name
      FROM templates t
      LEFT JOIN tools tl ON t.tool_id = tl.id
      WHERE ${conditions.join(' AND ')}
      ORDER BY t.usage_count DESC, t.created_at DESC
      LIMIT $${paramIndex} OFFSET $${paramIndex + 1}
    `;
    values.push(limit, offset);

    const result = await db.query(dataQuery, values);
    const templates = result.rows.map((row: any) => Template.fromDatabase(row));

    return { templates, total };
  }

  // 静态方法 - 搜索模板
  static async search(
    params: {
      keyword?: string;
      category?: ToolCategory;
      tags?: string[];
      toolId?: string;
      creatorId?: string;
      isPublic?: boolean;
      page?: number;
      limit?: number;
      sortBy?: 'name' | 'usageCount' | 'createdAt';
      sortOrder?: 'asc' | 'desc';
    },
    db: DatabasePool
  ): Promise<{ templates: Template[]; total: number }> {
    const conditions = ['t.is_active = true'];
    const values: any[] = [];
    let paramIndex = 1;

    // 构建查询条件
    if (params.keyword) {
      conditions.push(`(t.name ILIKE $${paramIndex} OR t.description ILIKE $${paramIndex})`);
      values.push(`%${params.keyword}%`);
      paramIndex++;
    }

    if (params.category) {
      conditions.push(`t.category = $${paramIndex}`);
      values.push(params.category);
      paramIndex++;
    }

    if (params.tags && params.tags.length > 0) {
      conditions.push(`t.tags @> $${paramIndex}`);
      values.push(JSON.stringify(params.tags));
      paramIndex++;
    }

    if (params.toolId) {
      conditions.push(`t.tool_id = $${paramIndex}`);
      values.push(params.toolId);
      paramIndex++;
    }

    if (params.creatorId) {
      conditions.push(`t.creator_id = $${paramIndex}`);
      values.push(params.creatorId);
      paramIndex++;
    }

    if (params.isPublic !== undefined) {
      conditions.push(`t.is_public = $${paramIndex}`);
      values.push(params.isPublic);
      paramIndex++;
    }

    // 构建排序
    const sortBy = params.sortBy || 'createdAt';
    const sortOrder = params.sortOrder || 'desc';
    let orderByField = 't.created_at';
    
    if (sortBy === 'name') orderByField = 't.name';
    else if (sortBy === 'usageCount') orderByField = 't.usage_count';
    
    const orderBy = `ORDER BY ${orderByField} ${sortOrder.toUpperCase()}`;

    // 分页
    const page = params.page || 1;
    const limit = params.limit || 20;
    const offset = (page - 1) * limit;

    // 查询总数
    const countQuery = `SELECT COUNT(*) FROM templates t WHERE ${conditions.join(' AND ')}`;
    const countResult = await db.query(countQuery, values);
    const total = parseInt(countResult.rows[0].count);

    // 查询数据
    const dataQuery = `
      SELECT t.*, tl.name as tool_name
      FROM templates t
      LEFT JOIN tools tl ON t.tool_id = tl.id
      WHERE ${conditions.join(' AND ')}
      ${orderBy}
      LIMIT $${paramIndex} OFFSET $${paramIndex + 1}
    `;
    values.push(limit, offset);

    const result = await db.query(dataQuery, values);
    const templates = result.rows.map((row: any) => Template.fromDatabase(row));

    return { templates, total };
  }

  // 静态方法 - 获取热门模板
  static async getPopular(limit = 10, db: DatabasePool): Promise<Template[]> {
    const query = `
      SELECT t.*, tl.name as tool_name
      FROM templates t
      LEFT JOIN tools tl ON t.tool_id = tl.id
      WHERE t.is_active = true AND t.is_public = true
      ORDER BY t.usage_count DESC, t.created_at DESC
      LIMIT $1
    `;
    
    const result = await db.query(query, [limit]);
    return result.rows.map((row: any) => Template.fromDatabase(row));
  }

  // 静态方法 - 获取最新模板
  static async getLatest(limit = 10, db: DatabasePool): Promise<Template[]> {
    const query = `
      SELECT t.*, tl.name as tool_name
      FROM templates t
      LEFT JOIN tools tl ON t.tool_id = tl.id
      WHERE t.is_active = true AND t.is_public = true
      ORDER BY t.created_at DESC
      LIMIT $1
    `;
    
    const result = await db.query(query, [limit]);
    return result.rows.map((row: any) => Template.fromDatabase(row));
  }

  // 静态方法 - 获取用户的模板
  static async getByCreator(
    creatorId: string,
    page = 1,
    limit = 20,
    db: DatabasePool
  ): Promise<{ templates: Template[]; total: number }> {
    const offset = (page - 1) * limit;
    
    const countQuery = `
      SELECT COUNT(*) FROM templates 
      WHERE creator_id = $1 AND is_active = true
    `;
    const countResult = await db.query(countQuery, [creatorId]);
    const total = parseInt(countResult.rows[0].count);

    const query = `
      SELECT t.*, tl.name as tool_name
      FROM templates t
      LEFT JOIN tools tl ON t.tool_id = tl.id
      WHERE t.creator_id = $1 AND t.is_active = true
      ORDER BY t.created_at DESC
      LIMIT $2 OFFSET $3
    `;
    
    const result = await db.query(query, [creatorId, limit, offset]);
    const templates = result.rows.map((row: any) => Template.fromDatabase(row));

    return { templates, total };
  }

  // 更新模板信息
  async update(
    updates: Partial<Pick<ITemplate, 'name' | 'description' | 'content' | 'variables' 
      | 'isPublic' | 'tags'>>,
    db: DatabasePool
  ): Promise<void> {
    const fields = [];
    const values = [];
    let paramIndex = 1;

    const updateableFields = ['name', 'description', 'content', 'variables', 'isPublic', 'tags'];

    for (const [key, value] of Object.entries(updates)) {
      if (updateableFields.includes(key) && value !== undefined) {
        let dbKey = key;
        let dbValue = value;

        // 转换字段名
        if (key === 'isPublic') dbKey = 'is_public';

        // JSON字段需要序列化
        if (key === 'variables' || key === 'tags') {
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
      UPDATE templates 
      SET ${fields.join(', ')}
      WHERE id = $${paramIndex}
    `;
    values.push(this.id);

    await db.query(query, values);
  }

  // 增加使用次数
  async incrementUsage(db: DatabasePool): Promise<void> {
    this.usageCount++;
    this.updatedAt = new Date();

    const query = `
      UPDATE templates 
      SET usage_count = $1, updated_at = $2
      WHERE id = $3
    `;
    await db.query(query, [this.usageCount, this.updatedAt, this.id]);
  }

  // 软删除模板
  async deactivate(db: DatabasePool): Promise<void> {
    this.isActive = false;
    this.updatedAt = new Date();

    const query = 'UPDATE templates SET is_active = false, updated_at = $1 WHERE id = $2';
    await db.query(query, [this.updatedAt, this.id]);
  }

  // 发布模板
  async publish(db: DatabasePool): Promise<void> {
    this.isPublic = true;
    this.updatedAt = new Date();

    const query = 'UPDATE templates SET is_public = true, updated_at = $1 WHERE id = $2';
    await db.query(query, [this.updatedAt, this.id]);
  }

  // 取消发布模板
  async unpublish(db: DatabasePool): Promise<void> {
    this.isPublic = false;
    this.updatedAt = new Date();

    const query = 'UPDATE templates SET is_public = false, updated_at = $1 WHERE id = $2';
    await db.query(query, [this.updatedAt, this.id]);
  }

  // 复制模板
  async duplicate(
    newCreatorId: string,
    newName?: string,
    db?: DatabasePool
  ): Promise<Template> {
    const duplicatedTemplate = new Template({
      toolId: this.toolId,
      name: newName || `${this.name} (副本)`,
      description: this.description,
      content: this.content,
      variables: { ...this.variables },
      creatorId: newCreatorId,
      isPublic: false, // 复制的模板默认为私有
      category: this.category,
      tags: [...this.tags]
    });

    if (db) {
      return await Template.create(duplicatedTemplate, db);
    }

    return duplicatedTemplate;
  }

  // 验证模板变量
  validateVariables(): { isValid: boolean; errors: string[] } {
    const errors: string[] = [];

    // 检查必需的变量是否存在
    const contentVariables = this.extractVariablesFromContent();
    for (const variable of contentVariables) {
      if (!(variable in this.variables)) {
        errors.push(`缺少变量定义: ${variable}`);
      }
    }

    // 检查变量值的类型和格式
    for (const [key, value] of Object.entries(this.variables)) {
      if (value === null || value === undefined || value === '') {
        errors.push(`变量 ${key} 的值不能为空`);
      }
    }

    return {
      isValid: errors.length === 0,
      errors
    };
  }

  // 从模板内容中提取变量
  private extractVariablesFromContent(): string[] {
    const variablePattern = /\$\{(\w+)\}/g;
    const variables: string[] = [];
    let match;

    while ((match = variablePattern.exec(this.content)) !== null) {
      if (!variables.includes(match[1])) {
        variables.push(match[1]);
      }
    }

    return variables;
  }

  // 渲染模板内容
  render(customVariables?: Record<string, any>): string {
    const variables = { ...this.variables, ...customVariables };
    let renderedContent = this.content;

    for (const [key, value] of Object.entries(variables)) {
      const regex = new RegExp(`\\$\\{${key}\\}`, 'g');
      renderedContent = renderedContent.replace(regex, String(value));
    }

    return renderedContent;
  }

  // 转换为API响应格式
  toApiResponse(): ITemplate {
    return {
      id: this.id,
      toolId: this.toolId,
      name: this.name,
      description: this.description,
      content: this.content,
      variables: this.variables,
      creatorId: this.creatorId,
      isPublic: this.isPublic,
      usageCount: this.usageCount,
      category: this.category,
      tags: this.tags,
      createdAt: this.createdAt,
      updatedAt: this.updatedAt
    };
  }

  // 从数据库记录创建Template实例
  static fromDatabase(row: any): Template {
    return new Template({
      id: row.id,
      toolId: row.tool_id,
      name: row.name,
      description: row.description,
      content: row.content,
      variables: typeof row.variables === 'string' 
        ? JSON.parse(row.variables) 
        : row.variables || {},
      creatorId: row.creator_id,
      isPublic: row.is_public,
      usageCount: row.usage_count,
      category: row.category as ToolCategory,
      tags: typeof row.tags === 'string' 
        ? JSON.parse(row.tags) 
        : row.tags || [],
      version: row.version,
      isActive: row.is_active,
      createdAt: row.created_at,
      updatedAt: row.updated_at
    });
  }
}