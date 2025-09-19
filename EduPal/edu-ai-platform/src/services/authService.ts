import axios from 'axios';
import type { LoginCredentials, RegisterData, User } from '@/app/store/authStore';

const API_BASE_URL = 'http://localhost:3003/api/v1';

console.log('Frontend API_BASE_URL:', API_BASE_URL);
console.log('Auth API baseURL:', `${API_BASE_URL}/auth`);

const authAPI = axios.create({
  baseURL: `${API_BASE_URL}/auth`,
  timeout: 10000,
});

// 响应拦截器
authAPI.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token过期，清除本地存储
      localStorage.removeItem('auth-storage');
      window.location.href = '/auth/login';
    }
    return Promise.reject(error);
  }
);

export interface AuthResponse {
  user: User;
  token: string;
  refreshToken: string;
}

export const authService = {
  // 登录
  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    const response = await authAPI.post('/login', credentials);
    return response.data.data;
  },

  // 注册
  async register(data: RegisterData): Promise<AuthResponse> {
    const response = await authAPI.post('/register', data);
    return response.data.data;
  },

  // 刷新Token
  async refreshToken(refreshToken: string): Promise<{ token: string; refreshToken: string }> {
    const response = await authAPI.post('/refresh', { refreshToken });
    return response.data;
  },

  // 登出
  async logout(): Promise<void> {
    await authAPI.post('/logout');
  },

  // 重置密码
  async resetPassword(email: string): Promise<void> {
    await authAPI.post('/forgot-password', { email });
  },

  // 修改密码
  async changePassword(currentPassword: string, newPassword: string): Promise<void> {
    await authAPI.post('/change-password', { currentPassword, newPassword });
  },

  // 验证Token
  async verifyToken(): Promise<User> {
    const response = await authAPI.get('/verify');
    return response.data.user;
  },

  // 更新用户资料
  async updateProfile(profile: Partial<User['profile']>): Promise<User> {
    const response = await authAPI.put('/profile', profile);
    return response.data.user;
  },
};