import jwt from 'jsonwebtoken';
import bcrypt from 'bcryptjs';
import crypto from 'crypto';
import { config } from '@/config/env';
import { User } from '@/models/User';
import { JwtPayload, UserRole } from '@/types';
import { ApiError } from '@/utils/errors';
import { redisService, CacheKeys } from '@/utils/redis';
import { logger } from '@/utils/logger';
import db from '@/config/database';

// 认证服务类
export class AuthService {
  // 用户注册
  async register(userData: {
    email: string;
    password: string;
    name: string;
    role: UserRole;
    schoolName?: string;
    inviteCode?: string;
  }): Promise<{ user: User; token: string; refreshToken: string }> {
    try {
      // 检查邮箱是否已存在
      const existingUser = await User.findByEmail(userData.email, db);
      if (existingUser) {
        throw new ApiError(409, 'Email already registered');
      }

      // 验证邀请码（如果提供）
      if (userData.inviteCode) {
        const isValidInvite = await this.validateInviteCode(userData.inviteCode);
        if (!isValidInvite) {
          throw new ApiError(400, 'Invalid invite code');
        }
      }

      // 创建用户
      const user = await User.create({
        email: userData.email,
        password: userData.password,
        name: userData.name,
        role: userData.role,
        schoolName: userData.schoolName
      }, db);

      logger.info('User registered successfully', {
        userId: user.id,
        email: user.email,
        role: user.role
      });

      // 生成tokens
      const { token, refreshToken } = await this.generateTokens(user);

      // 清理敏感信息
      return { user, token, refreshToken };
    } catch (error) {
      logger.error('User registration failed:', error);
      throw error;
    }
  }

  // 用户登录
  async login(
    email: string,
    password: string,
    rememberMe = false
  ): Promise<{ user: User; token: string; refreshToken: string }> {
    try {
      // 查找用户
      const user = await User.findByEmail(email, db);
      if (!user) {
        throw new ApiError(401, 'Invalid email or password');
      }

      if (!user.isActive) {
        throw new ApiError(403, 'Account is deactivated');
      }

      // 验证密码
      const isValidPassword = await user.verifyPassword(password);
      if (!isValidPassword) {
        throw new ApiError(401, 'Invalid email or password');
      }

      // 更新最后登录时间
      user.updateLastLogin();
      await user.update({ lastLoginAt: user.lastLoginAt }, db);

      logger.info('User logged in successfully', {
        userId: user.id,
        email: user.email,
        rememberMe
      });

      // 生成tokens
      const { token, refreshToken } = await this.generateTokens(user, rememberMe);

      // 缓存用户信息
      await this.cacheUser(user);

      return { user, token, refreshToken };
    } catch (error) {
      logger.error('User login failed:', { email, error: (error as Error).message });
      throw error;
    }
  }

  // 刷新Token
  async refreshToken(refreshTokenString: string): Promise<{ token: string; refreshToken: string }> {
    try {
      // 验证刷新token
      const decoded = jwt.verify(refreshTokenString, config.JWT_REFRESH_SECRET) as JwtPayload;
      
      if (!decoded.userId) {
        throw new ApiError(401, 'Invalid refresh token');
      }

      // 检查token是否在黑名单中
      const isBlacklisted = await this.isTokenBlacklisted(refreshTokenString);
      if (isBlacklisted) {
        throw new ApiError(401, 'Token has been revoked');
      }

      // 获取用户
      const user = await User.findById(decoded.userId, db);
      if (!user || !user.isActive) {
        throw new ApiError(401, 'User not found or inactive');
      }

      // 将旧的刷新token加入黑名单
      await this.blacklistToken(refreshTokenString);

      // 生成新的tokens
      const tokens = await this.generateTokens(user);

      logger.info('Token refreshed successfully', { userId: user.id });

      return tokens;
    } catch (error) {
      if (error instanceof jwt.JsonWebTokenError) {
        throw new ApiError(401, 'Invalid refresh token');
      }
      throw error;
    }
  }

  // 用户登出
  async logout(
    userId: string,
    token: string,
    refreshToken?: string
  ): Promise<void> {
    try {
      // 将tokens加入黑名单
      await this.blacklistToken(token);
      if (refreshToken) {
        await this.blacklistToken(refreshToken);
      }

      // 清除用户缓存
      await this.clearUserCache(userId);

      logger.info('User logged out successfully', { userId });
    } catch (error) {
      logger.error('Logout failed:', error);
      throw error;
    }
  }

