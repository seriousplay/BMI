/**
 * 加载状态管理组合式函数
 * 提供统一的加载状态管理、进度跟踪和加载提示
 */

import { ref, computed, onUnmounted } from 'vue'

export interface LoadingTask {
  id: string
  name: string
  progress?: number
  startTime: Date
  status: 'pending' | 'running' | 'completed' | 'failed'
}

interface UseLoadingOptions {
  immediate?: boolean
  timeout?: number
  showProgress?: boolean
  minDuration?: number
}

// 全局加载状态
const globalLoadingTasks = ref<Map<string, LoadingTask>>(new Map())
const globalLoadingCount = ref(0)

let taskIdCounter = 0

export function useLoading(options: UseLoadingOptions = {}) {
  const {
    immediate = false,
    timeout = 30000,
    showProgress = false,
    minDuration = 300
  } = options

  // 本地加载状态
  const isLoading = ref(immediate)
  const loadingText = ref('')
  const progress = ref(0)
  const currentTask = ref<LoadingTask | null>(null)
  
  // 任务管理
  const tasks = ref<LoadingTask[]>([])
  const activeTasks = computed(() => 
    tasks.value.filter(task => task.status === 'running')
  )
  
  // 超时管理
  let timeoutId: number | null = null
  let minDurationTimer: number | null = null
  
  // 创建新任务
  const createTask = (name: string): LoadingTask => {
    const id = `task_${++taskIdCounter}_${Date.now()}`
    return {
      id,
      name,
      progress: showProgress ? 0 : undefined,
      startTime: new Date(),
      status: 'pending'
    }
  }

  // 开始加载
  const startLoading = (text: string = '加载中...', taskName?: string) => {
    // 创建任务
    const task = createTask(taskName || text)
    task.status = 'running'
    
    // 更新状态
    isLoading.value = true
    loadingText.value = text
    progress.value = 0
    currentTask.value = task
    tasks.value.push(task)
    
    // 更新全局状态
    globalLoadingTasks.value.set(task.id, task)
    globalLoadingCount.value++
    
    // 设置超时
    if (timeout > 0) {
      timeoutId = window.setTimeout(() => {
        stopLoading(false, 'TIMEOUT')
      }, timeout)
    }
    
    return task.id
  }

  // 停止加载
  const stopLoading = (success: boolean = true, reason?: string) => {
    const task = currentTask.value
    
    // 清除计时器
    if (timeoutId) {
      clearTimeout(timeoutId)
      timeoutId = null
    }
    
    // 确保最小持续时间
    const elapsed = task ? Date.now() - task.startTime.getTime() : minDuration
    const remaining = Math.max(0, minDuration - elapsed)
    
    const finishLoading = () => {
      isLoading.value = false
      loadingText.value = ''
      progress.value = 0
      
      if (task) {
        task.status = success ? 'completed' : 'failed'
        task.progress = success ? 100 : undefined
        
        // 更新全局状态
        globalLoadingTasks.value.delete(task.id)
        globalLoadingCount.value = Math.max(0, globalLoadingCount.value - 1)
      }
      
      currentTask.value = null
    }
    
    if (remaining > 0) {
      minDurationTimer = window.setTimeout(finishLoading, remaining)
    } else {
      finishLoading()
    }
  }

  // 更新进度
  const updateProgress = (value: number, text?: string) => {
    progress.value = Math.max(0, Math.min(100, value))
    
    if (text) {
      loadingText.value = text
    }
    
    if (currentTask.value) {
      currentTask.value.progress = progress.value
    }
  }

  // 设置加载文本
  const setLoadingText = (text: string) => {
    loadingText.value = text
  }

  // 异步操作包装器
  const withLoading = async <T>(
    asyncFn: () => Promise<T>,
    text: string = '处理中...',
    taskName?: string
  ): Promise<T> => {
    const taskId = startLoading(text, taskName)
    
    try {
      const result = await asyncFn()
      stopLoading(true)
      return result
    } catch (error) {
      stopLoading(false)
      throw error
    }
  }

  // 带进度的异步操作
  const withProgressLoading = async <T>(
    asyncFn: (updateProgress: (progress: number, text?: string) => void) => Promise<T>,
    text: string = '处理中...',
    taskName?: string
  ): Promise<T> => {
    const taskId = startLoading(text, taskName)
    
    try {
      const result = await asyncFn(updateProgress)
      updateProgress(100, '完成')
      await new Promise(resolve => setTimeout(resolve, 300)) // 短暂显示完成状态
      stopLoading(true)
      return result
    } catch (error) {
      stopLoading(false)
      throw error
    }
  }

  // 延迟执行
  const delay = (ms: number): Promise<void> => {
    return new Promise(resolve => setTimeout(resolve, ms))
  }

  // 批量操作
  const batchOperation = async <T>(
    items: T[],
    operation: (item: T, index: number) => Promise<void>,
    text: string = '批量处理中...'
  ): Promise<void> => {
    return withProgressLoading(async (updateProgress) => {
      for (let i = 0; i < items.length; i++) {
        await operation(items[i], i)
        const progress = ((i + 1) / items.length) * 100
        updateProgress(progress, `${text} (${i + 1}/${items.length})`)
      }
    }, text, 'batch_operation')
  }

  // 并发操作
  const concurrentOperation = async <T, R>(
    items: T[],
    operation: (item: T, index: number) => Promise<R>,
    concurrency: number = 3,
    text: string = '并发处理中...'
  ): Promise<R[]> => {
    return withProgressLoading(async (updateProgress) => {
      const results: R[] = []
      const chunks = []
      
      // 分块处理
      for (let i = 0; i < items.length; i += concurrency) {
        chunks.push(items.slice(i, i + concurrency))
      }
      
      for (let chunkIndex = 0; chunkIndex < chunks.length; chunkIndex++) {
        const chunk = chunks[chunkIndex]
        const chunkResults = await Promise.all(
          chunk.map((item, index) => operation(item, chunkIndex * concurrency + index))
        )
        results.push(...chunkResults)
        
        const progress = ((chunkIndex + 1) / chunks.length) * 100
        updateProgress(progress, `${text} (${results.length}/${items.length})`)
      }
      
      return results
    }, text, 'concurrent_operation')
  }

  // 清理函数
  const cleanup = () => {
    if (timeoutId) {
      clearTimeout(timeoutId)
      timeoutId = null
    }
    
    if (minDurationTimer) {
      clearTimeout(minDurationTimer)
      minDurationTimer = null
    }
    
    if (currentTask.value) {
      globalLoadingTasks.value.delete(currentTask.value.id)
      globalLoadingCount.value = Math.max(0, globalLoadingCount.value - 1)
    }
  }

  // 组件卸载时清理
  onUnmounted(cleanup)

  return {
    // 状态
    isLoading: computed(() => isLoading.value),
    loadingText: computed(() => loadingText.value),
    progress: computed(() => progress.value),
    currentTask: computed(() => currentTask.value),
    tasks: computed(() => tasks.value),
    activeTasks,
    showProgress,
    
    // 方法
    startLoading,
    stopLoading,
    updateProgress,
    setLoadingText,
    withLoading,
    withProgressLoading,
    batchOperation,
    concurrentOperation,
    delay,
    cleanup
  }
}

