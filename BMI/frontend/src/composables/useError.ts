/**
 * 错误处理组合式函数
 * 提供统一的错误处理、提示显示和重试机制
 */

import { ref, computed } from 'vue'
import { ElMessage, ElNotification } from 'element-plus'

export interface ErrorInfo {
  code: string
  message: string
  details?: any
  timestamp: Date
  level: 'error' | 'warning' | 'info'
}

export interface RetryConfig {
  maxAttempts: number
  delay: number
  backoff?: 'linear' | 'exponential'
}

interface UseErrorOptions {
  showNotification?: boolean
  showMessage?: boolean
  autoRetry?: boolean
  retryConfig?: RetryConfig
}

const defaultRetryConfig: RetryConfig = {
  maxAttempts: 3,
  delay: 1000,
  backoff: 'exponential'
}

let globalErrors = ref<ErrorInfo[]>([])
let errorHandlers = new Map<string, (error: ErrorInfo) => void>()

export function useError(options: UseErrorOptions = {}) {
  const {
    showNotification = true,
    showMessage = false,
    autoRetry = false,
    retryConfig = defaultRetryConfig
  } = options

  // 本地错误状态
  const currentError = ref<ErrorInfo | null>(null)
  const isError = computed(() => currentError.value !== null)
  const errors = ref<ErrorInfo[]>([])
  
  // 重试状态
  const retryCount = ref(0)
  const isRetrying = ref(false)
  const maxRetries = retryConfig.maxAttempts

  // 错误分类和本地化
  const getErrorMessage = (error: any): string => {
    if (typeof error === 'string') return error
    if (error?.message) return error.message
    if (error?.response?.data?.message) return error.response.data.message
    if (error?.code) {
      return getLocalizedErrorMessage(error.code)
    }
    return '发生了未知错误'
  }

  const getLocalizedErrorMessage = (code: string): string => {
    const messages: Record<string, string> = {
      'NETWORK_ERROR': '网络连接失败，请检查网络设置',
      'TIMEOUT': '请求超时，请重试',
      'UNAUTHORIZED': '登录已过期，请重新登录',
      'FORBIDDEN': '权限不足，无法执行此操作',
      'NOT_FOUND': '请求的资源不存在',
      'SERVER_ERROR': '服务器错误，请稍后再试',
      'VALIDATION_ERROR': '数据验证失败，请检查输入',
      'DUPLICATE_ERROR': '数据已存在，请勿重复操作',
      'RATE_LIMIT': '操作过于频繁，请稍后再试',
      'MAINTENANCE': '系统维护中，请稍后访问'
    }
    return messages[code] || '发生了未知错误'
  }

  const getErrorLevel = (error: any): 'error' | 'warning' | 'info' => {
    if (error?.code === 'UNAUTHORIZED') return 'warning'
    if (error?.code === 'RATE_LIMIT') return 'info'
    if (error?.status >= 500) return 'error'
    if (error?.status >= 400) return 'warning'
    return 'error'
  }

  // 创建错误信息
  const createErrorInfo = (error: any, code?: string): ErrorInfo => {
    return {
      code: code || error?.code || 'UNKNOWN_ERROR',
      message: getErrorMessage(error),
      details: error,
      timestamp: new Date(),
      level: getErrorLevel(error)
    }
  }

  // 显示错误
  const showError = (errorInfo: ErrorInfo) => {
    if (showMessage) {
      ElMessage({
        type: errorInfo.level === 'error' ? 'error' : errorInfo.level,
        message: errorInfo.message,
        duration: errorInfo.level === 'error' ? 0 : 3000,
        showClose: true
      })
    }

    if (showNotification) {
      ElNotification({
        type: errorInfo.level === 'error' ? 'error' : errorInfo.level,
        title: errorInfo.level === 'error' ? '错误' : 
               errorInfo.level === 'warning' ? '警告' : '提示',
        message: errorInfo.message,
        duration: errorInfo.level === 'error' ? 0 : 4500,
        position: 'top-right'
      })
    }
  }

  // 处理错误
  const handleError = (error: any, code?: string) => {
    const errorInfo = createErrorInfo(error, code)
    
    // 更新状态
    currentError.value = errorInfo
    errors.value.push(errorInfo)
    globalErrors.value.push(errorInfo)
    
    // 调用自定义处理器
    const handler = errorHandlers.get(errorInfo.code)
    if (handler) {
      handler(errorInfo)
    } else {
      // 默认显示错误
      showError(errorInfo)
    }

    // 特殊错误处理
    if (errorInfo.code === 'UNAUTHORIZED') {
      // 跳转到登录页
      window.location.href = '/login'
    }

    return errorInfo
  }

  // 清除错误
  const clearError = () => {
    currentError.value = null
  }

  const clearAllErrors = () => {
    errors.value = []
    currentError.value = null
  }

  // 重试机制
  const calculateRetryDelay = (attempt: number): number => {
    const baseDelay = retryConfig.delay
    if (retryConfig.backoff === 'exponential') {
      return baseDelay * Math.pow(2, attempt - 1)
    }
    return baseDelay * attempt
  }

  const retry = async <T>(
    fn: () => Promise<T>,
    customRetryConfig?: Partial<RetryConfig>
  ): Promise<T> => {
    const config = { ...retryConfig, ...customRetryConfig }
    let lastError: any

    for (let attempt = 1; attempt <= config.maxAttempts; attempt++) {
      try {
        retryCount.value = attempt - 1
        isRetrying.value = attempt > 1
        
        const result = await fn()
        
        // 成功后重置状态
        retryCount.value = 0
        isRetrying.value = false
        clearError()
        
        return result
      } catch (error) {
        lastError = error
        
        if (attempt === config.maxAttempts) {
          // 最后一次尝试失败
          isRetrying.value = false
          handleError(error, 'RETRY_FAILED')
          throw error
        }
        
        // 等待后重试
        const delay = calculateRetryDelay(attempt)
        await new Promise(resolve => setTimeout(resolve, delay))
      }
    }
    
    throw lastError
  }

  // 异步操作包装器
  const withErrorHandling = async <T>(
    fn: () => Promise<T>,
    errorCode?: string
  ): Promise<T | null> => {
    try {
      clearError()
      return await fn()
    } catch (error) {
      handleError(error, errorCode)
      return null
    }
  }

  // 安全执行函数
  const safeExecute = async <T>(
    fn: () => Promise<T>,
    fallback?: T,
    errorCode?: string
  ): Promise<T> => {
    try {
      return await fn()
    } catch (error) {
      handleError(error, errorCode)
      return fallback as T
    }
  }

  return {
    // 状态
    currentError: computed(() => currentError.value),
    errors: computed(() => errors.value),
    isError,
    retryCount: computed(() => retryCount.value),
    isRetrying: computed(() => isRetrying.value),
    maxRetries,
    
    // 方法
    handleError,
    clearError,
    clearAllErrors,
    retry,
    withErrorHandling,
    safeExecute,
    
    // 工具函数
    createErrorInfo,
    getErrorMessage,
    showError
  }
}

