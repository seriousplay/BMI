import { Request, Response, NextFunction } from 'express';
import { logger } from '@/utils/logger';
import { config } from '@/config/env';

// 自定义错误类
export class ApiError extends Error {
  public statusCode: number;
  public isOperational: boolean;

  constructor(statusCode: number, message: string, isOperational = true) {
    super(message);
    this.statusCode = statusCode;
    this.isOperational = isOperational;

    Error.captureStackTrace(this, this.constructor);
  }
}

// 错误处理中间件
export const errorHandler = (
  error: Error,
  req: Request,
  res: Response,
  _next: NextFunction
): void => {
  let statusCode = 500;
  let message = 'Internal Server Error';
  let details: any = undefined;

  // 处理不同类型的错误
  if (error instanceof ApiError) {
    statusCode = error.statusCode;
    message = error.message;
  } else if (error.name === 'ValidationError') {
    statusCode = 400;
    message = 'Validation Error';
    details = error.message;
  } else if (error.name === 'CastError') {
    statusCode = 400;
    message = 'Invalid ID format';
  } else if ((error as any).code === '23505') { // PostgreSQL unique constraint
    statusCode = 409;
    message = 'Resource already exists';
    details = 'A record with this information already exists';
  } else if ((error as any).code === '23503') { // PostgreSQL foreign key constraint
    statusCode = 400;
    message = 'Invalid reference';
    details = 'Referenced resource does not exist';
  } else if ((error as any).code === '23502') { // PostgreSQL not null constraint
    statusCode = 400;
    message = 'Missing required field';
  } else if ((error as any).code === 'ECONNREFUSED') {
    statusCode = 503;
    message = 'Service temporarily unavailable';
    details = 'Database connection failed';
  }

  // 记录错误
  logger.error('Error occurred:', {
    error: error.message,
    stack: error.stack,
    statusCode,
    url: req.originalUrl,
    method: req.method,
    ip: req.ip,
    userAgent: req.get('User-Agent'),
    userId: (req as any).user?.id
  });

  // 构建错误响应
  const errorResponse: any = {
    success: false,
    message,
    timestamp: new Date().toISOString(),
    path: req.originalUrl,
    method: req.method
  };

  // 在开发环境中提供更多错误信息
  if (config.NODE_ENV === 'development') {
    errorResponse.error = error.message;
    errorResponse.stack = error.stack;
    if (details) {
      errorResponse.details = details;
    }
  } else if (details && statusCode < 500) {
    // 在生产环境中，只对客户端错误提供详细信息
    errorResponse.details = details;
  }

  res.status(statusCode).json(errorResponse);
};

export default errorHandler;