import { v4 as uuidv4 } from 'uuid';
import bcrypt from 'bcryptjs';
import { IUser, UserRole, UserPreferences } from '@/types';
import { DatabasePool } from '@/types/database';

export class User {
  public id: string;
  public email: string;
  public name: string;
  public avatar?: string;
  public role: UserRole;
  public schoolId?: string;
  public schoolName?: string;
  public isActive: boolean;
  public lastLoginAt?: Date;
  public preferences: UserPreferences;
  public createdAt: Date;
  public updatedAt: Date;
  private passwordHash?: string;

  constructor(data: Partial<IUser> & { password?: string }) {
    this.id = data.id || uuidv4();
    this.email = data.email!;
    this.name = data.name!;
    this.avatar = data.avatar;
    this.role = data.role!;
    this.schoolId = data.schoolId;
    this.schoolName = data.schoolName;
    this.isActive = data.isActive ?? true;
    this.lastLoginAt = data.lastLoginAt;
    this.preferences = data.preferences || {
      theme: 'light',
      language: 'zh',
      notifications: { email: true, push: true },
      defaultToolCategories: []
    };
    this.createdAt = data.createdAt || new Date();
    this.updatedAt = data.updatedAt || new Date();
  }

  // 设置密码
  async setPassword(password: string): Promise<void> {
    const saltRounds = 12;
    this.passwordHash = await bcrypt.hash(password, saltRounds);
  }

  // 验证密码
  async verifyPassword(password: string): Promise<boolean> {
    if (!this.passwordHash) return false;
    return await bcrypt.compare(password, this.passwordHash);
  }

  // 更新最后登录时间
  updateLastLogin(): void {
    this.lastLoginAt = new Date();
    this.updatedAt = new Date();
  }

  // 转换为安全的用户对象（不包含密码）
  toSafeObject(): Omit<IUser, 'passwordHash'> {
    return {
      id: this.id,
      email: this.email,
      name: this.name,
      avatar: this.avatar,
      role: this.role,
      schoolId: this.schoolId,
      schoolName: this.schoolName,
      isActive: this.isActive,
      lastLoginAt: this.lastLoginAt,
      preferences: this.preferences,
      createdAt: this.createdAt,
      updatedAt: this.updatedAt
    };
  }

  // 静态方法 - 创建新用户
  static async create(
    userData: {
      email: string;
      password: string;
      name: string;
      role: UserRole;
      schoolId?: string;
      schoolName?: string;
    },
    db: DatabasePool
  ): Promise<User> {
    const user = new User(userData);
    await user.setPassword(userData.password);

    const query = `
      INSERT INTO users (
        id, email, password_hash, name, role, school_id, school_name,
        is_active, preferences, created_at, updated_at
      ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
      RETURNING *
    `;

    const values = [
      user.id,
      user.email,
      user.passwordHash,
      user.name,
      user.role,
      user.schoolId,
      user.schoolName,
      user.isActive,
      JSON.stringify(user.preferences),
      user.createdAt,
      user.updatedAt
    ];

    const result = await db.query(query, values);
    return User.fromDatabase(result.rows[0]);
  }

  // 静态方法 - 根据ID查找用户
  static async findById(id: string, db: DatabasePool): Promise<User | null> {
    const query = 'SELECT * FROM users WHERE id = $1 AND is_active = true';
    const result = await db.query(query, [id]);
    
    if (result.rows.length === 0) return null;
    return User.fromDatabase(result.rows[0]);
  }

  // 静态方法 - 根据邮箱查找用户
  static async findByEmail(email: string, db: DatabasePool): Promise<User | null> {
    const query = 'SELECT * FROM users WHERE email = $1 AND is_active = true';
    const result = await db.query(query, [email]);
    
    if (result.rows.length === 0) return null;
    return User.fromDatabase(result.rows[0]);
  }

  // 静态方法 - 获取学校用户列表
  static async findBySchool(
    schoolId: string,
    page = 1,
    limit = 20,
    db: DatabasePool
  ): Promise<{ users: User[]; total: number }> {
    const offset = (page - 1) * limit;
    
    const countQuery = 'SELECT COUNT(*) FROM users WHERE school_id = $1 AND is_active = true';
    const countResult = await db.query(countQuery, [schoolId]);
    const total = parseInt(countResult.rows[0].count);

    const query = `
      SELECT * FROM users 
      WHERE school_id = $1 AND is_active = true
      ORDER BY created_at DESC
      LIMIT $2 OFFSET $3
    `;
    const result = await db.query(query, [schoolId, limit, offset]);

    const users = result.rows.map((row: any) => User.fromDatabase(row));
    return { users, total };
  }

