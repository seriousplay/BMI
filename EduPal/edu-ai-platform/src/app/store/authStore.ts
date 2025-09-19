import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import { message } from 'antd';
import { authService } from '@/services/authService';

// 用户类型定义
export interface User {
  id: string;
  username: string;
  email: string;
  avatar?: string;
  role: 'admin' | 'teacher' | 'student';
  status: 'active' | 'inactive' | 'banned';
  profile: {
    firstName?: string;
    lastName?: string;
    phone?: string;
    bio?: string;
    organization?: string;
    location?: string;
  };
  preferences: {
    language: 'zh-CN' | 'en-US';
    theme: 'light' | 'dark';
    notifications: {
      email: boolean;
      push: boolean;
      system: boolean;
    };
  };
  subscription: {
    plan: 'free' | 'pro' | 'enterprise';
    expiresAt?: string;
    features: string[];
  };
  createdAt: string;
  updatedAt: string;
  lastLoginAt?: string;
}

// 登录请求参数
export interface LoginCredentials {
  email: string;
  password: string;
  remember?: boolean;
}

// 注册请求参数
export interface RegisterData {
  username: string;
  email: string;
  password: string;
  confirmPassword: string;
  role: 'teacher' | 'student';
  inviteCode?: string;
}

// 认证状态接口
export interface AuthState {
  // 状态
  user: User | null;
  token: string | null;
  refreshToken: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;

  // 操作方法
  login: (credentials: LoginCredentials) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  logout: () => void;
  refreshAuth: () => Promise<void>;
  checkAuthStatus: () => Promise<void>;
  updateProfile: (profile: Partial<User['profile']>) => Promise<void>;
  updatePreferences: (preferences: Partial<User['preferences']>) => Promise<void>;
  changePassword: (currentPassword: string, newPassword: string) => Promise<void>;
  resetPassword: (email: string) => Promise<void>;
  clearError: () => void;
}


// 创建认证store
export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      // 初始状态
      user: null,
      token: null,
      refreshToken: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,

      // 登录
      login: async (credentials: LoginCredentials) => {
        set({ isLoading: true, error: null });
        try {
          const response = await authService.login(credentials);
          set({
            user: response.user,
            token: response.token,
            refreshToken: response.refreshToken,
            isAuthenticated: true,
            isLoading: false,
          });
          message.success('登录成功');
        } catch (error) {
          const errorMessage = error instanceof Error ? error.message : '登录失败';
          set({ error: errorMessage, isLoading: false });
          message.error(errorMessage);
          throw error;
        }
      },

      // 注册
      register: async (data: RegisterData) => {
        set({ isLoading: true, error: null });
        try {
          const response = await authService.register(data);
          set({
            user: response.user,
            token: response.token,
            refreshToken: response.refreshToken,
            isAuthenticated: true,
            isLoading: false,
          });
          message.success('注册成功');
        } catch (error) {
          const errorMessage = error instanceof Error ? error.message : '注册失败';
          set({ error: errorMessage, isLoading: false });
          message.error(errorMessage);
          throw error;
        }
      },

      // 登出
      logout: () => {
        set({
          user: null,
          token: null,
          refreshToken: null,
          isAuthenticated: false,
          error: null,
        });
        message.info('已退出登录');
      },

      // 刷新认证
      refreshAuth: async () => {
        const { refreshToken } = get();
        if (!refreshToken) {
          get().logout();
          return;
        }

        try {
          const response = await authService.refreshToken(refreshToken);
          set({
            token: response.token,
            refreshToken: response.refreshToken,
          });
        } catch (error) {
          get().logout();
          throw error;
        }
      },

      // 检查认证状态
      checkAuthStatus: async () => {
        const { token, refreshToken } = get();
        
        if (!token || !refreshToken) {
          set({ isLoading: false });
          return;
        }

        set({ isLoading: true });
        try {
          // 这里应该验证token是否有效
          // 如果token过期，尝试刷新
          await get().refreshAuth();
          set({ isAuthenticated: true, isLoading: false });
        } catch (error) {
          set({ isLoading: false });
        }
      },

      // 更新用户资料
      updateProfile: async (profile: Partial<User['profile']>) => {
        const { user } = get();
        if (!user) return;

        try {
          await authService.updateProfile(profile);
          set({
            user: {
              ...user,
              profile: { ...user.profile, ...profile },
              updatedAt: new Date().toISOString(),
            },
          });
          message.success('资料更新成功');
        } catch (error) {
          const errorMessage = error instanceof Error ? error.message : '更新失败';
          message.error(errorMessage);
          throw error;
        }
      },

      // 更新用户偏好设置
      updatePreferences: async (preferences: Partial<User['preferences']>) => {
        const { user } = get();
        if (!user) return;

        try {
          set({
            user: {
              ...user,
              preferences: { ...user.preferences, ...preferences },
              updatedAt: new Date().toISOString(),
            },
          });
          message.success('设置更新成功');
        } catch (error) {
          const errorMessage = error instanceof Error ? error.message : '更新失败';
          message.error(errorMessage);
          throw error;
        }
      },

      // 修改密码
      changePassword: async (currentPassword: string, newPassword: string) => {
        try {
          // 模拟修改密码API
          await new Promise(resolve => setTimeout(resolve, 1000));
          message.success('密码修改成功');
        } catch (error) {
          const errorMessage = error instanceof Error ? error.message : '密码修改失败';
          message.error(errorMessage);
          throw error;
        }
      },

      // 重置密码
      resetPassword: async (email: string) => {
        try {
          // 模拟发送重置密码邮件
          await new Promise(resolve => setTimeout(resolve, 1000));
          message.success('重置密码邮件已发送，请检查您的邮箱');
        } catch (error) {
          const errorMessage = error instanceof Error ? error.message : '发送失败';
          message.error(errorMessage);
          throw error;
        }
      },

      // 清除错误
      clearError: () => {
        set({ error: null });
      },
    }),
    {
      name: 'auth-storage',
      storage: createJSONStorage(() => localStorage),
      // 只持久化必要的字段
      partialize: (state) => ({
        user: state.user,
        token: state.token,
        refreshToken: state.refreshToken,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);