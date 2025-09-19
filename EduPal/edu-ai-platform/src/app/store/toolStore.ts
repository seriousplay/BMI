import { create } from 'zustand';
import { message } from 'antd';
import { toolService } from '@/services/toolService';

// 导入正确的工具类别枚举
import { EduToolCategory } from '@/lib/tools/toolDefinitions';

// 工具类别
export type ToolCategory = EduToolCategory;

// 工具状态
export type ToolStatus = 'active' | 'inactive' | 'maintenance';

// 工具结果类型
export interface ToolResult {
  id: string;
  toolId: string;
  input: any;
  output: any;
  status: 'pending' | 'completed' | 'failed';
  createdAt: string;
  completedAt?: string;
  error?: string;
  metadata?: {
    executionTime?: number;
    tokensUsed?: number;
    cost?: number;
  };
}

// 工具定义
export interface Tool {
  id: string;
  name: string;
  description: string;
  category: ToolCategory;
  status: ToolStatus;
  icon: string;
  tags: string[];
  version: string;
  author: string;
  rating: number;
  usageCount: number;
  
  // 工具配置
  config: {
    maxInputLength?: number;
    supportedFormats?: string[];
    requiredFields: string[];
    optionalFields?: string[];
    outputFormat: 'text' | 'html' | 'markdown' | 'json' | 'file';
    estimatedTime?: string;
    cost?: {
      free: number;
      pro: number;
      enterprise: number;
    };
  };
  
  // 工具示例
  examples?: Array<{
    title: string;
    input: any;
    output: any;
    description?: string;
  }>;
  
  // 创建和更新时间
  createdAt: string;
  updatedAt: string;
}

// 工具执行参数
export interface ToolExecutionParams {
  toolId: string;
  input: any;
  options?: {
    priority?: 'low' | 'normal' | 'high';
    timeout?: number;
    retries?: number;
  };
}

// 工具状态管理接口
export interface ToolState {
  // 状态数据
  tools: Tool[];
  categories: Array<{ key: ToolCategory; label: string; icon: string }>;
  results: ToolResult[];
  currentTool: Tool | null;
  currentResult: ToolResult | null;
  
  // UI状态
  isLoading: boolean;
  isExecuting: boolean;
  error: string | null;
  
  // 过滤和搜索
  filters: {
    category?: ToolCategory;
    status?: ToolStatus;
    tags: string[];
    search: string;
  };
  
  // 操作方法
  fetchTools: () => Promise<void>;
  fetchToolById: (id: string) => Promise<Tool | null>;
  executeTool: (params: ToolExecutionParams) => Promise<ToolResult>;
  
  // 结果管理
  fetchResults: () => Promise<void>;
  getResultById: (id: string) => ToolResult | null;
  deleteResult: (id: string) => Promise<void>;
  clearResults: () => void;
  
  // 工具管理
  toggleFavorite: (toolId: string) => void;
  rateTool: (toolId: string, rating: number) => Promise<void>;
  
  // 过滤和搜索
  setFilter: (key: keyof ToolState['filters'], value: any) => void;
  clearFilters: () => void;
  getFilteredTools: () => Tool[];
  
  // UI状态管理
  setCurrentTool: (tool: Tool | null) => void;
  setCurrentResult: (result: ToolResult | null) => void;
  clearError: () => void;
}

// 工具分类配置
const TOOL_CATEGORIES = [
  { key: 'writing' as ToolCategory, label: '写作助手', icon: 'EditOutlined' },
  { key: 'analysis' as ToolCategory, label: '数据分析', icon: 'BarChartOutlined' },
  { key: 'creative' as ToolCategory, label: '创意设计', icon: 'BulbOutlined' },
  { key: 'teaching' as ToolCategory, label: '教学辅助', icon: 'BookOutlined' },
  { key: 'research' as ToolCategory, label: '研究工具', icon: 'ExperimentOutlined' },
  { key: 'presentation' as ToolCategory, label: '演示制作', icon: 'PresentationChartLineOutlined' },
  { key: 'assessment' as ToolCategory, label: '评估测试', icon: 'CheckCircleOutlined' },
  { key: 'planning' as ToolCategory, label: '规划管理', icon: 'CalendarOutlined' },
];

