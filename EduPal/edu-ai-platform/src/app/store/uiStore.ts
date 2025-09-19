import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import { message, notification } from 'antd';

// 主题类型
export type Theme = 'light' | 'dark' | 'auto';

// 语言类型  
export type Language = 'zh-CN' | 'en-US';

// 通知项类型
export interface NotificationItem {
  id: string;
  type: 'success' | 'info' | 'warning' | 'error';
  title: string;
  message: string;
  duration?: number;
  read: boolean;
  createdAt: string;
  actions?: Array<{
    label: string;
    action: () => void;
    type?: 'primary' | 'default';
  }>;
}

// 面包屑项
export interface BreadcrumbItem {
  title: string;
  path?: string;
  icon?: string;
}

// 页面加载状态
export interface LoadingState {
  [key: string]: boolean;
}

// UI状态接口
export interface UIState {
  // 主题和样式
  theme: Theme;
  language: Language;
  primaryColor: string;
  
  // 布局状态
  sidebarCollapsed: boolean;
  sidebarWidth: number;
  headerHeight: number;
  footerVisible: boolean;
  
  // 页面状态
  pageTitle: string;
  breadcrumbs: BreadcrumbItem[];
  loadingStates: LoadingState;
  
  // 通知和消息
  notifications: NotificationItem[];
  unreadCount: number;
  
  // 模态框和抽屉
  modals: {
    [key: string]: {
      visible: boolean;
      data?: any;
      loading?: boolean;
    };
  };
  
  drawers: {
    [key: string]: {
      visible: boolean;
      data?: any;
      placement?: 'top' | 'right' | 'bottom' | 'left';
    };
  };
  
  // 设备和屏幕信息
  isMobile: boolean;
  screenSize: 'xs' | 'sm' | 'md' | 'lg' | 'xl' | 'xxl';
  
  // 用户偏好
  preferences: {
    animationsEnabled: boolean;
    soundEnabled: boolean;
    compactMode: boolean;
    showTips: boolean;
    autoSave: boolean;
  };

  // 操作方法
  setTheme: (theme: Theme) => void;
  setLanguage: (language: Language) => void;
  setPrimaryColor: (color: string) => void;
  
  // 布局控制
  toggleSidebar: () => void;
  setSidebarCollapsed: (collapsed: boolean) => void;
  setSidebarWidth: (width: number) => void;
  setFooterVisible: (visible: boolean) => void;
  
  // 页面状态
  setPageTitle: (title: string) => void;
  setBreadcrumbs: (breadcrumbs: BreadcrumbItem[]) => void;
  setLoading: (key: string, loading: boolean) => void;
  
  // 通知管理
  addNotification: (notification: Omit<NotificationItem, 'id' | 'createdAt' | 'read'>) => void;
  markAsRead: (id: string) => void;
  markAllAsRead: () => void;
  removeNotification: (id: string) => void;
  clearAllNotifications: () => void;
  
  // 模态框控制
  showModal: (key: string, data?: any) => void;
  hideModal: (key: string) => void;
  setModalLoading: (key: string, loading: boolean) => void;
  
  // 抽屉控制
  showDrawer: (key: string, data?: any, placement?: 'top' | 'right' | 'bottom' | 'left') => void;
  hideDrawer: (key: string) => void;
  
  // 响应式处理
  updateScreenSize: () => void;
  
  // 偏好设置
  updatePreferences: (preferences: Partial<UIState['preferences']>) => void;
  
  // 实用方法
  showMessage: (content: string, type?: 'success' | 'error' | 'info' | 'warning') => void;
  showNotification: (config: {
    type: 'success' | 'info' | 'warning' | 'error';
    message: string;
    description?: string;
    duration?: number;
  }) => void;
}

// 获取屏幕尺寸
const getScreenSize = (): UIState['screenSize'] => {
  const width = window.innerWidth;
  if (width < 576) return 'xs';
  if (width < 768) return 'sm';
  if (width < 992) return 'md';
  if (width < 1200) return 'lg';
  if (width < 1600) return 'xl';
  return 'xxl';
};

// 判断是否为移动设备
const getIsMobile = (): boolean => {
  return window.innerWidth < 768;
};

