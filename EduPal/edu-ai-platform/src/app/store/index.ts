// 导出所有的store
export { useAuthStore } from './authStore';
export { useToolStore } from './toolStore';
export { useUIStore } from './uiStore';

// 导出类型
export type { AuthState, User } from './authStore';
export type { ToolState, Tool, ToolCategory, ToolResult } from './toolStore';
export type { UIState, Theme, NotificationItem } from './uiStore';

// 持久化配置
export const persistConfig = {
  name: 'edu-ai-storage',
  version: 1,
  partialize: (state: any) => ({
    // 只持久化必要的状态
    theme: state.theme,
    sidebarCollapsed: state.sidebarCollapsed,
    language: state.language,
  }),
};

// 重置所有store的方法
export const resetAllStores = () => {
  // 这里可以添加重置所有store的逻辑
  localStorage.clear();
  sessionStorage.clear();
  window.location.reload();
};