// 全局错误处理器
export function registerErrorHandler(code: string, handler: (error: ErrorInfo) => void) {
  errorHandlers.set(code, handler)
}

export function unregisterErrorHandler(code: string) {
  errorHandlers.delete(code)
}

// 全局错误状态
export function useGlobalErrors() {
  const hasErrors = computed(() => globalErrors.value.length > 0)
  const errorCount = computed(() => globalErrors.value.length)
  const recentErrors = computed(() => 
    globalErrors.value
      .slice(-10)
      .sort((a, b) => b.timestamp.getTime() - a.timestamp.getTime())
  )

  const clearGlobalErrors = () => {
    globalErrors.value = []
  }

  return {
    errors: computed(() => globalErrors.value),
    hasErrors,
    errorCount,
    recentErrors,
    clearGlobalErrors
  }
}

// 错误边界组合函数
export function useErrorBoundary() {
  const errors = ref<ErrorInfo[]>([])
  const hasError = computed(() => errors.value.length > 0)

  const captureError = (error: any, info?: string) => {
    const errorInfo = {
      code: 'COMPONENT_ERROR',
      message: `组件错误: ${error.message || error}`,
      details: { error, info },
      timestamp: new Date(),
      level: 'error' as const
    }
    
    errors.value.push(errorInfo)
    console.error('Component Error:', error, info)
  }

  const reset = () => {
    errors.value = []
  }

  return {
    errors: computed(() => errors.value),
    hasError,
    captureError,
    reset
  }
}