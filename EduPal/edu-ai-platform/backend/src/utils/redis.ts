import Redis from 'ioredis';
import { config, getRedisUrl } from '@/config/env';
import { logger } from './logger';

// Redis客户端配置
const redisConfig = {
  host: config.REDIS_HOST,
  port: config.REDIS_PORT,
  password: config.REDIS_PASSWORD,
  db: config.REDIS_DB,
  keyPrefix: config.REDIS_KEY_PREFIX,
  maxRetriesPerRequest: 3,
  retryDelayOnFailover: 100,
  enableReadyCheck: true,
  lazyConnect: true,
  
  // 连接超时
  connectTimeout: 10000,
  commandTimeout: 5000,
  
  // 重连策略
  retryStrategy: (times: number) => {
    const delay = Math.min(times * 50, 2000);
    logger.warn(`Redis retrying connection, attempt ${times}, delay: ${delay}ms`);
    return delay;
  }
};

// 创建Redis客户端
export const redisClient = new Redis(redisConfig);

// 事件处理
redisClient.on('connect', () => {
  logger.info('Redis client connected');
});

redisClient.on('ready', () => {
  logger.info('Redis client ready');
});

redisClient.on('error', (error: Error) => {
  logger.error('Redis client error:', error);
});

redisClient.on('close', () => {
  logger.warn('Redis client connection closed');
});

redisClient.on('reconnecting', (ms: number) => {
  logger.info(`Redis client reconnecting in ${ms}ms`);
});

// Redis操作封装类
export class RedisService {
  private client: Redis;

  constructor(client: Redis) {
    this.client = client;
  }

  // 基本操作
  async get(key: string): Promise<string | null> {
    try {
      return await this.client.get(key);
    } catch (error) {
      logger.error(`Redis GET error for key ${key}:`, error);
      throw error;
    }
  }

  async set(key: string, value: string, ttl?: number): Promise<void> {
    try {
      if (ttl) {
        await this.client.setex(key, ttl, value);
      } else {
        await this.client.set(key, value);
      }
    } catch (error) {
      logger.error(`Redis SET error for key ${key}:`, error);
      throw error;
    }
  }

  async del(key: string): Promise<number> {
    try {
      return await this.client.del(key);
    } catch (error) {
      logger.error(`Redis DEL error for key ${key}:`, error);
      throw error;
    }
  }

  async exists(key: string): Promise<boolean> {
    try {
      const result = await this.client.exists(key);
      return result === 1;
    } catch (error) {
      logger.error(`Redis EXISTS error for key ${key}:`, error);
      throw error;
    }
  }

  async expire(key: string, ttl: number): Promise<boolean> {
    try {
      const result = await this.client.expire(key, ttl);
      return result === 1;
    } catch (error) {
      logger.error(`Redis EXPIRE error for key ${key}:`, error);
      throw error;
    }
  }

  async ttl(key: string): Promise<number> {
    try {
      return await this.client.ttl(key);
    } catch (error) {
      logger.error(`Redis TTL error for key ${key}:`, error);
      throw error;
    }
  }

  // JSON操作
  async getJSON<T>(key: string): Promise<T | null> {
    try {
      const value = await this.client.get(key);
      return value ? JSON.parse(value) : null;
    } catch (error) {
      logger.error(`Redis JSON GET error for key ${key}:`, error);
      throw error;
    }
  }

  async setJSON(key: string, value: any, ttl?: number): Promise<void> {
    try {
      const jsonValue = JSON.stringify(value);
      await this.set(key, jsonValue, ttl);
    } catch (error) {
      logger.error(`Redis JSON SET error for key ${key}:`, error);
      throw error;
    }
  }

  // 哈希操作
  async hget(key: string, field: string): Promise<string | null> {
    try {
      return await this.client.hget(key, field);
    } catch (error) {
      logger.error(`Redis HGET error for key ${key}, field ${field}:`, error);
      throw error;
    }
  }

