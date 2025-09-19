// 数据库相关类型定义
export interface DatabaseConfig {
  host: string;
  port: number;
  database: string;
  username: string;
  password: string;
  ssl: boolean;
  maxConnections: number;
  idleTimeoutMillis: number;
  connectionTimeoutMillis: number;
}

export interface RedisConfig {
  host: string;
  port: number;
  password?: string;
  db: number;
  keyPrefix: string;
  maxRetriesPerRequest: number;
}

// 数据库模型基类
export interface DatabaseModel {
  id: string;
  created_at: Date;
  updated_at: Date;
}

// 用户表模型
export interface UserModel extends DatabaseModel {
  email: string;
  password_hash: string;
  name: string;
  avatar?: string;
  role: string;
  school_id?: string;
  school_name?: string;
  is_active: boolean;
  last_login_at?: Date;
  preferences: object;
  email_verified_at?: Date;
  reset_token?: string;
  reset_token_expires?: Date;
}

// 工具表模型
export interface ToolModel extends DatabaseModel {
  name: string;
  description: string;
  category: string;
  icon?: string;
  prompt_template: string;
  input_schema: object;
  output_format: string;
  creator_id: string;
  is_public: boolean;
  usage_count: number;
  avg_rating: number;
  time_saved: number;
  tags: string[];
  is_official: boolean;
  version: number;
  is_active: boolean;
}

// 模板表模型
export interface TemplateModel extends DatabaseModel {
  tool_id: string;
  name: string;
  description?: string;
  content: string;
  variables: object;
  creator_id: string;
  is_public: boolean;
  usage_count: number;
  category: string;
  tags: string[];
  version: number;
  is_active: boolean;
}

// 使用记录表模型
export interface UsageLogModel extends DatabaseModel {
  user_id: string;
  tool_id: string;
  input_data: object;
  output_data: string;
  time_saved?: number;
  feedback_score?: number;
  feedback_comment?: string;
  session_id?: string;
  ip_address?: string;
  user_agent?: string;
}

// 学校表模型
export interface SchoolModel extends DatabaseModel {
  name: string;
  address: string;
  contact_email: string;
  contact_phone?: string;
  admin_user_id: string;
  is_active: boolean;
  settings: object;
  subscription_plan?: string;
  subscription_expires?: Date;
}

// 收藏表模型
export interface FavoriteModel extends DatabaseModel {
  user_id: string;
  resource_id: string;
  resource_type: 'tool' | 'template';
}

// 评分表模型
export interface RatingModel extends DatabaseModel {
  user_id: string;
  resource_id: string;
  resource_type: 'tool' | 'template';
  rating: number;
  comment?: string;
}

// 标签表模型
export interface TagModel extends DatabaseModel {
  name: string;
  category?: string;
  usage_count: number;
  is_system: boolean;
}

// 用户统计表模型
export interface UserStatsModel extends DatabaseModel {
  user_id: string;
  date: Date;
  tools_used: number;
  time_saved: number;
  templates_created: number;
  templates_used: number;
  avg_rating_given: number;
  login_streak: number;
}

// 工具统计表模型
export interface ToolStatsModel extends DatabaseModel {
  tool_id: string;
  date: Date;
  usage_count: number;
  unique_users: number;
  avg_rating: number;
  total_time_saved: number;
  avg_completion_time: number;
}

// 系统事件表模型
export interface SystemEventModel extends DatabaseModel {
  event_type: string;
  user_id?: string;
  resource_id?: string;
  resource_type?: string;
  data?: object;
  ip_address?: string;
  user_agent?: string;
}

// 查询构建器接口
export interface QueryBuilder {
  select(fields: string | string[]): QueryBuilder;
  where(field: string, operator: string, value: any): QueryBuilder;
  whereIn(field: string, values: any[]): QueryBuilder;
  whereBetween(field: string, start: any, end: any): QueryBuilder;
  orderBy(field: string, direction: 'ASC' | 'DESC'): QueryBuilder;
  limit(count: number): QueryBuilder;
  offset(count: number): QueryBuilder;
  join(table: string, on: string): QueryBuilder;
  leftJoin(table: string, on: string): QueryBuilder;
  groupBy(fields: string | string[]): QueryBuilder;
  having(field: string, operator: string, value: any): QueryBuilder;
  build(): { query: string; params: any[] };
}

// 事务接口
export interface Transaction {
  query(sql: string, params?: any[]): Promise<any>;
  commit(): Promise<void>;
  rollback(): Promise<void>;
}

// 数据库连接池接口
export interface DatabasePool {
  query(sql: string, params?: any[]): Promise<any>;
  transaction<T>(callback: (trx: Transaction) => Promise<T>): Promise<T>;
  end(): Promise<void>;
}

// 迁移文件接口
export interface Migration {
  version: string;
  up(db: DatabasePool): Promise<void>;
  down(db: DatabasePool): Promise<void>;
}