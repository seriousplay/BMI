import { AppError, ErrorType } from './errorHandler';
import * as Sentry from '@sentry/react';

export interface FetchOptions extends RequestInit {
  timeout?: number;
  retries?: number;
  retryDelay?: number;
}

/**
 * API客户端工具
 * 提供带超时和重试机制的fetch
 */
export class APIClient {
  /**
   * 带超时和重试的fetch请求
   * @param url 请求URL
   * @param options 请求选项（包含timeout和retries）
   * @returns Response对象
   */
  static async fetchWithRetry(
    url: string,
    options: FetchOptions = {}
  ): Promise<Response> {
    const {
      timeout = 30000, // 默认30秒超时
      retries = 3,     // 默认重试3次
      retryDelay = 1000, // 默认1秒后重试
      ...fetchOptions
    } = options;

    let lastError: Error | null = null;

    for (let attempt = 0; attempt < retries; attempt++) {
      try {
        // 创建AbortController用于超时控制
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), timeout);

        const response = await fetch(url, {
          ...fetchOptions,
          signal: controller.signal
        });

        clearTimeout(timeoutId);

        // 5xx服务器错误，尝试重试
        if (response.status >= 500 && response.status < 600 && attempt < retries - 1) {
          console.warn(
            `[APIClient] Server error ${response.status}, retrying... (${attempt + 1}/${retries})`
          );

          Sentry.addBreadcrumb({
            category: 'network',
            message: `Server error, retry ${attempt + 1}`,
            level: 'warning',
            data: {
              url,
              status: response.status,
              attempt: attempt + 1,
              maxRetries: retries
            }
          });

          await this.delay(retryDelay * Math.pow(2, attempt)); // 指数退避
          continue;
        }

        return response;

      } catch (error: any) {
        lastError = error;

        // 超时或网络错误，尝试重试
        if (
          (error.name === 'AbortError' || error.message?.includes('fetch')) &&
          attempt < retries - 1
        ) {
          console.warn(
            `[APIClient] Request failed, retrying... (${attempt + 1}/${retries})`,
            error.message
          );

          Sentry.addBreadcrumb({
            category: 'network',
            message: `Network error, retry ${attempt + 1}`,
            level: 'warning',
            data: {
              url,
              error: error.message,
              errorName: error.name,
              attempt: attempt + 1,
              maxRetries: retries
            }
          });

          await this.delay(retryDelay * Math.pow(2, attempt)); // 指数退避
          continue;
        }

        // 不重试的错误，直接抛出
        throw this.normalizeError(error, url);
      }
    }

    // 所有重试都失败
    throw this.normalizeError(
      lastError || new Error('Request failed after all retries'),
      url
    );
  }

  /**
   * 延迟函数（用于重试间隔）
   */
  private static delay(ms: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  /**
   * 规范化错误对象
   */
  private static normalizeError(error: any, url: string): AppError {
    if (error instanceof AppError) {
      return error;
    }

    // 超时错误
    if (error.name === 'AbortError') {
      return new AppError(
        ErrorType.NETWORK,
        '请求超时，请检查网络后重试',
        'Request timeout',
        { url, originalError: error }
      );
    }

    // 网络错误
    if (error.message?.includes('fetch') || error.message?.includes('network')) {
      return new AppError(
        ErrorType.NETWORK,
        '网络连接失败，请检查网络后重试',
        error.message,
        { url, originalError: error }
      );
    }

    // 其他错误
    return new AppError(
      ErrorType.UNKNOWN,
      '请求失败，请稍后重试',
      error.message || String(error),
      { url, originalError: error }
    );
  }

  /**
   * GET请求快捷方法
   */
  static async get(url: string, options: FetchOptions = {}): Promise<Response> {
    return this.fetchWithRetry(url, {
      ...options,
      method: 'GET'
    });
  }

  /**
   * POST请求快捷方法
   */
  static async post(
    url: string,
    data: any,
    options: FetchOptions = {}
  ): Promise<Response> {
    return this.fetchWithRetry(url, {
      ...options,
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...options.headers
      },
      body: JSON.stringify(data)
    });
  }

  /**
   * PUT请求快捷方法
   */
  static async put(
    url: string,
    data: any,
    options: FetchOptions = {}
  ): Promise<Response> {
    return this.fetchWithRetry(url, {
      ...options,
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        ...options.headers
      },
      body: JSON.stringify(data)
    });
  }

  /**
   * DELETE请求快捷方法
   */
  static async delete(url: string, options: FetchOptions = {}): Promise<Response> {
    return this.fetchWithRetry(url, {
      ...options,
      method: 'DELETE'
    });
  }
}
