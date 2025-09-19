import winston from 'winston';
import path from 'path';
import { config } from '@/config/env';

// 自定义日志格式
const customFormat = winston.format.combine(
  winston.format.timestamp({
    format: 'YYYY-MM-DD HH:mm:ss'
  }),
  winston.format.errors({ stack: true }),
  winston.format.printf(({ level, message, timestamp, stack, ...meta }) => {
    let log = `${timestamp} [${level.toUpperCase()}]: ${message}`;
    
    // 添加元数据
    if (Object.keys(meta).length > 0) {
      log += ` ${JSON.stringify(meta)}`;
    }
    
    // 添加错误堆栈
    if (stack) {
      log += `\n${stack}`;
    }
    
    return log;
  })
);

// 创建日志器
export const logger = winston.createLogger({
  level: config.LOG_LEVEL,
  format: customFormat,
  defaultMeta: {
    service: 'eduai-backend'
  },
  transports: [
    // 控制台输出
    new winston.transports.Console({
      format: winston.format.combine(
        winston.format.colorize(),
        customFormat
      )
    }),
    
    // 文件输出 - 所有日志
    new winston.transports.File({
      filename: path.join(config.LOG_FILE_PATH, 'combined.log'),
      format: winston.format.json()
    }),
    
    // 文件输出 - 错误日志
    new winston.transports.File({
      filename: path.join(config.LOG_FILE_PATH, 'error.log'),
      level: 'error',
      format: winston.format.json()
    })
  ],
  
  // 异常处理
  exceptionHandlers: [
    new winston.transports.File({
      filename: path.join(config.LOG_FILE_PATH, 'exceptions.log')
    })
  ],
  
  // Promise拒绝处理
  rejectionHandlers: [
    new winston.transports.File({
      filename: path.join(config.LOG_FILE_PATH, 'rejections.log')
    })
  ]
});

// 开发环境下的特殊处理
if (config.NODE_ENV === 'development') {
  logger.add(new winston.transports.Console({
    format: winston.format.combine(
      winston.format.colorize(),
      winston.format.simple()
    )
  }));
}

export default logger;