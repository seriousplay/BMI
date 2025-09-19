import dotenv from 'dotenv';
import path from 'path';

// 加载环境变量
dotenv.config({ path: path.join(__dirname, '../../.env') });

// 环境变量接口
interface Config {
  // 应用配置
  NODE_ENV: string;
  PORT: number;
  API_VERSION: string;
  
  // 数据库配置
  DB_HOST: string;
  DB_PORT: number;
  DB_NAME: string;
  DB_USER: string;
  DB_PASSWORD: string;
  DB_SSL: boolean;
  DB_MAX_CONNECTIONS: number;
  
  // Redis配置
  REDIS_HOST: string;
  REDIS_PORT: number;
  REDIS_PASSWORD?: string;
  REDIS_DB: number;
  REDIS_KEY_PREFIX: string;
  
  // JWT配置
  JWT_SECRET: string;
  JWT_EXPIRES_IN: string;
  JWT_REFRESH_SECRET: string;
  JWT_REFRESH_EXPIRES_IN: string;
  
  // AI服务配置
  OPENAI_API_KEY: string;
  OPENAI_BASE_URL?: string;
  OPENAI_MODEL: string;
  OPENAI_MAX_TOKENS: number;
  OPENAI_TEMPERATURE: number;
  
  // 邮件服务配置
  SMTP_HOST: string;
  SMTP_PORT: number;
  SMTP_SECURE: boolean;
  SMTP_USER: string;
  SMTP_PASSWORD: string;
  FROM_EMAIL: string;
  
  // 文件上传配置
  UPLOAD_MAX_SIZE: number;
  UPLOAD_ALLOWED_TYPES: string[];
  UPLOAD_PATH: string;
  
  // 限流配置
  RATE_LIMIT_WINDOW: number;
  RATE_LIMIT_MAX_REQUESTS: number;
  
  // 安全配置
  BCRYPT_ROUNDS: number;
  SESSION_SECRET: string;
  CORS_ORIGINS: string[];
  
  // 日志配置
  LOG_LEVEL: string;
  LOG_FORMAT: string;
  LOG_FILE_PATH: string;
  
  // 监控配置
  ENABLE_METRICS: boolean;
  HEALTH_CHECK_ENDPOINT: string;
}

// 获取环境变量的辅助函数
function getEnvVar(name: string, defaultValue?: string): string {
  const value = process.env[name];
  if (!value && defaultValue === undefined) {
    throw new Error(`Environment variable ${name} is required`);
  }
  return value || defaultValue!;
}

function getEnvVarAsNumber(name: string, defaultValue?: number): number {
  const value = process.env[name];
  if (!value && defaultValue === undefined) {
    throw new Error(`Environment variable ${name} is required`);
  }
  return value ? parseInt(value, 10) : defaultValue!;
}

function getEnvVarAsBoolean(name: string, defaultValue?: boolean): boolean {
  const value = process.env[name];
  if (!value && defaultValue === undefined) {
    throw new Error(`Environment variable ${name} is required`);
  }
  return value ? value.toLowerCase() === 'true' : defaultValue!;
}

function getEnvVarAsArray(name: string, defaultValue: string[] = []): string[] {
  const value = process.env[name];
  if (!value) return defaultValue;
  return value.split(',').map(item => item.trim());
}

// 配置对象
export const config: Config = {
  // 应用配置
  NODE_ENV: getEnvVar('NODE_ENV', 'development'),
  PORT: getEnvVarAsNumber('PORT', 3000),
  API_VERSION: getEnvVar('API_VERSION', 'v1'),
  
  // 数据库配置
  DB_HOST: getEnvVar('DB_HOST', 'localhost'),
  DB_PORT: getEnvVarAsNumber('DB_PORT', 5432),
  DB_NAME: getEnvVar('DB_NAME', 'eduai'),
  DB_USER: getEnvVar('DB_USER', 'postgres'),
  DB_PASSWORD: getEnvVar('DB_PASSWORD'),
  DB_SSL: getEnvVarAsBoolean('DB_SSL', false),
  DB_MAX_CONNECTIONS: getEnvVarAsNumber('DB_MAX_CONNECTIONS', 20),
  
  // Redis配置
  REDIS_HOST: getEnvVar('REDIS_HOST', 'localhost'),
  REDIS_PORT: getEnvVarAsNumber('REDIS_PORT', 6379),
  REDIS_PASSWORD: process.env.REDIS_PASSWORD,
  REDIS_DB: getEnvVarAsNumber('REDIS_DB', 0),
  REDIS_KEY_PREFIX: getEnvVar('REDIS_KEY_PREFIX', 'eduai:'),
  
  // JWT配置
  JWT_SECRET: getEnvVar('JWT_SECRET'),
  JWT_EXPIRES_IN: getEnvVar('JWT_EXPIRES_IN', '24h'),
  JWT_REFRESH_SECRET: getEnvVar('JWT_REFRESH_SECRET'),
  JWT_REFRESH_EXPIRES_IN: getEnvVar('JWT_REFRESH_EXPIRES_IN', '7d'),
  
  // AI服务配置
  OPENAI_API_KEY: getEnvVar('OPENAI_API_KEY'),
  OPENAI_BASE_URL: process.env.OPENAI_BASE_URL,
  OPENAI_MODEL: getEnvVar('OPENAI_MODEL', 'gpt-3.5-turbo'),
  OPENAI_MAX_TOKENS: getEnvVarAsNumber('OPENAI_MAX_TOKENS', 2000),
  OPENAI_TEMPERATURE: getEnvVarAsNumber('OPENAI_TEMPERATURE', 0.7),
  
  // 邮件服务配置
  SMTP_HOST: getEnvVar('SMTP_HOST'),
  SMTP_PORT: getEnvVarAsNumber('SMTP_PORT', 587),
  SMTP_SECURE: getEnvVarAsBoolean('SMTP_SECURE', false),
  SMTP_USER: getEnvVar('SMTP_USER'),
  SMTP_PASSWORD: getEnvVar('SMTP_PASSWORD'),
  FROM_EMAIL: getEnvVar('FROM_EMAIL'),
  
  // 文件上传配置
  UPLOAD_MAX_SIZE: getEnvVarAsNumber('UPLOAD_MAX_SIZE', 10 * 1024 * 1024), // 10MB
  UPLOAD_ALLOWED_TYPES: getEnvVarAsArray('UPLOAD_ALLOWED_TYPES', [
    'image/jpeg', 'image/png', 'image/gif', 'image/webp',
    'application/pdf', 'text/plain', 'application/json'
  ]),
  UPLOAD_PATH: getEnvVar('UPLOAD_PATH', './uploads'),
  
  // 限流配置
  RATE_LIMIT_WINDOW: getEnvVarAsNumber('RATE_LIMIT_WINDOW', 15 * 60 * 1000), // 15分钟
  RATE_LIMIT_MAX_REQUESTS: getEnvVarAsNumber('RATE_LIMIT_MAX_REQUESTS', 100),
  
  // 安全配置
  BCRYPT_ROUNDS: getEnvVarAsNumber('BCRYPT_ROUNDS', 12),
  SESSION_SECRET: getEnvVar('SESSION_SECRET'),
  CORS_ORIGINS: getEnvVarAsArray('CORS_ORIGINS', ['http://localhost:3000', 'http://localhost:5173']),
  
  // 日志配置
  LOG_LEVEL: getEnvVar('LOG_LEVEL', 'info'),
  LOG_FORMAT: getEnvVar('LOG_FORMAT', 'combined'),
  LOG_FILE_PATH: getEnvVar('LOG_FILE_PATH', './logs'),
  
  // 监控配置
  ENABLE_METRICS: getEnvVarAsBoolean('ENABLE_METRICS', true),
  HEALTH_CHECK_ENDPOINT: getEnvVar('HEALTH_CHECK_ENDPOINT', '/health')
};

