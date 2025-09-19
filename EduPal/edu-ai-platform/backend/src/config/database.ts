import { Pool, PoolClient, PoolConfig } from 'pg';
import { DatabasePool, Transaction } from '@/types/database';
import { config, getDatabaseUrl } from './env';
import winston from 'winston';

// 创建日志器
const logger = winston.createLogger({
  level: config.LOG_LEVEL,
  format: winston.format.json(),
  transports: [
    new winston.transports.Console(),
    new winston.transports.File({ filename: `${config.LOG_FILE_PATH}/database.log` })
  ]
});

// 数据库连接池配置
const poolConfig: PoolConfig = {
  connectionString: getDatabaseUrl(),
  max: config.DB_MAX_CONNECTIONS,
  idleTimeoutMillis: 30000,
  connectionTimeoutMillis: 2000,
  ssl: config.DB_SSL ? { rejectUnauthorized: false } : false
};

// 创建连接池
class DatabaseManager implements DatabasePool {
  private pool: Pool;
  private isConnected = false;

  constructor() {
    this.pool = new Pool(poolConfig);
    this.setupEventHandlers();
  }

  // 设置事件处理器
  private setupEventHandlers(): void {
    this.pool.on('connect', () => {
      logger.info('New database client connected');
      this.isConnected = true;
    });

    this.pool.on('error', (error: Error) => {
      logger.error('Database pool error:', error);
      this.isConnected = false;
    });

    this.pool.on('remove', () => {
      logger.info('Database client removed from pool');
    });
  }

  // 执行查询
  async query(sql: string, params: any[] = []): Promise<any> {
    const start = Date.now();
    let client: PoolClient | undefined;

    try {
      client = await this.pool.connect();
      const result = await client.query(sql, params);
      
      const duration = Date.now() - start;
      logger.debug('Query executed', {
        sql: sql.substring(0, 100) + (sql.length > 100 ? '...' : ''),
        duration,
        rowCount: result.rowCount
      });

      return result;
    } catch (error) {
      const duration = Date.now() - start;
      logger.error('Query execution error', {
        sql: sql.substring(0, 100) + (sql.length > 100 ? '...' : ''),
        duration,
        error: (error as Error).message
      });
      throw error;
    } finally {
      if (client) {
        client.release();
      }
    }
  }

  // 执行事务
  async transaction<T>(callback: (trx: Transaction) => Promise<T>): Promise<T> {
    const client = await this.pool.connect();
    let result: T;

    try {
      await client.query('BEGIN');
      logger.debug('Transaction started');

      const transaction: Transaction = {
        query: async (sql: string, params: any[] = []) => {
          const start = Date.now();
          try {
            const queryResult = await client.query(sql, params);
            const duration = Date.now() - start;
            
            logger.debug('Transaction query executed', {
              sql: sql.substring(0, 100) + (sql.length > 100 ? '...' : ''),
              duration,
              rowCount: queryResult.rowCount
            });

            return queryResult;
          } catch (error) {
            const duration = Date.now() - start;
            logger.error('Transaction query error', {
              sql: sql.substring(0, 100) + (sql.length > 100 ? '...' : ''),
              duration,
              error: (error as Error).message
            });
            throw error;
          }
        },

        commit: async () => {
          await client.query('COMMIT');
          logger.debug('Transaction committed');
        },

        rollback: async () => {
          await client.query('ROLLBACK');
          logger.debug('Transaction rolled back');
        }
      };

      result = await callback(transaction);
      await transaction.commit();

    } catch (error) {
      await client.query('ROLLBACK');
      logger.error('Transaction error, rolled back', {
        error: (error as Error).message
      });
      throw error;
    } finally {
      client.release();
    }

    return result;
  }

  // 健康检查
  async healthCheck(): Promise<{ status: 'up' | 'down'; details: any }> {
    try {
      const start = Date.now();
      await this.query('SELECT 1');
      const duration = Date.now() - start;

      return {
        status: 'up',
        details: {
          responseTime: duration,
          totalConnections: this.pool.totalCount,
          idleConnections: this.pool.idleCount,
          waitingConnections: this.pool.waitingCount,
          isConnected: this.isConnected
        }
      };
    } catch (error) {
      return {
        status: 'down',
        details: {
          error: (error as Error).message,
          isConnected: this.isConnected
        }
      };
    }
  }

