/**
 * 响应式设计组合式函数
 * 提供响应式断点检测、设备类型识别和自适应布局工具
 */

import { ref, computed, onMounted, onUnmounted } from 'vue'

// 断点定义
export const BREAKPOINTS = {
  xs: 0,     // 手机竖屏
  sm: 576,   // 手机横屏
  md: 768,   // 平板竖屏
  lg: 992,   // 平板横屏 / 小笔记本
  xl: 1200,  // 桌面
  xxl: 1600  // 大桌面
} as const

export type BreakpointKey = keyof typeof BREAKPOINTS
export type DeviceType = 'mobile' | 'tablet' | 'desktop'
export type Orientation = 'portrait' | 'landscape'

interface ResponsiveState {
  width: number
  height: number
  breakpoint: BreakpointKey
  device: DeviceType
  orientation: Orientation
  isMobile: boolean
  isTablet: boolean
  isDesktop: boolean
  isTouchDevice: boolean
}

// 全局状态
let globalState: ResponsiveState | null = null
let listeners: Array<() => void> = []

function updateGlobalState() {
  const width = window.innerWidth
  const height = window.innerHeight
  
  // 确定当前断点
  let breakpoint: BreakpointKey = 'xs'
  for (const [key, value] of Object.entries(BREAKPOINTS)) {
    if (width >= value) {
      breakpoint = key as BreakpointKey
    }
  }
  
  // 确定设备类型
  let device: DeviceType = 'mobile'
  if (width >= BREAKPOINTS.lg) {
    device = 'desktop'
  } else if (width >= BREAKPOINTS.md) {
    device = 'tablet'
  }
  
  // 确定屏幕方向
  const orientation: Orientation = width > height ? 'landscape' : 'portrait'
  
  // 检测触摸设备
  const isTouchDevice = 'ontouchstart' in window || navigator.maxTouchPoints > 0
  
  globalState = {
    width,
    height,
    breakpoint,
    device,
    orientation,
    isMobile: device === 'mobile',
    isTablet: device === 'tablet',
    isDesktop: device === 'desktop',
    isTouchDevice
  }
  
  // 通知所有监听器
  listeners.forEach(listener => listener())
}

function initializeGlobalState() {
  if (!globalState) {
    updateGlobalState()
    window.addEventListener('resize', updateGlobalState)
    window.addEventListener('orientationchange', () => {
      // 延迟更新以确保orientation change完成
      setTimeout(updateGlobalState, 100)
    })
  }
}