  // 发送密码重置邮件
  async requestPasswordReset(email: string): Promise<void> {
    try {
      const user = await User.findByEmail(email, db);
      if (!user) {
        // 为了安全，不透露邮箱是否存在
        logger.info('Password reset requested for non-existent email', { email });
        return;
      }

      // 生成重置token
      const resetToken = this.generateResetToken();
      const resetTokenExpires = new Date(Date.now() + 60 * 60 * 1000); // 1小时后过期

      // 缓存重置token (1小时)
      await redisService.setJSON(
        CacheKeys.passwordReset(resetToken),
        { userId: user.id, email: user.email },
        60 * 60
      );

      // TODO: 发送重置邮件
      // await emailService.sendPasswordResetEmail(user.email, resetToken);

      logger.info('Password reset requested', { userId: user.id, email });
    } catch (error) {
      logger.error('Password reset request failed:', error);
      throw error;
    }
  }

  // 重置密码
  async resetPassword(token: string, newPassword: string): Promise<void> {
    try {
      // 验证重置token
      const resetData = await redisService.getJSON<{ userId: string; email: string }>(
        CacheKeys.passwordReset(token)
      );

      if (!resetData) {
        throw new ApiError(400, 'Invalid or expired reset token');
      }

      // 获取用户
      const user = await User.findById(resetData.userId, db);
      if (!user) {
        throw new ApiError(404, 'User not found');
      }

      // 更新密码
      await user.updatePassword(newPassword, db);

      // 删除重置token
      await redisService.del(CacheKeys.passwordReset(token));

      // 清除用户缓存
      await this.clearUserCache(user.id);

      logger.info('Password reset successfully', { userId: user.id });
    } catch (error) {
      logger.error('Password reset failed:', error);
      throw error;
    }
  }

  // 修改密码
  async changePassword(
    userId: string,
    currentPassword: string,
    newPassword: string
  ): Promise<void> {
    try {
      const user = await User.findById(userId, db);
      if (!user) {
        throw new ApiError(404, 'User not found');
      }

      // 验证当前密码
      const isValidPassword = await user.verifyPassword(currentPassword);
      if (!isValidPassword) {
        throw new ApiError(400, 'Current password is incorrect');
      }

      // 更新密码
      await user.updatePassword(newPassword, db);

      // 清除用户缓存
      await this.clearUserCache(userId);

      logger.info('Password changed successfully', { userId });
    } catch (error) {
      logger.error('Password change failed:', error);
      throw error;
    }
  }

  // 验证邮箱
  async sendEmailVerification(userId: string): Promise<void> {
    try {
      const user = await User.findById(userId, db);
      if (!user) {
        throw new ApiError(404, 'User not found');
      }

      const verificationToken = this.generateVerificationToken();
      
      // 缓存验证token (24小时)
      await redisService.setJSON(
        CacheKeys.emailVerification(verificationToken),
        { userId: user.id, email: user.email },
        24 * 60 * 60
      );

      // TODO: 发送验证邮件
      // await emailService.sendEmailVerification(user.email, verificationToken);

      logger.info('Email verification sent', { userId, email: user.email });
    } catch (error) {
      logger.error('Email verification sending failed:', error);
      throw error;
    }
  }

  // 验证邮箱token
  async verifyEmail(token: string): Promise<void> {
    try {
      const verificationData = await redisService.getJSON<{ userId: string; email: string }>(
        CacheKeys.emailVerification(token)
      );

      if (!verificationData) {
        throw new ApiError(400, 'Invalid or expired verification token');
      }

      // 更新用户的邮箱验证状态
      await db.query(
        'UPDATE users SET email_verified_at = CURRENT_TIMESTAMP WHERE id = $1',
        [verificationData.userId]
      );

      // 删除验证token
      await redisService.del(CacheKeys.emailVerification(token));

      logger.info('Email verified successfully', { userId: verificationData.userId });
    } catch (error) {
      logger.error('Email verification failed:', error);
      throw error;
    }
  }

