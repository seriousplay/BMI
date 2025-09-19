import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import compression from 'compression';
import morgan from 'morgan';
import rateLimit from 'express-rate-limit';
import 'express-async-errors';
import path from 'path';
import fs from 'fs';

// 配置和数据库
import { config, validateConfig } from '@/config/env';
import db, { initializeDatabase, runMigrations } from '@/config/database';

// 中间件
import { authMiddleware } from '@/middleware/auth';
import { errorHandler } from '@/middleware/errorHandler';
import { requestLogger } from '@/middleware/requestLogger';

// 路由
import authRoutes from '@/routes/auth';
import userRoutes from '@/routes/users';
import toolRoutes from '@/routes/tools';
import templateRoutes from '@/routes/templates';
import dashboardRoutes from '@/routes/dashboard';
import adminRoutes from '@/routes/admin';

// 工具类
import { logger } from '@/utils/logger';
import { redisClient } from '@/utils/redis';

class App {
  private app: express.Application;
  private server: any;

  constructor() {
    this.app = express();
    this.initializeApp();
  }

  private async initializeApp(): Promise<void> {
    try {
      // 验证配置
      validateConfig();
      logger.info('Configuration validated successfully');

      // 初始化服务
      await this.initializeServices();
      
      // 设置中间件
      this.setupMiddleware();
      
      // 设置路由
      this.setupRoutes();
      
      // 设置错误处理
      this.setupErrorHandling();

      logger.info('Application initialized successfully');
    } catch (error) {
      logger.error('Failed to initialize application:', error);
      process.exit(1);
    }
  }

  private async initializeServices(): Promise<void> {
    // 创建必要的目录
    const dirs = [config.LOG_FILE_PATH, config.UPLOAD_PATH];
    dirs.forEach(dir => {
      if (!fs.existsSync(dir)) {
        fs.mkdirSync(dir, { recursive: true });
        logger.info(`Created directory: ${dir}`);
      }
    });

    // 初始化数据库
    await initializeDatabase();
    logger.info('Database connection established');

    // 运行数据库迁移
    if (config.NODE_ENV === 'production' || config.NODE_ENV === 'development') {
      await runMigrations();
      logger.info('Database migrations completed');
    }

    // 初始化Redis
    await redisClient.connect();
    logger.info('Redis connection established');
  }

  private setupMiddleware(): void {
    // 安全中间件
    this.app.use(helmet({
      contentSecurityPolicy: {
        directives: {
          defaultSrc: ["'self'"],
          styleSrc: ["'self'", "'unsafe-inline'"],
          scriptSrc: ["'self'"],
          imgSrc: ["'self'", "data:", "https:"],
          connectSrc: ["'self'"],
          fontSrc: ["'self'"],
          objectSrc: ["'none'"],
          mediaSrc: ["'self'"],
          frameSrc: ["'none'"]
        }
      }
    }));

    // CORS配置
    this.app.use(cors({
      origin: config.CORS_ORIGINS,
      credentials: true,
      methods: ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS'],
      allowedHeaders: ['Content-Type', 'Authorization', 'X-Requested-With'],
      exposedHeaders: ['X-Total-Count', 'X-Page-Count']
    }));

    // 压缩响应
    this.app.use(compression());

    // 限流
    const limiter = rateLimit({
      windowMs: config.RATE_LIMIT_WINDOW,
      max: config.RATE_LIMIT_MAX_REQUESTS,
      message: {
        error: 'Too many requests from this IP, please try again later.',
        retryAfter: Math.ceil(config.RATE_LIMIT_WINDOW / 1000)
      },
      standardHeaders: true,
      legacyHeaders: false,
      skip: (req) => {
        // 跳过健康检查端点的限流
        return req.path === config.HEALTH_CHECK_ENDPOINT;
      }
    });
    this.app.use('/api/', limiter);

    // 请求日志
    if (config.NODE_ENV !== 'test') {
      this.app.use(morgan(config.LOG_FORMAT, {
        stream: {
          write: (message: string) => {
            logger.info(message.trim());
          }
        }
      }));
    }

    // 解析请求体
    this.app.use(express.json({ limit: '10mb' }));
    this.app.use(express.urlencoded({ extended: true, limit: '10mb' }));

    // 自定义请求日志
    this.app.use(requestLogger);

    // 静态文件服务
    this.app.use('/uploads', express.static(path.join(process.cwd(), config.UPLOAD_PATH)));
    this.app.use('/docs', express.static(path.join(__dirname, '../docs')));
  }

