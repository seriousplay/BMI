import { AppError, ErrorType } from './errorHandler';

interface RateLimitConfig {
  maxRequests: number;  // 时间窗口内最大请求数
  windowMs: number;     // 时间窗口（毫秒）
}

/**
 * Rate Limiter - 速率限制器
 * 防止API滥用和过度调用
 */
class RateLimiter {
  private requests: Map<string, number[]> = new Map();
  private config: RateLimitConfig;

  constructor(config: RateLimitConfig = { maxRequests: 10, windowMs: 60000 }) {
    this.config = config;
  }

  /**
   * 检查速率限制
   * @param userId 用户ID
   * @throws AppError 如果超过速率限制
   */
  async checkLimit(userId: string): Promise<void> {
    const now = Date.now();
    const userRequests = this.requests.get(userId) || [];

    // 清除过期的请求记录（超出时间窗口）
    const validRequests = userRequests.filter(
      timestamp => now - timestamp < this.config.windowMs
    );

    // 检查是否超过限制
    if (validRequests.length >= this.config.maxRequests) {
      const oldestRequest = Math.min(...validRequests);
      const resetTime = new Date(oldestRequest + this.config.windowMs);
      const resetIn = Math.ceil((resetTime.getTime() - now) / 1000);

      throw new AppError(
        ErrorType.NETWORK,
        `请求过于频繁，请在${resetIn}秒后重试`,
        'Rate limit exceeded',
        {
          userId,
          currentRequests: validRequests.length,
          limit: this.config.maxRequests,
          windowMs: this.config.windowMs,
          resetAt: resetTime.toISOString()
        }
      );
    }

    // 记录本次请求
    validRequests.push(now);
    this.requests.set(userId, validRequests);
  }

  /**
   * 重置某个用户的速率限制
   */
  reset(userId: string): void {
    this.requests.delete(userId);
  }

  /**
   * 清理所有过期的请求记录（内存管理）
   */
  cleanup(): void {
    const now = Date.now();
    for (const [userId, timestamps] of this.requests.entries()) {
      const validRequests = timestamps.filter(
        timestamp => now - timestamp < this.config.windowMs
      );

      if (validRequests.length === 0) {
        this.requests.delete(userId);
      } else {
        this.requests.set(userId, validRequests);
      }
    }
  }

  /**
   * 获取用户的当前请求统计
   */
  getStats(userId: string): {
    currentRequests: number;
    limit: number;
    remaining: number;
    resetAt: Date | null;
  } {
    const now = Date.now();
    const userRequests = this.requests.get(userId) || [];
    const validRequests = userRequests.filter(
      timestamp => now - timestamp < this.config.windowMs
    );

    const remaining = Math.max(0, this.config.maxRequests - validRequests.length);
    let resetAt: Date | null = null;

    if (validRequests.length > 0) {
      const oldestRequest = Math.min(...validRequests);
      resetAt = new Date(oldestRequest + this.config.windowMs);
    }

    return {
      currentRequests: validRequests.length,
      limit: this.config.maxRequests,
      remaining,
      resetAt
    };
  }
}

// ============================================
// 预定义的Rate Limiters
// ============================================

/**
 * AI调用速率限制：每分钟10次
 * （防止API配额被快速消耗）
 */
export const aiRateLimiter = new RateLimiter({
  maxRequests: 10,
  windowMs: 60 * 1000  // 1分钟
});

/**
 * 数据库查询速率限制：每分钟50次
 * （防止数据库过载）
 */
export const dbRateLimiter = new RateLimiter({
  maxRequests: 50,
  windowMs: 60 * 1000  // 1分钟
});

/**
 * 占卜操作速率限制：每10分钟5次
 * （占卜是重量级操作，需要严格限制）
 */
export const divinationRateLimiter = new RateLimiter({
  maxRequests: 5,
  windowMs: 10 * 60 * 1000  // 10分钟
});

// 定期清理过期记录（每5分钟）
setInterval(() => {
  aiRateLimiter.cleanup();
  dbRateLimiter.cleanup();
  divinationRateLimiter.cleanup();
}, 5 * 60 * 1000);

// 导出RateLimiter类，允许创建自定义限制器
export { RateLimiter };