  // 更新用户信息
  async update(
    updates: Partial<Pick<IUser, 'name' | 'avatar' | 'preferences' | 'schoolName'>>,
    db: DatabasePool
  ): Promise<void> {
    const fields = [];
    const values = [];
    let paramIndex = 1;

    if (updates.name !== undefined) {
      fields.push(`name = $${paramIndex++}`);
      values.push(updates.name);
      this.name = updates.name;
    }

    if (updates.avatar !== undefined) {
      fields.push(`avatar = $${paramIndex++}`);
      values.push(updates.avatar);
      this.avatar = updates.avatar;
    }

    if (updates.schoolName !== undefined) {
      fields.push(`school_name = $${paramIndex++}`);
      values.push(updates.schoolName);
      this.schoolName = updates.schoolName;
    }

    if (updates.preferences) {
      fields.push(`preferences = $${paramIndex++}`);
      values.push(JSON.stringify(updates.preferences));
      this.preferences = { ...this.preferences, ...updates.preferences };
    }

    if (fields.length === 0) return;

    fields.push(`updated_at = $${paramIndex++}`);
    values.push(new Date());
    this.updatedAt = new Date();

    const query = `
      UPDATE users 
      SET ${fields.join(', ')}
      WHERE id = $${paramIndex}
    `;
    values.push(this.id);

    await db.query(query, values);
  }

  // 更新密码
  async updatePassword(newPassword: string, db: DatabasePool): Promise<void> {
    await this.setPassword(newPassword);
    this.updatedAt = new Date();

    const query = 'UPDATE users SET password_hash = $1, updated_at = $2 WHERE id = $3';
    await db.query(query, [this.passwordHash, this.updatedAt, this.id]);
  }

  // 软删除用户
  async deactivate(db: DatabasePool): Promise<void> {
    this.isActive = false;
    this.updatedAt = new Date();

    const query = 'UPDATE users SET is_active = false, updated_at = $1 WHERE id = $2';
    await db.query(query, [this.updatedAt, this.id]);
  }

  // 获取用户统计信息
  async getStats(db: DatabasePool): Promise<{
    totalUsage: number;
    timeSaved: number;
    createdTools: number;
    createdTemplates: number;
    avgRating: number;
  }> {
    const query = `
      SELECT 
        COALESCE(ul.usage_count, 0) as total_usage,
        COALESCE(ul.time_saved, 0) as time_saved,
        COALESCE(t.tool_count, 0) as created_tools,
        COALESCE(tp.template_count, 0) as created_templates,
        COALESCE(r.avg_rating, 0) as avg_rating
      FROM (
        SELECT 
          COUNT(*) as usage_count,
          SUM(COALESCE(time_saved, 0)) as time_saved
        FROM usage_logs 
        WHERE user_id = $1
      ) ul
      CROSS JOIN (
        SELECT COUNT(*) as tool_count
        FROM tools 
        WHERE creator_id = $1 AND is_active = true
      ) t
      CROSS JOIN (
        SELECT COUNT(*) as template_count
        FROM templates 
        WHERE creator_id = $1 AND is_active = true
      ) tp
      CROSS JOIN (
        SELECT AVG(rating) as avg_rating
        FROM ratings 
        WHERE user_id = $1
      ) r
    `;

    const result = await db.query(query, [this.id]);
    return {
      totalUsage: parseInt(result.rows[0].total_usage || 0),
      timeSaved: parseInt(result.rows[0].time_saved || 0),
      createdTools: parseInt(result.rows[0].created_tools || 0),
      createdTemplates: parseInt(result.rows[0].created_templates || 0),
      avgRating: parseFloat(result.rows[0].avg_rating || 0)
    };
  }

  // 从数据库记录创建User实例
  static fromDatabase(row: any): User {
    const user = new User({
      id: row.id,
      email: row.email,
      name: row.name,
      avatar: row.avatar,
      role: row.role as UserRole,
      schoolId: row.school_id,
      schoolName: row.school_name,
      isActive: row.is_active,
      lastLoginAt: row.last_login_at,
      preferences: typeof row.preferences === 'string' 
        ? JSON.parse(row.preferences) 
        : row.preferences,
      createdAt: row.created_at,
      updatedAt: row.updated_at
    });
    
    // 设置密码哈希但不暴露
    (user as any).passwordHash = row.password_hash;
    return user;
  }
}