  // 获取连接池状态
  getPoolStatus() {
    return {
      totalConnections: this.pool.totalCount,
      idleConnections: this.pool.idleCount,
      waitingConnections: this.pool.waitingCount,
      isConnected: this.isConnected
    };
  }

  // 关闭连接池
  async end(): Promise<void> {
    try {
      await this.pool.end();
      this.isConnected = false;
      logger.info('Database pool closed');
    } catch (error) {
      logger.error('Error closing database pool:', error);
      throw error;
    }
  }
}

// 创建全局数据库实例
const db = new DatabaseManager();

// 初始化数据库连接
export async function initializeDatabase(): Promise<void> {
  try {
    await db.query('SELECT 1');
    logger.info('Database connection established successfully');
  } catch (error) {
    logger.error('Failed to establish database connection:', error);
    throw error;
  }
}

// 数据库迁移函数
export async function runMigrations(): Promise<void> {
  logger.info('Starting database migrations...');

  try {
    // 创建迁移记录表
    await db.query(`
      CREATE TABLE IF NOT EXISTS migrations (
        id SERIAL PRIMARY KEY,
        version VARCHAR(255) UNIQUE NOT NULL,
        applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
      )
    `);

    // 获取已应用的迁移
    const appliedMigrations = await db.query(
      'SELECT version FROM migrations ORDER BY applied_at'
    );
    const appliedVersions = appliedMigrations.rows.map((row: any) => row.version);

    // 定义迁移列表
    const migrations = [
      {
        version: '001_initial_schema',
        up: async () => {
          await createInitialSchema(db);
        }
      },
      {
        version: '002_add_indexes',
        up: async () => {
          await addIndexes(db);
        }
      },
      {
        version: '003_add_constraints',
        up: async () => {
          await addConstraints(db);
        }
      }
    ];

    // 执行未应用的迁移
    for (const migration of migrations) {
      if (!appliedVersions.includes(migration.version)) {
        logger.info(`Applying migration: ${migration.version}`);
        
        await db.transaction(async (trx) => {
          await migration.up();
          await trx.query(
            'INSERT INTO migrations (version) VALUES ($1)',
            [migration.version]
          );
        });

        logger.info(`Migration ${migration.version} applied successfully`);
      } else {
        logger.debug(`Migration ${migration.version} already applied`);
      }
    }

    logger.info('Database migrations completed successfully');
  } catch (error) {
    logger.error('Database migration failed:', error);
    throw error;
  }
}

