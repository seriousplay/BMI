/**
 * 移动端性能优化工具集
 * 为PBL项目制学习平台提供移动端优化功能
 */

// 设备信息接口
export interface DeviceInfo {
  isMobile: boolean
  isTablet: boolean
  isDesktop: boolean
  screenWidth: number
  screenHeight: number
  pixelRatio: number
  touchSupport: boolean
  orientation: 'portrait' | 'landscape'
  os: 'ios' | 'android' | 'unknown'
}

// 性能指标接口
export interface PerformanceMetrics {
  loadTime: number
  fcp: number // First Contentful Paint
  lcp: number // Largest Contentful Paint
  fid: number // First Input Delay
  cls: number // Cumulative Layout Shift
  memoryUsage: number
  networkType: string
}

// 触摸事件优化配置
export interface TouchConfig {
  passive: boolean
  preventDefault: boolean
  debounceTime: number
  throttleTime: number
}

/**
 * 设备检测工具
 */
export class DeviceDetector {
  private static instance: DeviceDetector
  
  public static getInstance(): DeviceDetector {
    if (!DeviceDetector.instance) {
      DeviceDetector.instance = new DeviceDetector()
    }
    return DeviceDetector.instance
  }
  
  /**
   * 获取设备信息
   */
  public getDeviceInfo(): DeviceInfo {
    const ua = navigator.userAgent.toLowerCase()
    const screenWidth = window.screen.width
    const screenHeight = window.screen.height
    
    return {
      isMobile: this.isMobile(),
      isTablet: this.isTablet(),
      isDesktop: this.isDesktop(),
      screenWidth,
      screenHeight,
      pixelRatio: window.devicePixelRatio || 1,
      touchSupport: 'ontouchstart' in window,
      orientation: screenWidth > screenHeight ? 'landscape' : 'portrait',
      os: this.getOS()
    }
  }
  
  private isMobile(): boolean {
    return /android|webos|iphone|ipod|blackberry|iemobile|opera mini/i.test(navigator.userAgent)
  }
  
  private isTablet(): boolean {
    return /ipad|tablet|(android(?!.*mobile))/i.test(navigator.userAgent)
  }
  
  private isDesktop(): boolean {
    return !this.isMobile() && !this.isTablet()
  }
  
  private getOS(): 'ios' | 'android' | 'unknown' {
    const ua = navigator.userAgent.toLowerCase()
    if (/iphone|ipad|ipod/i.test(ua)) return 'ios'
    if (/android/i.test(ua)) return 'android'
    return 'unknown'
  }
}

/**
 * 性能监控工具
 */
export class PerformanceMonitor {
  private static instance: PerformanceMonitor
  private observers: Map<string, PerformanceObserver> = new Map()
  
  public static getInstance(): PerformanceMonitor {
    if (!PerformanceMonitor.instance) {
      PerformanceMonitor.instance = new PerformanceMonitor()
    }
    return PerformanceMonitor.instance
  }
  
  /**
   * 获取性能指标
   */
  public getMetrics(): Promise<PerformanceMetrics> {
    return new Promise((resolve) => {
      const metrics: Partial<PerformanceMetrics> = {}
      
      // 获取导航时间
      const navigation = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming
      if (navigation) {
        metrics.loadTime = navigation.loadEventEnd - navigation.loadEventStart
      }
      
      // 获取Paint指标
      const paintEntries = performance.getEntriesByType('paint')
      paintEntries.forEach(entry => {
        if (entry.name === 'first-contentful-paint') {
          metrics.fcp = entry.startTime
        }
      })
      
      // 获取内存使用情况
      if ('memory' in performance) {
        const memory = (performance as any).memory
        metrics.memoryUsage = memory.usedJSHeapSize / 1024 / 1024 // MB
      }
      
      // 获取网络类型
      if ('connection' in navigator) {
        const connection = (navigator as any).connection
        metrics.networkType = connection.effectiveType || 'unknown'
      }
      
      // 使用PerformanceObserver获取其他指标
      this.observeLCP((lcp) => {
        metrics.lcp = lcp
        this.observeFID((fid) => {
          metrics.fid = fid
          this.observeCLS((cls) => {
            metrics.cls = cls
            resolve(metrics as PerformanceMetrics)
          })
        })
      })
    })
  }
  
  private observeLCP(callback: (value: number) => void): void {
    if ('PerformanceObserver' in window) {
      const observer = new PerformanceObserver((entryList) => {
        const entries = entryList.getEntries()
        const lastEntry = entries[entries.length - 1]
        callback(lastEntry.startTime)
      })
      observer.observe({ type: 'largest-contentful-paint', buffered: true })
      this.observers.set('lcp', observer)
    }
  }
  
  private observeFID(callback: (value: number) => void): void {
    if ('PerformanceObserver' in window) {
      const observer = new PerformanceObserver((entryList) => {
        const entries = entryList.getEntries()
        entries.forEach(entry => {
          callback(entry.processingStart - entry.startTime)
        })
      })
      observer.observe({ type: 'first-input', buffered: true })
      this.observers.set('fid', observer)
    } else {
      callback(0)
    }
  }
  