  async hset(key: string, field: string, value: string): Promise<void> {
    try {
      await this.client.hset(key, field, value);
    } catch (error) {
      logger.error(`Redis HSET error for key ${key}, field ${field}:`, error);
      throw error;
    }
  }

  async hgetall(key: string): Promise<Record<string, string>> {
    try {
      return await this.client.hgetall(key);
    } catch (error) {
      logger.error(`Redis HGETALL error for key ${key}:`, error);
      throw error;
    }
  }

  async hdel(key: string, ...fields: string[]): Promise<number> {
    try {
      return await this.client.hdel(key, ...fields);
    } catch (error) {
      logger.error(`Redis HDEL error for key ${key}, fields ${fields.join(',')}:`, error);
      throw error;
    }
  }

  // 列表操作
  async lpush(key: string, ...values: string[]): Promise<number> {
    try {
      return await this.client.lpush(key, ...values);
    } catch (error) {
      logger.error(`Redis LPUSH error for key ${key}:`, error);
      throw error;
    }
  }

  async rpop(key: string): Promise<string | null> {
    try {
      return await this.client.rpop(key);
    } catch (error) {
      logger.error(`Redis RPOP error for key ${key}:`, error);
      throw error;
    }
  }

  async llen(key: string): Promise<number> {
    try {
      return await this.client.llen(key);
    } catch (error) {
      logger.error(`Redis LLEN error for key ${key}:`, error);
      throw error;
    }
  }

  async lrange(key: string, start: number, stop: number): Promise<string[]> {
    try {
      return await this.client.lrange(key, start, stop);
    } catch (error) {
      logger.error(`Redis LRANGE error for key ${key}:`, error);
      throw error;
    }
  }

  // 集合操作
  async sadd(key: string, ...members: string[]): Promise<number> {
    try {
      return await this.client.sadd(key, ...members);
    } catch (error) {
      logger.error(`Redis SADD error for key ${key}:`, error);
      throw error;
    }
  }

  async srem(key: string, ...members: string[]): Promise<number> {
    try {
      return await this.client.srem(key, ...members);
    } catch (error) {
      logger.error(`Redis SREM error for key ${key}:`, error);
      throw error;
    }
  }

  async smembers(key: string): Promise<string[]> {
    try {
      return await this.client.smembers(key);
    } catch (error) {
      logger.error(`Redis SMEMBERS error for key ${key}:`, error);
      throw error;
    }
  }

  async sismember(key: string, member: string): Promise<boolean> {
    try {
      const result = await this.client.sismember(key, member);
      return result === 1;
    } catch (error) {
      logger.error(`Redis SISMEMBER error for key ${key}, member ${member}:`, error);
      throw error;
    }
  }

  // 有序集合操作
  async zadd(key: string, score: number, member: string): Promise<number> {
    try {
      return await this.client.zadd(key, score, member);
    } catch (error) {
      logger.error(`Redis ZADD error for key ${key}:`, error);
      throw error;
    }
  }

  async zrem(key: string, ...members: string[]): Promise<number> {
    try {
      return await this.client.zrem(key, ...members);
    } catch (error) {
      logger.error(`Redis ZREM error for key ${key}:`, error);
      throw error;
    }
  }

  async zrange(key: string, start: number, stop: number, withScores = false): Promise<string[]> {
    try {
      if (withScores) {
        return await this.client.zrange(key, start, stop, 'WITHSCORES');
      } else {
        return await this.client.zrange(key, start, stop);
      }
    } catch (error) {
      logger.error(`Redis ZRANGE error for key ${key}:`, error);
      throw error;
    }
  }

  async zrevrange(key: string, start: number, stop: number, withScores = false): Promise<string[]> {
    try {
      if (withScores) {
        return await this.client.zrevrange(key, start, stop, 'WITHSCORES');
      } else {
        return await this.client.zrevrange(key, start, stop);
      }
    } catch (error) {
      logger.error(`Redis ZREVRANGE error for key ${key}:`, error);
      throw error;
    }
  }