  private setupRoutes(): void {
    // API版本前缀
    const apiPrefix = `/api/${config.API_VERSION}`;

    // 健康检查端点
    this.app.get(config.HEALTH_CHECK_ENDPOINT, async (_req, res) => {
      const healthCheck = await this.performHealthCheck();
      res.status(healthCheck.status === 'healthy' ? 200 : 503).json(healthCheck);
    });

    // API信息端点
    this.app.get(`${apiPrefix}/info`, (_req, res) => {
      res.json({
        name: 'EduAI Backend API',
        version: config.API_VERSION,
        environment: config.NODE_ENV,
        timestamp: new Date().toISOString(),
        features: {
          authentication: true,
          fileUpload: true,
          ai: true,
          analytics: config.ENABLE_METRICS
        }
      });
    });

    // 路由注册
    this.app.use(`${apiPrefix}/auth`, authRoutes);
    this.app.use(`${apiPrefix}/users`, authMiddleware, userRoutes);
    this.app.use(`${apiPrefix}/tools`, authMiddleware, toolRoutes);
    this.app.use(`${apiPrefix}/templates`, authMiddleware, templateRoutes);
    this.app.use(`${apiPrefix}/dashboard`, authMiddleware, dashboardRoutes);
    this.app.use(`${apiPrefix}/admin`, authMiddleware, adminRoutes);

    // 404处理
    this.app.use('*', (req, res) => {
      res.status(404).json({
        success: false,
        message: 'Resource not found',
        error: `Cannot ${req.method} ${req.originalUrl}`,
        timestamp: new Date().toISOString()
      });
    });
  }

  private setupErrorHandling(): void {
    // 全局错误处理中间件
    this.app.use(errorHandler);

    // 未捕获的异常处理
    process.on('uncaughtException', (error: Error) => {
      logger.error('Uncaught Exception:', error);
      this.gracefulShutdown('uncaughtException');
    });

    // 未处理的Promise拒绝
    process.on('unhandledRejection', (reason: any, promise: Promise<any>) => {
      logger.error('Unhandled Rejection at:', promise, 'reason:', reason);
      this.gracefulShutdown('unhandledRejection');
    });

    // 进程退出信号处理
    process.on('SIGTERM', () => {
      logger.info('SIGTERM received');
      this.gracefulShutdown('SIGTERM');
    });

    process.on('SIGINT', () => {
      logger.info('SIGINT received');
      this.gracefulShutdown('SIGINT');
    });
  }

  private async performHealthCheck(): Promise<any> {
    const checks = {
      status: 'healthy' as 'healthy' | 'unhealthy',
      timestamp: new Date().toISOString(),
      uptime: process.uptime(),
      environment: config.NODE_ENV,
      version: config.API_VERSION,
      services: {
        database: 'unknown' as 'up' | 'down' | 'unknown',
        redis: 'unknown' as 'up' | 'down' | 'unknown'
      },
      memory: process.memoryUsage(),
      cpu: process.cpuUsage()
    };

    // 检查数据库
    try {
      const dbHealth = await db.healthCheck();
      checks.services.database = dbHealth.status === 'up' ? 'up' : 'down';
      if (dbHealth.status === 'down') {
        checks.status = 'unhealthy';
      }
    } catch (error) {
      checks.services.database = 'down';
      checks.status = 'unhealthy';
    }

    // 检查Redis
    try {
      await redisClient.ping();
      checks.services.redis = 'up';
    } catch (error) {
      checks.services.redis = 'down';
      checks.status = 'unhealthy';
    }

    return checks;
  }

  private async gracefulShutdown(signal: string): Promise<void> {
    logger.info(`Graceful shutdown initiated by ${signal}`);

    // 停止接受新连接
    if (this.server) {
      this.server.close(() => {
        logger.info('HTTP server closed');
      });
    }

    try {
      // 关闭数据库连接
      await db.end();
      logger.info('Database connections closed');

      // 关闭Redis连接
      await redisClient.quit();
      logger.info('Redis connection closed');

      logger.info('Graceful shutdown completed');
      process.exit(0);
    } catch (error) {
      logger.error('Error during graceful shutdown:', error);
      process.exit(1);
    }
  }

  public async start(): Promise<void> {
    try {
      this.server = this.app.listen(config.PORT, () => {
        logger.info(`Server is running on port ${config.PORT}`);
        logger.info(`Environment: ${config.NODE_ENV}`);
        logger.info(`API Base URL: http://localhost:${config.PORT}/api/${config.API_VERSION}`);
        logger.info(`Health Check: http://localhost:${config.PORT}${config.HEALTH_CHECK_ENDPOINT}`);
        
        if (config.NODE_ENV === 'development') {
          logger.info('Development features enabled:');
          logger.info('- Request logging');
          logger.info('- Detailed error messages');
          logger.info('- CORS enabled for local development');
        }
      });

      // 设置服务器超时
      this.server.timeout = 30000; // 30秒
      this.server.keepAliveTimeout = 65000; // 65秒
      this.server.headersTimeout = 66000; // 66秒

    } catch (error) {
      logger.error('Failed to start server:', error);
      process.exit(1);
    }
  }

  public getApp(): express.Application {
    return this.app;
  }

  public async stop(): Promise<void> {
    if (this.server) {
      return new Promise((resolve) => {
        this.server.close(resolve);
      });
    }
  }
}

// 创建应用实例
const app = new App();

// 如果直接运行此文件，则启动服务器
if (require.main === module) {
  app.start().catch((error) => {
    logger.error('Failed to start application:', error);
    process.exit(1);
  });
}

export default app;