  private observeCLS(callback: (value: number) => void): void {
    if ('PerformanceObserver' in window) {
      let clsValue = 0
      const observer = new PerformanceObserver((entryList) => {
        for (const entry of entryList.getEntries()) {
          if (!(entry as any).hadRecentInput) {
            clsValue += (entry as any).value
          }
        }
        callback(clsValue)
      })
      observer.observe({ type: 'layout-shift', buffered: true })
      this.observers.set('cls', observer)
    } else {
      callback(0)
    }
  }
  
  /**
   * 停止所有性能监控
   */
  public disconnect(): void {
    this.observers.forEach(observer => observer.disconnect())
    this.observers.clear()
  }
}

/**
 * 触摸事件优化器
 */
export class TouchOptimizer {
  private static instance: TouchOptimizer
  private debounceTimers: Map<string, number> = new Map()
  private throttleTimers: Map<string, number> = new Map()
  
  public static getInstance(): TouchOptimizer {
    if (!TouchOptimizer.instance) {
      TouchOptimizer.instance = new TouchOptimizer()
    }
    return TouchOptimizer.instance
  }
  
  /**
   * 防抖处理
   */
  public debounce<T extends (...args: any[]) => any>(
    func: T,
    delay: number,
    key: string = 'default'
  ): T {
    return ((...args: Parameters<T>) => {
      const timerId = this.debounceTimers.get(key)
      if (timerId) {
        clearTimeout(timerId)
      }
      
      const newTimerId = setTimeout(() => {
        func.apply(this, args)
        this.debounceTimers.delete(key)
      }, delay)
      
      this.debounceTimers.set(key, newTimerId)
    }) as T
  }
  
  /**
   * 节流处理
   */
  public throttle<T extends (...args: any[]) => any>(
    func: T,
    delay: number,
    key: string = 'default'
  ): T {
    return ((...args: Parameters<T>) => {
      const timerId = this.throttleTimers.get(key)
      if (timerId) {
        return
      }
      
      func.apply(this, args)
      const newTimerId = setTimeout(() => {
        this.throttleTimers.delete(key)
      }, delay)
      
      this.throttleTimers.set(key, newTimerId)
    }) as T
  }
  
  /**
   * 添加优化的触摸事件监听器
   */
  public addTouchListener(
    element: HTMLElement,
    eventType: string,
    handler: (event: TouchEvent) => void,
    config: Partial<TouchConfig> = {}
  ): () => void {
    const defaultConfig: TouchConfig = {
      passive: true,
      preventDefault: false,
      debounceTime: 0,
      throttleTime: 0
    }
    
    const finalConfig = { ...defaultConfig, ...config }
    let optimizedHandler = handler
    
    // 应用防抖
    if (finalConfig.debounceTime > 0) {
      optimizedHandler = this.debounce(handler, finalConfig.debounceTime, `${eventType}-${element.id}`)
    }
    
    // 应用节流
    if (finalConfig.throttleTime > 0) {
      optimizedHandler = this.throttle(handler, finalConfig.throttleTime, `${eventType}-${element.id}`)
    }
    
    // 包装事件处理器
    const wrappedHandler = (event: TouchEvent) => {
      if (finalConfig.preventDefault) {
        event.preventDefault()
      }
      optimizedHandler(event)
    }
    
    // 添加事件监听器
    element.addEventListener(eventType, wrappedHandler, {
      passive: finalConfig.passive
    })
    
    // 返回清理函数
    return () => {
      element.removeEventListener(eventType, wrappedHandler)
    }
  }
}

/**
 * 图片懒加载优化器
 */
export class ImageOptimizer {
  private static instance: ImageOptimizer
  private observer: IntersectionObserver | null = null
  
  public static getInstance(): ImageOptimizer {
    if (!ImageOptimizer.instance) {
      ImageOptimizer.instance = new ImageOptimizer()
    }
    return ImageOptimizer.instance
  }
  
  /**
   * 初始化懒加载
   */
  public initLazyLoading(): void {
    if ('IntersectionObserver' in window) {
      this.observer = new IntersectionObserver(
        (entries) => {
          entries.forEach(entry => {
            if (entry.isIntersecting) {
              const img = entry.target as HTMLImageElement
              const src = img.dataset.src
              if (src) {
                img.src = src
                img.removeAttribute('data-src')
                this.observer?.unobserve(img)
              }
            }
          })
        },
        {
          rootMargin: '50px'
        }
      )
    }
  }
  
  /**
   * 添加懒加载图片
   */
  public addLazyImage(img: HTMLImageElement): void {
    if (this.observer) {
      this.observer.observe(img)
    }
  }
  
  /**
   * 根据设备优化图片尺寸
   */
  public getOptimizedImageSrc(baseSrc: string, width: number, height: number): string {
    const deviceInfo = DeviceDetector.getInstance().getDeviceInfo()
    const pixelRatio = deviceInfo.pixelRatio
    
    // 根据像素密度调整图片尺寸
    const optimizedWidth = Math.ceil(width * pixelRatio)
    const optimizedHeight = Math.ceil(height * pixelRatio)
    
    // 对于高密度屏幕，可以使用2x图片
    if (pixelRatio > 1.5) {
      return baseSrc.replace(/\.(jpg|jpeg|png|webp)$/i, '@2x.$1')
    }
    
    return baseSrc
  }
}

