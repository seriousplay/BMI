import * as Sentry from '@sentry/react';

/**
 * 统一错误处理工具
 * 提供全局错误捕获和友好的用户提示
 */

// 初始化Sentry（需要在应用启动时配置）
export const initSentry = (dsn: string) => {
  Sentry.init({
    dsn,
    integrations: [
      Sentry.browserTracingIntegration(),
      Sentry.replayIntegration({
        maskAllText: true,
        blockAllMedia: true,
      }),
    ],
    tracesSampleRate: 0.1, // 10%的请求进行性能追踪
    replaysSessionSampleRate: 0.1, // 10%的会话进行回放录制
    replaysOnErrorSampleRate: 1.0, // 错误时100%录制回放
    environment: import.meta.env.MODE || 'development',
    beforeSend(event, hint) {
      // 过滤掉一些不需要上报的错误
      if (event.exception) {
        const errorMessage = event.exception.values?.[0]?.value;
        
        // 过滤掉用户取消操作的错误
        if (errorMessage?.includes('User cancelled')) {
          return null;
        }
        
        // 过滤掉网络超时的错误（在某些网络环境下常见）
        if (errorMessage?.includes('timeout')) {
          event.tags = {
            ...event.tags,
            isTimeout: 'true'
          };
        }
      }
      
      // 添加用户上下文
      if (!event.user && typeof window !== 'undefined') {
        // 尝试从localStorage获取用户信息
        const userId = localStorage.getItem('userId');
        if (userId) {
          event.user = { id: userId };
        }
      }
      
      return event;
    },
  });
};

// 错误类型枚举
export enum ErrorType {
  NETWORK = 'network',
  VALIDATION = 'validation',
  AUTH = 'auth',
  DATABASE = 'database',
  AI = 'ai',
  UNKNOWN = 'unknown'
}

// 自定义错误类
export class AppError extends Error {
  constructor(
    public type: ErrorType,
    public userMessage: string,
    public technicalMessage: string,
    public originalError?: any
  ) {
    super(technicalMessage);
    this.name = 'AppError';
  }
}

// 友好的错误消息映射
const getFriendlyErrorMessage = (error: AppError): string => {
  switch (error.type) {
    case ErrorType.NETWORK:
      return '网络连接出现问题，请检查网络后重试';
    case ErrorType.VALIDATION:
      return '输入信息有误，请检查后重试';
    case ErrorType.AUTH:
      return '登录已过期，请重新登录';
    case ErrorType.DATABASE:
      return '数据保存失败，请稍后重试';
    case ErrorType.AI:
      return 'AI服务暂时不可用，请稍后重试';
    default:
      return error.userMessage || '操作失败，请重试';
  }
};

// 包装异步函数，自动捕获错误
export const withErrorHandling = async <T>(
  fn: () => Promise<T>,
  onError?: (error: AppError) => void
): Promise<T | null> => {
  try {
    return await fn();
  } catch (error) {
    let appError: AppError;

    if (error instanceof AppError) {
      appError = error;
    } else if (error instanceof TypeError) {
      // 类型错误通常是验证错误
      appError = new AppError(
        ErrorType.VALIDATION,
        '输入格式不正确',
        error.message,
        error
      );
    } else if (error instanceof SyntaxError) {
      // 语法错误通常是JSON解析错误
      appError = new AppError(
        ErrorType.VALIDATION,
        '数据格式错误',
        error.message,
        error
      );
    } else if (error instanceof Error) {
      // 网络错误的判断
      if (error.message.includes('fetch') || error.message.includes('network')) {
        appError = new AppError(
          ErrorType.NETWORK,
          '网络连接失败',
          error.message,
          error
        );
      } else {
        appError = new AppError(
          ErrorType.UNKNOWN,
          error.message,
          error.message,
          error
        );
      }
    } else {
      // 未知错误
      appError = new AppError(
        ErrorType.UNKNOWN,
        '操作失败',
        String(error),
        error
      );
    }

    // 发送到Sentry
    Sentry.captureException(appError, {
      level: 'error',
      tags: {
        errorType: appError.type
      },
      extra: {
        userMessage: appError.userMessage,
        originalError: appError.originalError
      }
    });

    // 调用自定义错误处理
    if (onError) {
      onError(appError);
    } else {
      // 默认显示友好消息
      const friendlyMessage = getFriendlyErrorMessage(appError);
      console.error(`[${appError.type}] ${friendlyMessage}`, appError);
      
      // 在浏览器中显示提示（可选）
      if (typeof window !== 'undefined' && !window.location.href.includes('localhost')) {
        // 可以在这里集成Toast或Notification
        console.log('User notification:', friendlyMessage);
      }
    }

    return null;
  }
};

// Supabase错误处理
export const handleSupabaseError = (error: any): AppError => {
  const errorCode = error?.code;
  const errorMessage = error?.message;

  // Supabase错误码映射
  switch (errorCode) {
    case 'PGRST116':
      return new AppError(
        ErrorType.DATABASE,
        '未找到相关数据',
        'Record not found',
        error
      );
    case '23505':
      return new AppError(
        ErrorType.VALIDATION,
        '该记录已存在',
        'Unique constraint violation',
        error
      );
    case '42501':
      return new AppError(
        ErrorType.VALIDATION,
        '权限不足',
        'Insufficient privilege',
        error
      );
    case 'JWT':
      return new AppError(
        ErrorType.AUTH,
        '登录已过期，请重新登录',
        'JWT expired',
        error
      );
    default:
      return new AppError(
        ErrorType.UNKNOWN,
        errorMessage || '操作失败',
        errorMessage || 'Unknown error',
        error
      );
  }
};

// API响应错误处理
export const handleAPIError = (response: Response): AppError => {
  const status = response.status;

  switch (status) {
    case 400:
      return new AppError(
        ErrorType.VALIDATION,
        '请求参数有误',
        'Bad request',
        response
      );
    case 401:
      return new AppError(
        ErrorType.AUTH,
        '未授权访问',
        'Unauthorized',
        response
      );
    case 403:
      return new AppError(
        ErrorType.AUTH,
        '权限不足',
        'Forbidden',
        response
      );
    case 404:
      return new AppError(
        ErrorType.DATABASE,
        '请求的资源不存在',
        'Not found',
        response
      );
    case 429:
      return new AppError(
        ErrorType.NETWORK,
        '请求过于频繁，请稍后重试',
        'Too many requests',
        response
      );
    case 500:
      return new AppError(
        ErrorType.DATABASE,
        '服务器错误，请稍后重试',
        'Internal server error',
        response
      );
    default:
      return new AppError(
        ErrorType.UNKNOWN,
        `请求失败 (${status})`,
        `HTTP ${status}`,
        response
      );
  }
};

// 调试日志（仅在开发环境）
export const debugLog = (message: string, data?: any) => {
  if (process.env.NODE_ENV === 'development') {
    console.log(`[DEBUG] ${message}`, data);
  }
};

// 性能监控
export const trackPerformance = (operation: string, duration: number) => {
  Sentry.addBreadcrumb({
    message: `${operation} completed`,
    category: 'performance',
    level: 'info',
    data: {
      operation,
      duration,
      durationSeconds: (duration / 1000).toFixed(2)
    }
  });

  // 如果超过2秒，记录为警告
  if (duration > 2000) {
    Sentry.captureMessage(`Slow operation: ${operation}`, {
      level: 'warning',
      extra: { duration, durationSeconds: duration / 1000 }
    });
  }
};
