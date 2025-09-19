/**
 * 性能监控和优化组合式函数
 * 提供性能指标收集、优化建议和性能监控
 */

import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'

export interface PerformanceMetrics {
  // 页面性能指标
  loadTime: number
  domContentLoaded: number
  firstPaint: number
  firstContentfulPaint: number
  largestContentfulPaint: number
  firstInputDelay: number
  cumulativeLayoutShift: number
  
  // 运行时性能指标
  memoryUsage: number
  renderTime: number
  scriptDuration: number
  
  // 网络性能指标
  networkLatency: number
  bundleSize: number
  
  // 用户体验指标
  timeToInteractive: number
  totalBlockingTime: number
}

export interface PerformanceThresholds {
  loadTime: { good: number; needs_improvement: number }
  firstContentfulPaint: { good: number; needs_improvement: number }
  largestContentfulPaint: { good: number; needs_improvement: number }
  firstInputDelay: { good: number; needs_improvement: number }
  cumulativeLayoutShift: { good: number; needs_improvement: number }
}

// 性能阈值标准
const PERFORMANCE_THRESHOLDS: PerformanceThresholds = {
  loadTime: { good: 1500, needs_improvement: 2500 },
  firstContentfulPaint: { good: 1800, needs_improvement: 3000 },
  largestContentfulPaint: { good: 2500, needs_improvement: 4000 },
  firstInputDelay: { good: 100, needs_improvement: 300 },
  cumulativeLayoutShift: { good: 0.1, needs_improvement: 0.25 }
}

interface UsePerformanceOptions {
  autoTrack?: boolean
  reportInterval?: number
  enableMemoryMonitoring?: boolean
  enableNetworkMonitoring?: boolean
}