// 创建UI状态管理
export const useUIStore = create<UIState>()(
  persist(
    (set, get) => ({
      // 初始状态
      theme: 'light',
      language: 'zh-CN',
      primaryColor: '#1890ff',
      
      sidebarCollapsed: false,
      sidebarWidth: 240,
      headerHeight: 64,
      footerVisible: true,
      
      pageTitle: 'EduAI 平台',
      breadcrumbs: [],
      loadingStates: {},
      
      notifications: [],
      unreadCount: 0,
      
      modals: {},
      drawers: {},
      
      isMobile: getIsMobile(),
      screenSize: getScreenSize(),
      
      preferences: {
        animationsEnabled: true,
        soundEnabled: false,
        compactMode: false,
        showTips: true,
        autoSave: true,
      },

      // 主题控制
      setTheme: (theme) => {
        set({ theme });
        document.body.className = `theme-${theme}`;
      },

      setLanguage: (language) => {
        set({ language });
        // 这里可以触发i18n语言切换
      },

      setPrimaryColor: (primaryColor) => {
        set({ primaryColor });
        // 动态修改CSS变量
        document.documentElement.style.setProperty('--primary-color', primaryColor);
      },

      // 侧边栏控制
      toggleSidebar: () => {
        set(state => ({ sidebarCollapsed: !state.sidebarCollapsed }));
      },

      setSidebarCollapsed: (collapsed) => {
        set({ sidebarCollapsed: collapsed });
      },

      setSidebarWidth: (width) => {
        set({ sidebarWidth: Math.max(200, Math.min(400, width)) });
      },

      setFooterVisible: (visible) => {
        set({ footerVisible: visible });
      },

      // 页面状态
      setPageTitle: (title) => {
        set({ pageTitle: title });
        document.title = `${title} - EduAI 平台`;
      },

      setBreadcrumbs: (breadcrumbs) => {
        set({ breadcrumbs });
      },

      setLoading: (key, loading) => {
        set(state => ({
          loadingStates: {
            ...state.loadingStates,
            [key]: loading,
          },
        }));
      },

      // 通知管理
      addNotification: (notificationData) => {
        const newNotification: NotificationItem = {
          ...notificationData,
          id: Date.now().toString() + Math.random().toString(36).substr(2, 9),
          read: false,
          createdAt: new Date().toISOString(),
        };

        set(state => ({
          notifications: [newNotification, ...state.notifications],
          unreadCount: state.unreadCount + 1,
        }));

        // 显示Ant Design通知
        notification[newNotification.type]({
          message: newNotification.title,
          description: newNotification.message,
          duration: newNotification.duration || 4.5,
        });
      },

      markAsRead: (id) => {
        set(state => {
          const notification = state.notifications.find(n => n.id === id);
          if (!notification || notification.read) return state;

          return {
            notifications: state.notifications.map(n =>
              n.id === id ? { ...n, read: true } : n
            ),
            unreadCount: Math.max(0, state.unreadCount - 1),
          };
        });
      },

      markAllAsRead: () => {
        set(state => ({
          notifications: state.notifications.map(n => ({ ...n, read: true })),
          unreadCount: 0,
        }));
      },

      removeNotification: (id) => {
        set(state => {
          const notification = state.notifications.find(n => n.id === id);
          const wasUnread = notification && !notification.read;

          return {
            notifications: state.notifications.filter(n => n.id !== id),
            unreadCount: wasUnread ? Math.max(0, state.unreadCount - 1) : state.unreadCount,
          };
        });
      },

      clearAllNotifications: () => {
        set({ notifications: [], unreadCount: 0 });
      },

      // 模态框控制
      showModal: (key, data) => {
        set(state => ({
          modals: {
            ...state.modals,
            [key]: {
              visible: true,
              data,
              loading: false,
            },
          },
        }));
      },

      hideModal: (key) => {
        set(state => ({
          modals: {
            ...state.modals,
            [key]: {
              ...state.modals[key],
              visible: false,
            },
          },
        }));
      },

      setModalLoading: (key, loading) => {
        set(state => ({
          modals: {
            ...state.modals,
            [key]: {
              ...state.modals[key],
              loading,
            },
          },
        }));
      },

      // 抽屉控制
      showDrawer: (key, data, placement = 'right') => {
        set(state => ({
          drawers: {
            ...state.drawers,
            [key]: {
              visible: true,
              data,
              placement,
            },
          },
        }));
      },

      hideDrawer: (key) => {
        set(state => ({
          drawers: {
            ...state.drawers,
            [key]: {
              ...state.drawers[key],
              visible: false,
            },
          },
        }));
      },

      // 响应式处理
      updateScreenSize: () => {
        const isMobile = getIsMobile();
        const screenSize = getScreenSize();
        
        set(state => {
          // 自动折叠侧边栏在移动设备上
          const shouldCollapse = isMobile && !state.sidebarCollapsed;
          
          return {
            isMobile,
            screenSize,
            sidebarCollapsed: shouldCollapse || state.sidebarCollapsed,
          };
        });
      },

      // 偏好设置
      updatePreferences: (newPreferences) => {
        set(state => ({
          preferences: {
            ...state.preferences,
            ...newPreferences,
          },
        }));
      },

      // 实用方法
      showMessage: (content, type = 'info') => {
        message[type](content);
      },

      showNotification: (config) => {
        notification[config.type]({
          message: config.message,
          description: config.description,
          duration: config.duration || 4.5,
        });
      },
    }),
    {
      name: 'ui-storage',
      storage: createJSONStorage(() => localStorage),
      // 只持久化需要的字段
      partialize: (state) => ({
        theme: state.theme,
        language: state.language,
        primaryColor: state.primaryColor,
        sidebarCollapsed: state.sidebarCollapsed,
        sidebarWidth: state.sidebarWidth,
        footerVisible: state.footerVisible,
        preferences: state.preferences,
      }),
    }
  )
);

// 监听窗口大小变化
if (typeof window !== 'undefined') {
  window.addEventListener('resize', () => {
    useUIStore.getState().updateScreenSize();
  });
}