// 模拟工具数据
const MOCK_TOOLS: Tool[] = [
  {
    id: '1',
    name: '智能作文助手',
    description: '基于AI的智能作文生成和优化工具，支持多种文体和主题',
    category: 'writing',
    status: 'active',
    icon: 'EditOutlined',
    tags: ['作文', '写作', '优化', '语言模型'],
    version: '2.1.0',
    author: 'EduAI Team',
    rating: 4.8,
    usageCount: 15420,
    config: {
      maxInputLength: 2000,
      supportedFormats: ['text', 'markdown'],
      requiredFields: ['topic', 'style'],
      optionalFields: ['length', 'audience', 'tone'],
      outputFormat: 'markdown',
      estimatedTime: '30-60秒',
      cost: { free: 3, pro: 10, enterprise: -1 },
    },
    examples: [
      {
        title: '议论文写作',
        input: { topic: '环保的重要性', style: '议论文', length: '800字' },
        output: '# 环保的重要性\n\n在当今社会...',
        description: '生成一篇关于环保重要性的议论文',
      },
    ],
    createdAt: '2024-01-15T10:00:00Z',
    updatedAt: '2024-03-20T15:30:00Z',
  },
  {
    id: '2',
    name: '数据可视化生成器',
    description: '将数据快速转换为各种图表和可视化展示',
    category: 'analysis',
    status: 'active',
    icon: 'BarChartOutlined',
    tags: ['数据可视化', '图表', '分析'],
    version: '1.5.2',
    author: 'DataViz Team',
    rating: 4.6,
    usageCount: 8930,
    config: {
      maxInputLength: 50000,
      supportedFormats: ['csv', 'json', 'xlsx'],
      requiredFields: ['data'],
      optionalFields: ['chartType', 'title', 'colors'],
      outputFormat: 'html',
      estimatedTime: '10-30秒',
      cost: { free: 5, pro: 20, enterprise: -1 },
    },
    createdAt: '2024-02-01T09:00:00Z',
    updatedAt: '2024-03-15T11:20:00Z',
  },
];