// 创建初始数据库架构
async function createInitialSchema(db: DatabasePool): Promise<void> {
  // 创建用户表
  await db.query(`
    CREATE TABLE IF NOT EXISTS users (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      email VARCHAR(255) UNIQUE NOT NULL,
      password_hash VARCHAR(255) NOT NULL,
      name VARCHAR(100) NOT NULL,
      avatar TEXT,
      role VARCHAR(20) NOT NULL CHECK (role IN ('teacher', 'principal', 'admin')),
      school_id UUID,
      school_name VARCHAR(255),
      is_active BOOLEAN DEFAULT true,
      last_login_at TIMESTAMP,
      preferences JSONB DEFAULT '{}',
      email_verified_at TIMESTAMP,
      reset_token VARCHAR(255),
      reset_token_expires TIMESTAMP,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
  `);

  // 创建学校表
  await db.query(`
    CREATE TABLE IF NOT EXISTS schools (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      name VARCHAR(255) NOT NULL,
      address TEXT,
      contact_email VARCHAR(255) NOT NULL,
      contact_phone VARCHAR(50),
      admin_user_id UUID REFERENCES users(id),
      is_active BOOLEAN DEFAULT true,
      settings JSONB DEFAULT '{}',
      subscription_plan VARCHAR(50),
      subscription_expires TIMESTAMP,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
  `);

  // 创建工具表
  await db.query(`
    CREATE TABLE IF NOT EXISTS tools (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      name VARCHAR(200) NOT NULL,
      description TEXT NOT NULL,
      category VARCHAR(100) NOT NULL,
      icon TEXT,
      prompt_template TEXT NOT NULL,
      input_schema JSONB NOT NULL DEFAULT '{"fields": []}',
      output_format VARCHAR(20) DEFAULT 'text' CHECK (output_format IN ('text', 'markdown', 'html', 'json')),
      creator_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      is_public BOOLEAN DEFAULT false,
      usage_count INTEGER DEFAULT 0,
      avg_rating DECIMAL(3,2) DEFAULT 0,
      time_saved INTEGER DEFAULT 0,
      tags JSONB DEFAULT '[]',
      is_official BOOLEAN DEFAULT false,
      version INTEGER DEFAULT 1,
      is_active BOOLEAN DEFAULT true,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
  `);

  // 创建模板表
  await db.query(`
    CREATE TABLE IF NOT EXISTS templates (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      tool_id UUID NOT NULL REFERENCES tools(id) ON DELETE CASCADE,
      name VARCHAR(200) NOT NULL,
      description TEXT,
      content TEXT NOT NULL,
      variables JSONB DEFAULT '{}',
      creator_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      is_public BOOLEAN DEFAULT false,
      usage_count INTEGER DEFAULT 0,
      category VARCHAR(100) NOT NULL,
      tags JSONB DEFAULT '[]',
      version INTEGER DEFAULT 1,
      is_active BOOLEAN DEFAULT true,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
  `);

  // 创建使用记录表
  await db.query(`
    CREATE TABLE IF NOT EXISTS usage_logs (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      tool_id UUID NOT NULL REFERENCES tools(id) ON DELETE CASCADE,
      input_data JSONB NOT NULL,
      output_data TEXT NOT NULL,
      time_saved INTEGER,
      feedback_score INTEGER CHECK (feedback_score >= 1 AND feedback_score <= 5),
      feedback_comment TEXT,
      session_id UUID,
      ip_address INET,
      user_agent TEXT,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
  `);

  // 创建收藏表
  await db.query(`
    CREATE TABLE IF NOT EXISTS favorites (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      resource_id UUID NOT NULL,
      resource_type VARCHAR(20) NOT NULL CHECK (resource_type IN ('tool', 'template')),
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      UNIQUE(user_id, resource_id, resource_type)
    )
  `);

  // 创建评分表
  await db.query(`
    CREATE TABLE IF NOT EXISTS ratings (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
      resource_id UUID NOT NULL,
      resource_type VARCHAR(20) NOT NULL CHECK (resource_type IN ('tool', 'template')),
      rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
      comment TEXT,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      UNIQUE(user_id, resource_id, resource_type)
    )
  `);

  // 创建标签表
  await db.query(`
    CREATE TABLE IF NOT EXISTS tags (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      name VARCHAR(100) UNIQUE NOT NULL,
      category VARCHAR(100),
      usage_count INTEGER DEFAULT 0,
      is_system BOOLEAN DEFAULT false,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
  `);

  // 创建系统事件表
  await db.query(`
    CREATE TABLE IF NOT EXISTS system_events (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      event_type VARCHAR(100) NOT NULL,
      user_id UUID REFERENCES users(id),
      resource_id UUID,
      resource_type VARCHAR(50),
      data JSONB,
      ip_address INET,
      user_agent TEXT,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
  `);
}

