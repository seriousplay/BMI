import { Router, Request, Response } from 'express';
import { authService } from '@/services/authService';
import { validationRules, validateRequest } from '@/middleware/validation';
import { refreshTokenAuth } from '@/middleware/auth';
import { ApiError } from '@/utils/errors';
import { logger } from '@/utils/logger';
import { 
  LoginRequest, 
  LoginResponse, 
  RegisterRequest,
  RefreshTokenRequest,
  ForgotPasswordRequest,
  ResetPasswordRequest
} from '@/types/api';

const router = Router();

// 用户注册
router.post('/register',
  validationRules.registerUser,
  validateRequest,
  async (req: Request, res: Response) => {
    const { email, password, name, role, schoolName, inviteCode }: RegisterRequest = req.body;

    const result = await authService.register({
      email,
      password,
      name,
      role,
      schoolName,
      inviteCode
    });

    const response: LoginResponse = {
      user: {
        id: result.user.id,
        email: result.user.email,
        name: result.user.name,
        role: result.user.role,
        schoolId: result.user.schoolId,
        avatar: result.user.avatar
      },
      token: result.token,
      refreshToken: result.refreshToken,
      expiresIn: 24 * 60 * 60 // 24 hours
    };

    logger.info('User registered successfully', {
      userId: result.user.id,
      email: result.user.email
    });

    res.status(201).json({
      success: true,
      message: 'User registered successfully',
      data: response,
      timestamp: new Date().toISOString()
    });
  }
);

// 用户登录
router.post('/login',
  validationRules.loginUser,
  validateRequest,
  async (req: Request, res: Response) => {
    const { email, password, rememberMe }: LoginRequest = req.body;

    const result = await authService.login(email, password, rememberMe);

    const response: LoginResponse = {
      user: {
        id: result.user.id,
        email: result.user.email,
        name: result.user.name,
        role: result.user.role,
        schoolId: result.user.schoolId,
        avatar: result.user.avatar
      },
      token: result.token,
      refreshToken: result.refreshToken,
      expiresIn: 24 * 60 * 60
    };

    // 设置安全的cookie（可选）
    if (rememberMe) {
      res.cookie('refreshToken', result.refreshToken, {
        httpOnly: true,
        secure: process.env.NODE_ENV === 'production',
        sameSite: 'strict',
        maxAge: 30 * 24 * 60 * 60 * 1000 // 30 days
      });
    }

    logger.info('User logged in successfully', {
      userId: result.user.id,
      email: result.user.email,
      rememberMe
    });

    res.json({
      success: true,
      message: 'Login successful',
      data: response,
      timestamp: new Date().toISOString()
    });
  }
);

// 刷新Token
router.post('/refresh',
  async (req: Request, res: Response) => {
    let refreshToken: string = req.body.refreshToken;

    // 如果没有在body中提供，尝试从cookie获取
    if (!refreshToken) {
      refreshToken = req.cookies?.refreshToken;
    }

    if (!refreshToken) {
      throw new ApiError(400, 'Refresh token is required');
    }

    const result = await authService.refreshToken(refreshToken);

    logger.info('Token refreshed successfully');

    res.json({
      success: true,
      message: 'Token refreshed successfully',
      data: {
        token: result.token,
        refreshToken: result.refreshToken,
        expiresIn: 24 * 60 * 60
      },
      timestamp: new Date().toISOString()
    });
  }
);

// 用户登出
router.post('/logout',
  async (req: Request, res: Response) => {
    const authHeader = req.headers.authorization;
    const token = authHeader?.startsWith('Bearer ') ? authHeader.substring(7) : null;
    const refreshToken = req.body.refreshToken || req.cookies?.refreshToken;

    if (!token) {
      throw new ApiError(400, 'Access token is required');
    }

    // 验证token并获取用户ID
    const { payload } = await authService.verifyToken(token);
    
    await authService.logout(payload.userId, token, refreshToken);

    // 清除cookie
    res.clearCookie('refreshToken');

    logger.info('User logged out successfully', { userId: payload.userId });

    res.json({
      success: true,
      message: 'Logout successful',
      timestamp: new Date().toISOString()
    });
  }
);

