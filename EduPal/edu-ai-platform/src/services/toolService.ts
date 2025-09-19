import axios from 'axios';
import type { Tool, ToolExecutionParams, ToolResult } from '@/app/store/toolStore';

const API_BASE_URL = 'http://localhost:3003/api/v1';

const toolAPI = axios.create({
  baseURL: `${API_BASE_URL}/tools`,
  timeout: 30000,
});

// 请求拦截器 - 添加认证头
toolAPI.interceptors.request.use((config) => {
  const authStorage = localStorage.getItem('auth-storage');
  if (authStorage) {
    try {
      const { state } = JSON.parse(authStorage);
      if (state.token) {
        config.headers.Authorization = `Bearer ${state.token}`;
      }
    } catch (error) {
      console.error('Failed to parse auth storage:', error);
    }
  }
  return config;
});

export const toolService = {
  // 获取工具列表
  async getTools(params?: { limit?: number; page?: number }): Promise<Tool[]> {
    const queryParams = new URLSearchParams();
    if (params?.limit) queryParams.append('limit', params.limit.toString());
    if (params?.page) queryParams.append('page', params.page.toString());
    
    const url = queryParams.toString() ? `/?${queryParams.toString()}` : '/';
    const response = await toolAPI.get(url);
    return response.data.data;
  },

  // 根据ID获取工具
  async getToolById(id: string): Promise<Tool> {
    const response = await toolAPI.get(`/${id}`);
    return response.data.tool;
  },

  // 执行工具
  async executeTool(params: ToolExecutionParams): Promise<ToolResult> {
    const response = await toolAPI.post('/execute', params);
    return response.data.result;
  },

  // 获取工具分类
  async getCategories(): Promise<Array<{ key: string; label: string; icon: string }>> {
    const response = await toolAPI.get('/categories');
    return response.data.categories;
  },

  // 收藏工具
  async toggleFavorite(toolId: string): Promise<void> {
    await toolAPI.post(`/${toolId}/favorite`);
  },

  // 评分工具
  async rateTool(toolId: string, rating: number): Promise<void> {
    await toolAPI.post(`/${toolId}/rate`, { rating });
  },

  // 获取使用历史
  async getUsageHistory(): Promise<ToolResult[]> {
    const response = await toolAPI.get('/usage-history');
    return response.data.results;
  },

  // 删除使用记录
  async deleteUsageRecord(resultId: string): Promise<void> {
    await toolAPI.delete(`/usage-history/${resultId}`);
  },
};