// 创建工具状态管理
export const useToolStore = create<ToolState>((set, get) => ({
  // 初始状态
  tools: [],
  categories: TOOL_CATEGORIES,
  results: [],
  currentTool: null,
  currentResult: null,
  
  isLoading: false,
  isExecuting: false,
  error: null,
  
  filters: {
    tags: [],
    search: '',
  },

  // 获取工具列表
  fetchTools: async () => {
    set({ isLoading: true, error: null });
    try {
      const tools = await toolService.getTools({ limit: 100 });
      // 从工具数据中提取分类
      const categorySet = new Set(tools.map(tool => tool.category));
      const categories = Array.from(categorySet).map(cat => ({
        key: cat,
        label: cat,
        icon: '📚'
      }));
      set({ tools, categories, isLoading: false });
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : '获取工具列表失败';
      set({ error: errorMessage, isLoading: false });
      message.error(errorMessage);
      // 如果API调用失败，使用模拟数据
      set({ tools: MOCK_TOOLS, isLoading: false });
    }
  },

  // 根据ID获取工具
  fetchToolById: async (id: string) => {
    try {
      const tool = await toolService.getToolById(id);
      if (tool) {
        set({ currentTool: tool });
      }
      return tool;
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : '获取工具详情失败';
      set({ error: errorMessage });
      message.error(errorMessage);
      return null;
    }
  },

  // 执行工具
  executeTool: async (params: ToolExecutionParams) => {
    set({ isExecuting: true, error: null });
    try {
      const result = await toolService.executeTool(params);
      
      // 添加到结果列表
      set(state => ({
        results: [result, ...state.results],
        currentResult: result,
        isExecuting: false,
      }));
      
      // 更新工具使用次数
      set(state => ({
        tools: state.tools.map(tool => 
          tool.id === params.toolId 
            ? { ...tool, usageCount: tool.usageCount + 1 }
            : tool
        ),
      }));

      message.success('工具执行成功');
      return result;
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : '工具执行失败';
      const failedResult: ToolResult = {
        id: Date.now().toString(),
        toolId: params.toolId,
        input: params.input,
        output: null,
        status: 'failed',
        error: errorMessage,
        createdAt: new Date().toISOString(),
      };
      
      set(state => ({
        results: [failedResult, ...state.results],
        currentResult: failedResult,
        error: errorMessage,
        isExecuting: false,
      }));
      
      message.error(errorMessage);
      throw error;
    }
  },

  // 获取执行结果
  fetchResults: async () => {
    // 模拟从服务器获取结果
    await new Promise(resolve => setTimeout(resolve, 500));
    message.success('结果已更新');
  },

  // 根据ID获取结果
  getResultById: (id: string) => {
    return get().results.find(result => result.id === id) || null;
  },

  // 删除结果
  deleteResult: async (id: string) => {
    set(state => ({
      results: state.results.filter(result => result.id !== id),
      currentResult: state.currentResult?.id === id ? null : state.currentResult,
    }));
    message.success('结果已删除');
  },

  // 清空所有结果
  clearResults: () => {
    set({ results: [], currentResult: null });
    message.success('已清空所有结果');
  },

  // 切换收藏
  toggleFavorite: (toolId: string) => {
    // 这里应该调用API保存收藏状态
    message.success('收藏状态已更新');
  },

  // 评分
  rateTool: async (toolId: string, rating: number) => {
    try {
      // 模拟API调用
      await new Promise(resolve => setTimeout(resolve, 500));
      
      set(state => ({
        tools: state.tools.map(tool =>
          tool.id === toolId
            ? { ...tool, rating: (tool.rating + rating) / 2 }
            : tool
        ),
      }));
      
      message.success('评分已提交');
    } catch (error) {
      message.error('评分提交失败');
    }
  },

  // 设置过滤器
  setFilter: (key, value) => {
    set(state => ({
      filters: { ...state.filters, [key]: value },
    }));
  },

  // 清空过滤器
  clearFilters: () => {
    set({
      filters: {
        tags: [],
        search: '',
      },
    });
  },

  // 获取过滤后的工具
  getFilteredTools: () => {
    const { tools, filters } = get();
    
    return tools.filter(tool => {
      // 分类过滤
      if (filters.category && tool.category !== filters.category) {
        return false;
      }
      
      // 状态过滤
      if (filters.status && tool.status !== filters.status) {
        return false;
      }
      
      // 标签过滤
      if (filters.tags.length > 0) {
        const hasMatchingTag = filters.tags.some(tag => 
          tool.tags.some(toolTag => 
            toolTag.toLowerCase().includes(tag.toLowerCase())
          )
        );
        if (!hasMatchingTag) return false;
      }
      
      // 搜索过滤
      if (filters.search) {
        const searchLower = filters.search.toLowerCase();
        const matchesSearch = 
          tool.name.toLowerCase().includes(searchLower) ||
          tool.description.toLowerCase().includes(searchLower) ||
          tool.tags.some(tag => tag.toLowerCase().includes(searchLower));
        
        if (!matchesSearch) return false;
      }
      
      return true;
    });
  },

  // 设置当前工具
  setCurrentTool: (tool) => {
    set({ currentTool: tool });
  },

  // 设置当前结果
  setCurrentResult: (result) => {
    set({ currentResult: result });
  },

  // 清除错误
  clearError: () => {
    set({ error: null });
  },
}));