// 忘记密码
router.post('/forgot-password',
  [
    validationRules.loginUser[0], // 只验证email
    validateRequest
  ],
  async (req: Request, res: Response) => {
    const { email }: ForgotPasswordRequest = req.body;

    await authService.requestPasswordReset(email);

    logger.info('Password reset requested', { email });

    res.json({
      success: true,
      message: 'If an account with this email exists, a password reset link has been sent',
      timestamp: new Date().toISOString()
    });
  }
);

// 重置密码
router.post('/reset-password',
  [
    // 验证token和新密码
    validationRules.changePassword[1], // newPassword validation
    validateRequest
  ],
  async (req: Request, res: Response) => {
    const { token, newPassword }: ResetPasswordRequest = req.body;

    if (!token) {
      throw new ApiError(400, 'Reset token is required');
    }

    await authService.resetPassword(token, newPassword);

    logger.info('Password reset successfully');

    res.json({
      success: true,
      message: 'Password reset successfully',
      timestamp: new Date().toISOString()
    });
  }
);

// 验证Token
router.get('/verify',
  async (req: Request, res: Response) => {
    const authHeader = req.headers.authorization;
    const token = authHeader?.startsWith('Bearer ') ? authHeader.substring(7) : null;

    if (!token) {
      throw new ApiError(400, 'Access token is required');
    }

    const { user, payload } = await authService.verifyToken(token);

    res.json({
      success: true,
      message: 'Token is valid',
      data: {
        user: {
          id: user.id,
          email: user.email,
          name: user.name,
          role: user.role,
          schoolId: user.schoolId,
          avatar: user.avatar
        },
        tokenInfo: {
          userId: payload.userId,
          email: payload.email,
          role: payload.role
        }
      },
      timestamp: new Date().toISOString()
    });
  }
);

// 发送邮箱验证
router.post('/send-verification',
  async (req: Request, res: Response) => {
    const authHeader = req.headers.authorization;
    const token = authHeader?.startsWith('Bearer ') ? authHeader.substring(7) : null;

    if (!token) {
      throw new ApiError(400, 'Access token is required');
    }

    const { payload } = await authService.verifyToken(token);
    
    await authService.sendEmailVerification(payload.userId);

    logger.info('Email verification sent', { userId: payload.userId });

    res.json({
      success: true,
      message: 'Verification email sent',
      timestamp: new Date().toISOString()
    });
  }
);

// 验证邮箱
router.get('/verify-email/:token',
  async (req: Request, res: Response) => {
    const { token } = req.params;

    await authService.verifyEmail(token);

    logger.info('Email verified successfully');

    res.json({
      success: true,
      message: 'Email verified successfully',
      timestamp: new Date().toISOString()
    });
  }
);

// 获取用户会话
router.get('/sessions',
  async (req: Request, res: Response) => {
    const authHeader = req.headers.authorization;
    const token = authHeader?.startsWith('Bearer ') ? authHeader.substring(7) : null;

    if (!token) {
      throw new ApiError(400, 'Access token is required');
    }

    const { payload } = await authService.verifyToken(token);
    
    const sessions = await authService.getUserSessions(payload.userId);

    res.json({
      success: true,
      message: 'Sessions retrieved successfully',
      data: sessions,
      timestamp: new Date().toISOString()
    });
  }
);

// 撤销所有会话
router.post('/revoke-sessions',
  async (req: Request, res: Response) => {
    const authHeader = req.headers.authorization;
    const token = authHeader?.startsWith('Bearer ') ? authHeader.substring(7) : null;

    if (!token) {
      throw new ApiError(400, 'Access token is required');
    }

    const { payload } = await authService.verifyToken(token);
    
    await authService.revokeAllSessions(payload.userId);

    logger.info('All sessions revoked', { userId: payload.userId });

    res.json({
      success: true,
      message: 'All sessions have been revoked',
      timestamp: new Date().toISOString()
    });
  }
);

// 健康检查端点
router.get('/health',
  async (req: Request, res: Response) => {
    res.json({
      success: true,
      message: 'Auth service is healthy',
      data: {
        service: 'auth',
        status: 'up',
        timestamp: new Date().toISOString()
      }
    });
  }
);

export default router;