export function usePerformance(options: UsePerformanceOptions = {}) {
  const {
    autoTrack = true,
    reportInterval = 5000,
    enableMemoryMonitoring = true,
    enableNetworkMonitoring = true
  } = options

  // 性能指标状态
  const metrics = ref<Partial<PerformanceMetrics>>({})
  const isMonitoring = ref(false)
  const performanceScore = ref(0)
  const recommendations = ref<string[]>([])
  
  // 监控定时器
  let monitoringInterval: number | null = null
  let performanceObserver: PerformanceObserver | null = null

  // 获取页面加载性能
  const getNavigationMetrics = (): Partial<PerformanceMetrics> => {
    const navigation = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming
    if (!navigation) return {}

    return {
      loadTime: navigation.loadEventEnd - navigation.loadEventStart,
      domContentLoaded: navigation.domContentLoadedEventEnd - navigation.domContentLoadedEventStart,
      networkLatency: navigation.responseStart - navigation.requestStart
    }
  }

  // 获取绘制性能指标
  const getPaintMetrics = (): Partial<PerformanceMetrics> => {
    const paintEntries = performance.getEntriesByType('paint')
    const metrics: Partial<PerformanceMetrics> = {}

    paintEntries.forEach(entry => {
      if (entry.name === 'first-paint') {
        metrics.firstPaint = entry.startTime
      } else if (entry.name === 'first-contentful-paint') {
        metrics.firstContentfulPaint = entry.startTime
      }
    })

    return metrics
  }

  // 获取 Web Vitals 指标
  const getWebVitals = (): Promise<Partial<PerformanceMetrics>> => {
    return new Promise((resolve) => {
      const metrics: Partial<PerformanceMetrics> = {}
      let collectedCount = 0
      const expectedCount = 3 // LCP, FID, CLS

      const checkComplete = () => {
        collectedCount++
        if (collectedCount >= expectedCount) {
          resolve(metrics)
        }
      }

      // LCP (Largest Contentful Paint)
      const lcpObserver = new PerformanceObserver((entryList) => {
        const entries = entryList.getEntries()
        const lastEntry = entries[entries.length - 1]
        metrics.largestContentfulPaint = lastEntry.startTime
        lcpObserver.disconnect()
        checkComplete()
      })
      lcpObserver.observe({ entryTypes: ['largest-contentful-paint'] })

      // FID (First Input Delay)
      const fidObserver = new PerformanceObserver((entryList) => {
        const entries = entryList.getEntries()
        const lastEntry = entries[entries.length - 1] as PerformanceEventTiming
        metrics.firstInputDelay = lastEntry.processingStart - lastEntry.startTime
        fidObserver.disconnect()
        checkComplete()
      })
      fidObserver.observe({ entryTypes: ['first-input'] })

      // CLS (Cumulative Layout Shift)
      let clsValue = 0
      const clsObserver = new PerformanceObserver((entryList) => {
        for (const entry of entryList.getEntries()) {
          if (!(entry as any).hadRecentInput) {
            clsValue += (entry as any).value
          }
        }
        metrics.cumulativeLayoutShift = clsValue
      })
      clsObserver.observe({ entryTypes: ['layout-shift'] })

      // 超时保护
      setTimeout(() => {
        lcpObserver.disconnect()
        fidObserver.disconnect()
        clsObserver.disconnect()
        metrics.cumulativeLayoutShift = clsValue
        resolve(metrics)
      }, 10000)
    })
  }

  // 获取内存使用情况
  const getMemoryMetrics = (): Partial<PerformanceMetrics> => {
    if (!enableMemoryMonitoring || !(performance as any).memory) {
      return {}
    }

    const memory = (performance as any).memory
    return {
      memoryUsage: memory.usedJSHeapSize / 1024 / 1024 // MB
    }
  }

  // 测量渲染时间
  const measureRenderTime = async (): Promise<number> => {
    const start = performance.now()
    await nextTick()
    return performance.now() - start
  }

  // 计算性能得分
  const calculatePerformanceScore = (metrics: Partial<PerformanceMetrics>): number => {
    const scores = []

    // FCP 得分
    if (metrics.firstContentfulPaint) {
      if (metrics.firstContentfulPaint <= PERFORMANCE_THRESHOLDS.firstContentfulPaint.good) {
        scores.push(100)
      } else if (metrics.firstContentfulPaint <= PERFORMANCE_THRESHOLDS.firstContentfulPaint.needs_improvement) {
        scores.push(75)
      } else {
        scores.push(50)
      }
    }

    // LCP 得分
    if (metrics.largestContentfulPaint) {
      if (metrics.largestContentfulPaint <= PERFORMANCE_THRESHOLDS.largestContentfulPaint.good) {
        scores.push(100)
      } else if (metrics.largestContentfulPaint <= PERFORMANCE_THRESHOLDS.largestContentfulPaint.needs_improvement) {
        scores.push(75)
      } else {
        scores.push(50)
      }
    }

    // FID 得分
    if (metrics.firstInputDelay !== undefined) {
      if (metrics.firstInputDelay <= PERFORMANCE_THRESHOLDS.firstInputDelay.good) {
        scores.push(100)
      } else if (metrics.firstInputDelay <= PERFORMANCE_THRESHOLDS.firstInputDelay.needs_improvement) {
        scores.push(75)
      } else {
        scores.push(50)
      }
    }

    // CLS 得分
    if (metrics.cumulativeLayoutShift !== undefined) {
      if (metrics.cumulativeLayoutShift <= PERFORMANCE_THRESHOLDS.cumulativeLayoutShift.good) {
        scores.push(100)
      } else if (metrics.cumulativeLayoutShift <= PERFORMANCE_THRESHOLDS.cumulativeLayoutShift.needs_improvement) {
        scores.push(75)
      } else {
        scores.push(50)
      }
    }

    return scores.length > 0 ? scores.reduce((a, b) => a + b, 0) / scores.length : 0
  }

  // 生成性能优化建议
  const generateRecommendations = (metrics: Partial<PerformanceMetrics>): string[] => {
    const recommendations: string[] = []

    if (metrics.firstContentfulPaint && metrics.firstContentfulPaint > PERFORMANCE_THRESHOLDS.firstContentfulPaint.needs_improvement) {
      recommendations.push('优化首次内容绘制时间：减少关键路径资源，使用资源预加载')
    }

    if (metrics.largestContentfulPaint && metrics.largestContentfulPaint > PERFORMANCE_THRESHOLDS.largestContentfulPaint.needs_improvement) {
      recommendations.push('优化最大内容绘制时间：优化图片加载，减少渲染阻塞资源')
    }

    if (metrics.firstInputDelay && metrics.firstInputDelay > PERFORMANCE_THRESHOLDS.firstInputDelay.needs_improvement) {
      recommendations.push('减少首次输入延迟：拆分长任务，使用 Web Worker')
    }

    if (metrics.cumulativeLayoutShift && metrics.cumulativeLayoutShift > PERFORMANCE_THRESHOLDS.cumulativeLayoutShift.needs_improvement) {
      recommendations.push('减少累积布局偏移：为图片和广告保留空间，避免动态注入内容')
    }

    if (metrics.memoryUsage && metrics.memoryUsage > 100) {
      recommendations.push('内存使用过高：检查内存泄漏，优化数据结构')
    }

    if (metrics.loadTime && metrics.loadTime > PERFORMANCE_THRESHOLDS.loadTime.needs_improvement) {
      recommendations.push('页面加载时间过长：启用缓存，压缩资源，使用 CDN')
    }

    return recommendations
  }

  // 开始性能监控
  const startMonitoring = async () => {
    if (isMonitoring.value) return

    isMonitoring.value = true

    // 收集初始指标
    const navigationMetrics = getNavigationMetrics()
    const paintMetrics = getPaintMetrics()
    const memoryMetrics = getMemoryMetrics()
    const webVitals = await getWebVitals()

    metrics.value = {
      ...navigationMetrics,
      ...paintMetrics,
      ...memoryMetrics,
      ...webVitals
    }

    // 计算性能得分和建议
    performanceScore.value = calculatePerformanceScore(metrics.value)
    recommendations.value = generateRecommendations(metrics.value)

    // 定期更新运行时指标
    if (reportInterval > 0) {
      monitoringInterval = window.setInterval(async () => {
        const memoryMetrics = getMemoryMetrics()
        const renderTime = await measureRenderTime()

        metrics.value = {
          ...metrics.value,
          ...memoryMetrics,
          renderTime
        }

        performanceScore.value = calculatePerformanceScore(metrics.value)
        recommendations.value = generateRecommendations(metrics.value)
      }, reportInterval)
    }
  }

  // 停止性能监控
  const stopMonitoring = () => {
    isMonitoring.value = false

    if (monitoringInterval) {
      clearInterval(monitoringInterval)
      monitoringInterval = null
    }

    if (performanceObserver) {
      performanceObserver.disconnect()
      performanceObserver = null
    }
  }

  // 手动收集性能指标
  const collectMetrics = async (): Promise<Partial<PerformanceMetrics>> => {
    const navigationMetrics = getNavigationMetrics()
    const paintMetrics = getPaintMetrics()
    const memoryMetrics = getMemoryMetrics()
    const renderTime = await measureRenderTime()

    return {
      ...navigationMetrics,
      ...paintMetrics,
      ...memoryMetrics,
      renderTime
    }
  }

  // 性能优化工具
  const optimizationTools = {
    // 图片懒加载
    enableImageLazyLoading: () => {
      const images = document.querySelectorAll('img[data-src]')
      const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            const img = entry.target as HTMLImageElement
            img.src = img.dataset.src || ''
            img.removeAttribute('data-src')
            observer.unobserve(img)
          }
        })
      })

      images.forEach(img => observer.observe(img))
    },

    // 预加载关键资源
    preloadCriticalResources: (resources: string[]) => {
      resources.forEach(resource => {
        const link = document.createElement('link')
        link.rel = 'preload'
        link.href = resource
        link.as = resource.includes('.css') ? 'style' : 
                  resource.includes('.js') ? 'script' : 'fetch'
        document.head.appendChild(link)
      })
    },

    // 延迟加载非关键资源
    deferNonCriticalResources: () => {
      const scripts = document.querySelectorAll('script[data-defer]')
      scripts.forEach(script => {
        const newScript = document.createElement('script')
        newScript.src = script.getAttribute('data-defer') || ''
        newScript.defer = true
        document.head.appendChild(newScript)
      })
    }
  }

  // 组件挂载时自动开始监控
  onMounted(() => {
    if (autoTrack) {
      // 延迟开始监控，确保页面完全加载
      setTimeout(startMonitoring, 1000)
    }
  })

  // 组件卸载时清理
  onUnmounted(() => {
    stopMonitoring()
  })

  return {
    // 状态
    metrics: computed(() => metrics.value),
    isMonitoring: computed(() => isMonitoring.value),
    performanceScore: computed(() => performanceScore.value),
    recommendations: computed(() => recommendations.value),

    // 方法
    startMonitoring,
    stopMonitoring,
    collectMetrics,
    calculatePerformanceScore,
    generateRecommendations,

    // 工具
    optimizationTools,

    // 常量
    PERFORMANCE_THRESHOLDS
  }
}