// 环境检查
export function validateConfig(): void {
  const requiredVars = [
    'JWT_SECRET',
    'JWT_REFRESH_SECRET',
    'DB_PASSWORD',
    'OPENAI_API_KEY',
    'SMTP_HOST',
    'SMTP_USER',
    'SMTP_PASSWORD',
    'FROM_EMAIL',
    'SESSION_SECRET'
  ];

  const missingVars = requiredVars.filter(varName => !process.env[varName]);
  
  if (missingVars.length > 0) {
    throw new Error(
      `Missing required environment variables: ${missingVars.join(', ')}\n` +
      'Please check your .env file and ensure all required variables are set.'
    );
  }

  // 验证端口号
  if (config.PORT < 1 || config.PORT > 65535) {
    throw new Error('PORT must be between 1 and 65535');
  }

  // 验证数据库配置
  if (config.DB_PORT < 1 || config.DB_PORT > 65535) {
    throw new Error('DB_PORT must be between 1 and 65535');
  }

  // 验证Redis配置
  if (config.REDIS_PORT < 1 || config.REDIS_PORT > 65535) {
    throw new Error('REDIS_PORT must be between 1 and 65535');
  }

  if (config.REDIS_DB < 0 || config.REDIS_DB > 15) {
    throw new Error('REDIS_DB must be between 0 and 15');
  }

  // 验证AI服务配置
  if (config.OPENAI_MAX_TOKENS < 1 || config.OPENAI_MAX_TOKENS > 4000) {
    throw new Error('OPENAI_MAX_TOKENS must be between 1 and 4000');
  }

  if (config.OPENAI_TEMPERATURE < 0 || config.OPENAI_TEMPERATURE > 2) {
    throw new Error('OPENAI_TEMPERATURE must be between 0 and 2');
  }

  // 验证上传配置
  if (config.UPLOAD_MAX_SIZE < 1024) { // 最小1KB
    throw new Error('UPLOAD_MAX_SIZE must be at least 1024 bytes');
  }

  // 验证限流配置
  if (config.RATE_LIMIT_WINDOW < 1000) { // 最小1秒
    throw new Error('RATE_LIMIT_WINDOW must be at least 1000ms');
  }

  if (config.RATE_LIMIT_MAX_REQUESTS < 1) {
    throw new Error('RATE_LIMIT_MAX_REQUESTS must be at least 1');
  }

  // 验证bcrypt rounds
  if (config.BCRYPT_ROUNDS < 4 || config.BCRYPT_ROUNDS > 31) {
    throw new Error('BCRYPT_ROUNDS must be between 4 and 31');
  }
}

// 获取数据库URL
export function getDatabaseUrl(): string {
  const sslParam = config.DB_SSL ? '?ssl=true' : '';
  return `postgresql://${config.DB_USER}:${config.DB_PASSWORD}@${config.DB_HOST}:${config.DB_PORT}/${config.DB_NAME}${sslParam}`;
}

// 获取Redis URL
export function getRedisUrl(): string {
  const auth = config.REDIS_PASSWORD ? `:${config.REDIS_PASSWORD}@` : '';
  return `redis://${auth}${config.REDIS_HOST}:${config.REDIS_PORT}/${config.REDIS_DB}`;
}

// 检查是否为生产环境
export const isProduction = () => config.NODE_ENV === 'production';

// 检查是否为开发环境
export const isDevelopment = () => config.NODE_ENV === 'development';

// 检查是否为测试环境
export const isTest = () => config.NODE_ENV === 'test';

// 导出配置
export default config;