  // 模式匹配删除
  async deletePattern(pattern: string): Promise<number> {
    try {
      const keys = await this.client.keys(pattern);
      if (keys.length === 0) return 0;
      
      return await this.client.del(...keys);
    } catch (error) {
      logger.error(`Redis DELETE PATTERN error for pattern ${pattern}:`, error);
      throw error;
    }
  }

  // 批量操作
  async mget(...keys: string[]): Promise<Array<string | null>> {
    try {
      return await this.client.mget(...keys);
    } catch (error) {
      logger.error(`Redis MGET error for keys ${keys.join(',')}:`, error);
      throw error;
    }
  }

  async mset(keyValuePairs: Record<string, string>): Promise<void> {
    try {
      const args: string[] = [];
      Object.entries(keyValuePairs).forEach(([key, value]) => {
        args.push(key, value);
      });
      await this.client.mset(...args);
    } catch (error) {
      logger.error('Redis MSET error:', error);
      throw error;
    }
  }

  // 事务操作
  async pipeline(commands: Array<{ command: string; args: any[] }>): Promise<any[]> {
    try {
      const pipe = this.client.pipeline();
      commands.forEach(({ command, args }) => {
        (pipe as any)[command](...args);
      });
      const results = await pipe.exec();
      return results?.map(([error, result]) => {
        if (error) throw error;
        return result;
      }) || [];
    } catch (error) {
      logger.error('Redis PIPELINE error:', error);
      throw error;
    }
  }

  // 发布/订阅
  async publish(channel: string, message: string): Promise<number> {
    try {
      return await this.client.publish(channel, message);
    } catch (error) {
      logger.error(`Redis PUBLISH error for channel ${channel}:`, error);
      throw error;
    }
  }

  // 健康检查
  async ping(): Promise<string> {
    try {
      return await this.client.ping();
    } catch (error) {
      logger.error('Redis PING error:', error);
      throw error;
    }
  }

  // 获取信息
  async info(section?: string): Promise<string> {
    try {
      return await this.client.info(section);
    } catch (error) {
      logger.error('Redis INFO error:', error);
      throw error;
    }
  }

  // 获取数据库大小
  async dbsize(): Promise<number> {
    try {
      return await this.client.dbsize();
    } catch (error) {
      logger.error('Redis DBSIZE error:', error);
      throw error;
    }
  }
}

// 创建Redis服务实例
export const redisService = new RedisService(redisClient);

// 缓存键生成器
export class CacheKeys {
  private static prefix = config.REDIS_KEY_PREFIX;

  static user(userId: string): string {
    return `${this.prefix}user:${userId}`;
  }

  static userSession(sessionId: string): string {
    return `${this.prefix}session:${sessionId}`;
  }

  static userTools(userId: string): string {
    return `${this.prefix}user:${userId}:tools`;
  }

  static userTemplates(userId: string): string {
    return `${this.prefix}user:${userId}:templates`;
  }

  static tool(toolId: string): string {
    return `${this.prefix}tool:${toolId}`;
  }

  static toolStats(toolId: string): string {
    return `${this.prefix}tool:${toolId}:stats`;
  }

  static template(templateId: string): string {
    return `${this.prefix}template:${templateId}`;
  }

  static popularTools(): string {
    return `${this.prefix}popular:tools`;
  }

  static popularTemplates(): string {
    return `${this.prefix}popular:templates`;
  }

  static rateLimit(ip: string): string {
    return `${this.prefix}ratelimit:${ip}`;
  }

  static passwordReset(token: string): string {
    return `${this.prefix}reset:${token}`;
  }

  static emailVerification(token: string): string {
    return `${this.prefix}verify:${token}`;
  }

  static searchCache(query: string): string {
    return `${this.prefix}search:${Buffer.from(query).toString('base64')}`;
  }

  static aiCache(promptHash: string): string {
    return `${this.prefix}ai:${promptHash}`;
  }
}

export default redisService;