// 全局性能监控
let globalPerformanceData: Partial<PerformanceMetrics> = {}

export function useGlobalPerformance() {
  const updateGlobalMetrics = (metrics: Partial<PerformanceMetrics>) => {
    globalPerformanceData = { ...globalPerformanceData, ...metrics }
  }

  const getGlobalMetrics = () => globalPerformanceData

  const clearGlobalMetrics = () => {
    globalPerformanceData = {}
  }

  return {
    updateGlobalMetrics,
    getGlobalMetrics,
    clearGlobalMetrics,
    globalMetrics: computed(() => globalPerformanceData)
  }
}

// 性能调试工具
export function createPerformanceProfiler(name: string) {
  const measurements: Record<string, number[]> = {}

  const start = (label: string) => {
    performance.mark(`${name}-${label}-start`)
  }

  const end = (label: string) => {
    performance.mark(`${name}-${label}-end`)
    performance.measure(
      `${name}-${label}`,
      `${name}-${label}-start`,
      `${name}-${label}-end`
    )

    const measure = performance.getEntriesByName(`${name}-${label}`)[0]
    if (!measurements[label]) {
      measurements[label] = []
    }
    measurements[label].push(measure.duration)
  }

  const getResults = () => {
    return Object.entries(measurements).map(([label, durations]) => ({
      label,
      average: durations.reduce((a, b) => a + b, 0) / durations.length,
      min: Math.min(...durations),
      max: Math.max(...durations),
      count: durations.length
    }))
  }

  const clear = () => {
    Object.keys(measurements).forEach(label => {
      measurements[label] = []
    })
    performance.clearMarks()
    performance.clearMeasures()
  }

  return {
    start,
    end,
    getResults,
    clear
  }
}