  // 验证JWT token
  async verifyToken(token: string): Promise<{ user: User; payload: JwtPayload }> {
    try {
      // 检查token是否在黑名单中
      const isBlacklisted = await this.isTokenBlacklisted(token);
      if (isBlacklisted) {
        throw new ApiError(401, 'Token has been revoked');
      }

      // 验证token
      const payload = jwt.verify(token, config.JWT_SECRET) as JwtPayload;
      
      // 获取用户
      const user = await User.findById(payload.userId, db);
      if (!user || !user.isActive) {
        throw new ApiError(401, 'User not found or inactive');
      }

      return { user, payload };
    } catch (error) {
      if (error instanceof jwt.JsonWebTokenError) {
        throw new ApiError(401, 'Invalid token');
      }
      throw error;
    }
  }

  // 生成访问和刷新token
  private async generateTokens(
    user: User,
    rememberMe = false
  ): Promise<{ token: string; refreshToken: string }> {
    const payload: JwtPayload = {
      userId: user.id,
      email: user.email,
      role: user.role,
      schoolId: user.schoolId
    };

    // 生成访问token
    const token = jwt.sign(payload, config.JWT_SECRET, {
      expiresIn: config.JWT_EXPIRES_IN,
      issuer: 'eduai',
      audience: 'eduai-users'
    });

    // 生成刷新token
    const refreshTokenExpiresIn = rememberMe ? '30d' : config.JWT_REFRESH_EXPIRES_IN;
    const refreshToken = jwt.sign(payload, config.JWT_REFRESH_SECRET, {
      expiresIn: refreshTokenExpiresIn,
      issuer: 'eduai',
      audience: 'eduai-users'
    });

    return { token, refreshToken };
  }

  // 生成重置token
  private generateResetToken(): string {
    return crypto.randomBytes(32).toString('hex');
  }

  // 生成验证token
  private generateVerificationToken(): string {
    return crypto.randomBytes(32).toString('hex');
  }

  // 验证邀请码
  private async validateInviteCode(code: string): Promise<boolean> {
    // TODO: 实现邀请码验证逻辑
    // 这里可以查询数据库中的邀请码表
    return true; // 临时返回true
  }

  // 缓存用户信息
  private async cacheUser(user: User): Promise<void> {
    try {
      await redisService.setJSON(
        CacheKeys.user(user.id),
        user.toSafeObject(),
        300 // 5分钟
      );
    } catch (error) {
      logger.warn('Failed to cache user:', error);
    }
  }

  // 清除用户缓存
  private async clearUserCache(userId: string): Promise<void> {
    try {
      await redisService.del(CacheKeys.user(userId));
    } catch (error) {
      logger.warn('Failed to clear user cache:', error);
    }
  }

  // Token黑名单管理
  private async blacklistToken(token: string): Promise<void> {
    try {
      // 解析token获取过期时间
      const decoded = jwt.decode(token) as any;
      if (decoded && decoded.exp) {
        const ttl = decoded.exp - Math.floor(Date.now() / 1000);
        if (ttl > 0) {
          await redisService.set(`blacklist:${token}`, '1', ttl);
        }
      }
    } catch (error) {
      logger.warn('Failed to blacklist token:', error);
    }
  }

  private async isTokenBlacklisted(token: string): Promise<boolean> {
    try {
      return await redisService.exists(`blacklist:${token}`);
    } catch (error) {
      logger.warn('Failed to check token blacklist:', error);
      return false;
    }
  }

  // 获取用户会话信息
  async getUserSessions(userId: string): Promise<Array<{
    sessionId: string;
    loginTime: string;
    ip?: string;
    userAgent?: string;
  }>> {
    try {
      // TODO: 实现会话管理
      // 这里可以从Redis或数据库查询用户的活动会话
      return [];
    } catch (error) {
      logger.error('Failed to get user sessions:', error);
      return [];
    }
  }

  // 撤销用户所有会话
  async revokeAllSessions(userId: string): Promise<void> {
    try {
      // TODO: 实现撤销所有会话
      // 1. 将用户的所有token加入黑名单
      // 2. 清除用户缓存
      // 3. 删除会话记录
      
      await this.clearUserCache(userId);
      logger.info('All sessions revoked for user', { userId });
    } catch (error) {
      logger.error('Failed to revoke all sessions:', error);
      throw error;
    }
  }
}

// 创建认证服务实例
export const authService = new AuthService();

export default authService;