export function useResponsive() {
  // 响应式状态
  const state = ref<ResponsiveState>({
    width: 0,
    height: 0,
    breakpoint: 'xs',
    device: 'mobile',
    orientation: 'portrait',
    isMobile: true,
    isTablet: false,
    isDesktop: false,
    isTouchDevice: false
  })
  
  // 更新本地状态
  const updateLocalState = () => {
    if (globalState) {
      state.value = { ...globalState }
    }
  }
  
  onMounted(() => {
    initializeGlobalState()
    updateLocalState()
    listeners.push(updateLocalState)
  })
  
  onUnmounted(() => {
    const index = listeners.indexOf(updateLocalState)
    if (index > -1) {
      listeners.splice(index, 1)
    }
  })
  
  // 计算属性
  const currentBreakpoint = computed(() => state.value.breakpoint)
  const deviceType = computed(() => state.value.device)
  const screenSize = computed(() => ({
    width: state.value.width,
    height: state.value.height
  }))
  
  // 断点检测函数
  const isBreakpoint = (bp: BreakpointKey) => {
    return computed(() => state.value.breakpoint === bp)
  }
  
  const isAboveBreakpoint = (bp: BreakpointKey) => {
    return computed(() => state.value.width >= BREAKPOINTS[bp])
  }
  
  const isBelowBreakpoint = (bp: BreakpointKey) => {
    return computed(() => state.value.width < BREAKPOINTS[bp])
  }
  
  // 设备检测
  const isMobile = computed(() => state.value.isMobile)
  const isTablet = computed(() => state.value.isTablet)
  const isDesktop = computed(() => state.value.isDesktop)
  const isTouchDevice = computed(() => state.value.isTouchDevice)
  
  // 方向检测
  const isPortrait = computed(() => state.value.orientation === 'portrait')
  const isLandscape = computed(() => state.value.orientation === 'landscape')
  
  // 响应式布局工具
  const getResponsiveValue = <T>(values: Partial<Record<BreakpointKey, T>>): T | undefined => {
    const bp = state.value.breakpoint
    const orderedBreakpoints: BreakpointKey[] = ['xxl', 'xl', 'lg', 'md', 'sm', 'xs']
    
    // 从当前断点开始向下查找
    for (let i = orderedBreakpoints.indexOf(bp); i < orderedBreakpoints.length; i++) {
      const key = orderedBreakpoints[i]
      if (values[key] !== undefined) {
        return values[key]
      }
    }
    
    return undefined
  }
  
  // 网格列数计算
  const getGridColumns = (config: Partial<Record<BreakpointKey, number>> = {}) => {
    return computed(() => {
      const defaultConfig = {
        xs: 1,
        sm: 2,
        md: 3,
        lg: 4,
        xl: 5,
        xxl: 6
      }
      const mergedConfig = { ...defaultConfig, ...config }
      return getResponsiveValue(mergedConfig) || 1
    })
  }
  
  // 容器最大宽度
  const getMaxWidth = () => {
    return computed(() => {
      const bp = state.value.breakpoint
      const maxWidths = {
        xs: '100%',
        sm: '540px',
        md: '720px',
        lg: '960px',
        xl: '1140px',
        xxl: '1320px'
      }
      return maxWidths[bp]
    })
  }
  
  // 间距工具
  const getSpacing = (config: Partial<Record<DeviceType, string>> = {}) => {
    return computed(() => {
      const defaultConfig = {
        mobile: '12px',
        tablet: '16px',
        desktop: '24px'
      }
      const mergedConfig = { ...defaultConfig, ...config }
      return mergedConfig[state.value.device]
    })
  }
  
  // 字体大小工具
  const getFontSize = (config: Partial<Record<DeviceType, string>> = {}) => {
    return computed(() => {
      const defaultConfig = {
        mobile: '14px',
        tablet: '16px',
        desktop: '16px'
      }
      const mergedConfig = { ...defaultConfig, ...config }
      return mergedConfig[state.value.device]
    })
  }
  
  // 侧边栏行为
  const getSidebarBehavior = () => {
    return computed(() => {
      if (state.value.isMobile) {
        return 'overlay' // 移动端使用覆盖模式
      } else if (state.value.isTablet) {
        return 'push' // 平板使用推拉模式
      } else {
        return 'static' // 桌面端固定显示
      }
    })
  }
  
  // 表格显示模式
  const getTableMode = () => {
    return computed(() => {
      if (state.value.isMobile) {
        return 'card' // 移动端使用卡片模式
      } else if (state.value.isTablet) {
        return 'responsive' // 平板使用响应式模式
      } else {
        return 'table' // 桌面端使用标准表格
      }
    })
  }
  
  // 对话框行为
  const getDialogBehavior = () => {
    return computed(() => ({
      fullscreen: state.value.isMobile,
      width: state.value.isMobile ? '100vw' : 
             state.value.isTablet ? '80vw' : '600px',
      maxHeight: state.value.isMobile ? '100vh' : '80vh'
    }))
  }
  
  return {
    // 状态
    state: computed(() => state.value),
    currentBreakpoint,
    deviceType,
    screenSize,
    
    // 断点检测
    isBreakpoint,
    isAboveBreakpoint,
    isBelowBreakpoint,
    
    // 设备检测
    isMobile,
    isTablet,
    isDesktop,
    isTouchDevice,
    
    // 方向检测
    isPortrait,
    isLandscape,
    
    // 工具函数
    getResponsiveValue,
    getGridColumns,
    getMaxWidth,
    getSpacing,
    getFontSize,
    getSidebarBehavior,
    getTableMode,
    getDialogBehavior,
    
    // 常量
    BREAKPOINTS
  }
}

// CSS-in-JS 样式生成器
export function generateResponsiveStyles(
  config: Partial<Record<BreakpointKey, Record<string, string>>>
) {
  let styles = ''
  
  Object.entries(config).forEach(([bp, rules]) => {
    const minWidth = BREAKPOINTS[bp as BreakpointKey]
    const mediaQuery = minWidth > 0 ? `@media (min-width: ${minWidth}px)` : ''
    
    const ruleString = Object.entries(rules)
      .map(([property, value]) => `${property}: ${value};`)
      .join(' ')
    
    if (mediaQuery) {
      styles += `${mediaQuery} { ${ruleString} }`
    } else {
      styles += ruleString
    }
  })
  
  return styles
}

// 预定义的响应式类名生成器
export function generateResponsiveClasses(
  prefix: string,
  values: Partial<Record<BreakpointKey, string>>
): string {
  return Object.entries(values)
    .map(([bp, value]) => `${prefix}-${bp}-${value}`)
    .join(' ')
}

// 辅助类型
export type ResponsiveConfig<T> = Partial<Record<BreakpointKey, T>>
export type DeviceConfig<T> = Partial<Record<DeviceType, T>>