/**
 * 内存优化器
 */
export class MemoryOptimizer {
  private static instance: MemoryOptimizer
  private cleanupTasks: Array<() => void> = []
  
  public static getInstance(): MemoryOptimizer {
    if (!MemoryOptimizer.instance) {
      MemoryOptimizer.instance = new MemoryOptimizer()
    }
    return MemoryOptimizer.instance
  }
  
  /**
   * 注册清理任务
   */
  public registerCleanupTask(task: () => void): void {
    this.cleanupTasks.push(task)
  }
  
  /**
   * 执行内存清理
   */
  public cleanup(): void {
    this.cleanupTasks.forEach(task => {
      try {
        task()
      } catch (error) {
        console.warn('Cleanup task failed:', error)
      }
    })
    this.cleanupTasks = []
    
    // 触发垃圾回收（如果支持）
    if ((window as any).gc) {
      (window as any).gc()
    }
  }
  
  /**
   * 监控内存使用情况
   */
  public getMemoryUsage(): number {
    if ('memory' in performance) {
      const memory = (performance as any).memory
      return memory.usedJSHeapSize / 1024 / 1024 // MB
    }
    return 0
  }
}

/**
 * 网络优化器
 */
export class NetworkOptimizer {
  private static instance: NetworkOptimizer
  
  public static getInstance(): NetworkOptimizer {
    if (!NetworkOptimizer.instance) {
      NetworkOptimizer.instance = new NetworkOptimizer()
    }
    return NetworkOptimizer.instance
  }
  
  /**
   * 获取网络状态
   */
  public getNetworkInfo(): {
    online: boolean
    effectiveType?: string
    downlink?: number
    rtt?: number
  } {
    const info = {
      online: navigator.onLine
    }
    
    if ('connection' in navigator) {
      const connection = (navigator as any).connection
      return {
        ...info,
        effectiveType: connection.effectiveType,
        downlink: connection.downlink,
        rtt: connection.rtt
      }
    }
    
    return info
  }
  
  /**
   * 根据网络状况调整请求策略
   */
  public getOptimizedRequestConfig(): {
    timeout: number
    retries: number
    batchSize: number
  } {
    const networkInfo = this.getNetworkInfo()
    
    // 根据网络类型调整配置
    switch (networkInfo.effectiveType) {
      case 'slow-2g':
      case '2g':
        return {
          timeout: 10000,
          retries: 3,
          batchSize: 1
        }
      case '3g':
        return {
          timeout: 5000,
          retries: 2,
          batchSize: 3
        }
      case '4g':
      default:
        return {
          timeout: 3000,
          retries: 1,
          batchSize: 5
        }
    }
  }
}

/**
 * 移动端优化管理器
 */
export class MobileOptimizationManager {
  private static instance: MobileOptimizationManager
  private isInitialized = false
  
  public static getInstance(): MobileOptimizationManager {
    if (!MobileOptimizationManager.instance) {
      MobileOptimizationManager.instance = new MobileOptimizationManager()
    }
    return MobileOptimizationManager.instance
  }
  
  /**
   * 初始化所有优化功能
   */
  public init(): void {
    if (this.isInitialized) return
    
    // 初始化图片懒加载
    ImageOptimizer.getInstance().initLazyLoading()
    
    // 注册页面可见性变化事件
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        // 页面隐藏时清理内存
        MemoryOptimizer.getInstance().cleanup()
      }
    })
    
    // 注册内存警告事件
    window.addEventListener('beforeunload', () => {
      MemoryOptimizer.getInstance().cleanup()
      PerformanceMonitor.getInstance().disconnect()
    })
    
    this.isInitialized = true
  }
  
  /**
   * 获取所有优化工具实例
   */
  public getOptimizers() {
    return {
      device: DeviceDetector.getInstance(),
      performance: PerformanceMonitor.getInstance(),
      touch: TouchOptimizer.getInstance(),
      image: ImageOptimizer.getInstance(),
      memory: MemoryOptimizer.getInstance(),
      network: NetworkOptimizer.getInstance()
    }
  }
}

// 导出单例实例
export const mobileOptimizer = MobileOptimizationManager.getInstance()
export const deviceDetector = DeviceDetector.getInstance()
export const performanceMonitor = PerformanceMonitor.getInstance()
export const touchOptimizer = TouchOptimizer.getInstance()
export const imageOptimizer = ImageOptimizer.getInstance()
export const memoryOptimizer = MemoryOptimizer.getInstance()
export const networkOptimizer = NetworkOptimizer.getInstance()

// 自动初始化
if (typeof window !== 'undefined') {
  // 在下一个tick初始化，确保DOM准备就绪
  setTimeout(() => {
    mobileOptimizer.init()
  }, 0)
}