// 添加索引
async function addIndexes(db: DatabasePool): Promise<void> {
  const indexes = [
    // 用户表索引
    'CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)',
    'CREATE INDEX IF NOT EXISTS idx_users_school_id ON users(school_id)',
    'CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)',
    'CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active)',

    // 工具表索引
    'CREATE INDEX IF NOT EXISTS idx_tools_creator_id ON tools(creator_id)',
    'CREATE INDEX IF NOT EXISTS idx_tools_category ON tools(category)',
    'CREATE INDEX IF NOT EXISTS idx_tools_is_public ON tools(is_public)',
    'CREATE INDEX IF NOT EXISTS idx_tools_is_active ON tools(is_active)',
    'CREATE INDEX IF NOT EXISTS idx_tools_usage_count ON tools(usage_count DESC)',
    'CREATE INDEX IF NOT EXISTS idx_tools_avg_rating ON tools(avg_rating DESC)',
    'CREATE INDEX IF NOT EXISTS idx_tools_created_at ON tools(created_at DESC)',
    'CREATE INDEX IF NOT EXISTS idx_tools_tags ON tools USING GIN(tags)',

    // 模板表索引
    'CREATE INDEX IF NOT EXISTS idx_templates_tool_id ON templates(tool_id)',
    'CREATE INDEX IF NOT EXISTS idx_templates_creator_id ON templates(creator_id)',
    'CREATE INDEX IF NOT EXISTS idx_templates_category ON templates(category)',
    'CREATE INDEX IF NOT EXISTS idx_templates_is_public ON templates(is_public)',
    'CREATE INDEX IF NOT EXISTS idx_templates_is_active ON templates(is_active)',
    'CREATE INDEX IF NOT EXISTS idx_templates_usage_count ON templates(usage_count DESC)',
    'CREATE INDEX IF NOT EXISTS idx_templates_tags ON templates USING GIN(tags)',

    // 使用记录表索引
    'CREATE INDEX IF NOT EXISTS idx_usage_logs_user_id ON usage_logs(user_id)',
    'CREATE INDEX IF NOT EXISTS idx_usage_logs_tool_id ON usage_logs(tool_id)',
    'CREATE INDEX IF NOT EXISTS idx_usage_logs_created_at ON usage_logs(created_at DESC)',
    'CREATE INDEX IF NOT EXISTS idx_usage_logs_session_id ON usage_logs(session_id)',

    // 收藏表索引
    'CREATE INDEX IF NOT EXISTS idx_favorites_user_id ON favorites(user_id)',
    'CREATE INDEX IF NOT EXISTS idx_favorites_resource ON favorites(resource_id, resource_type)',

    // 评分表索引
    'CREATE INDEX IF NOT EXISTS idx_ratings_user_id ON ratings(user_id)',
    'CREATE INDEX IF NOT EXISTS idx_ratings_resource ON ratings(resource_id, resource_type)',

    // 系统事件表索引
    'CREATE INDEX IF NOT EXISTS idx_system_events_event_type ON system_events(event_type)',
    'CREATE INDEX IF NOT EXISTS idx_system_events_user_id ON system_events(user_id)',
    'CREATE INDEX IF NOT EXISTS idx_system_events_created_at ON system_events(created_at DESC)'
  ];

  for (const indexSQL of indexes) {
    await db.query(indexSQL);
  }
}

// 添加约束
async function addConstraints(db: DatabasePool): Promise<void> {
  // 添加外键约束（如果不存在）
  await db.query(`
    DO $$
    BEGIN
      IF NOT EXISTS (
        SELECT 1 FROM information_schema.table_constraints 
        WHERE constraint_name = 'fk_users_school_id'
      ) THEN
        ALTER TABLE users ADD CONSTRAINT fk_users_school_id 
        FOREIGN KEY (school_id) REFERENCES schools(id) ON DELETE SET NULL;
      END IF;
    END $$;
  `);

  // 添加更新时间戳触发器
  await db.query(`
    CREATE OR REPLACE FUNCTION update_updated_at_column()
    RETURNS TRIGGER AS $$
    BEGIN
      NEW.updated_at = CURRENT_TIMESTAMP;
      RETURN NEW;
    END;
    $$ language 'plpgsql';
  `);

  const tables = ['users', 'schools', 'tools', 'templates', 'usage_logs', 'favorites', 'ratings', 'tags'];
  for (const table of tables) {
    await db.query(`
      DROP TRIGGER IF EXISTS update_${table}_updated_at ON ${table};
      CREATE TRIGGER update_${table}_updated_at
        BEFORE UPDATE ON ${table}
        FOR EACH ROW
        EXECUTE FUNCTION update_updated_at_column();
    `);
  }
}

// 导出数据库实例
export default db;