// 全局加载状态
export function useGlobalLoading() {
  const isGlobalLoading = computed(() => globalLoadingCount.value > 0)
  const loadingTaskCount = computed(() => globalLoadingCount.value)
  const allTasks = computed(() => Array.from(globalLoadingTasks.value.values()))
  
  const getTasksByStatus = (status: LoadingTask['status']) => {
    return computed(() => allTasks.value.filter(task => task.status === status))
  }

  const clearAllTasks = () => {
    globalLoadingTasks.value.clear()
    globalLoadingCount.value = 0
  }

  return {
    isGlobalLoading,
    loadingTaskCount,
    allTasks,
    runningTasks: getTasksByStatus('running'),
    completedTasks: getTasksByStatus('completed'),
    failedTasks: getTasksByStatus('failed'),
    clearAllTasks
  }
}

// 加载状态提供器（用于跨组件共享特定加载状态）
export function createLoadingProvider(key: string) {
  const loadingStates = new Map<string, ReturnType<typeof useLoading>>()
  
  const getLoadingState = (id: string = 'default') => {
    const fullKey = `${key}_${id}`
    if (!loadingStates.has(fullKey)) {
      loadingStates.set(fullKey, useLoading())
    }
    return loadingStates.get(fullKey)!
  }

  const clearLoadingState = (id: string = 'default') => {
    const fullKey = `${key}_${id}`
    const state = loadingStates.get(fullKey)
    if (state) {
      state.cleanup()
      loadingStates.delete(fullKey)
    }
  }

  const clearAllLoadingStates = () => {
    for (const [key, state] of loadingStates) {
      state.cleanup()
    }
    loadingStates.clear()
  }

  return {
    getLoadingState,
    clearLoadingState,
    clearAllLoadingStates
  }
}