import { useState, useCallback, useRef } from 'react';
import { message } from 'antd';
import { useToolStore, ToolResult, ToolExecutionParams } from '@/app/store/toolStore';
import { getToolDefinition, validateToolInput, EduTool } from '@/lib/tools/toolDefinitions';
import { renderPrompt, validateTemplateVariables } from '@/lib/tools/promptTemplates';

// 工具执行状态
export interface ToolExecutionState {
  isExecuting: boolean;
  progress: number;
  currentStep: string;
  error: string | null;
  result: ToolResult | null;
  startTime: number | null;
  endTime: number | null;
}

// 执行步骤
export enum ExecutionStep {
  VALIDATING = 'validating',
  PREPARING = 'preparing', 
  RENDERING_PROMPT = 'rendering_prompt',
  CALLING_API = 'calling_api',
  PROCESSING_RESULT = 'processing_result',
  COMPLETED = 'completed',
  FAILED = 'failed'
}

// 执行配置
export interface ExecutionConfig {
  enableCache?: boolean;
  timeout?: number;
  retries?: number;
  onProgress?: (step: ExecutionStep, progress: number) => void;
  onStepChange?: (step: ExecutionStep, description: string) => void;
}

// 工具执行Hook
export function useToolExecution() {
  const { executeTool } = useToolStore();
  const [state, setState] = useState<ToolExecutionState>({
    isExecuting: false,
    progress: 0,
    currentStep: '',
    error: null,
    result: null,
    startTime: null,
    endTime: null
  });

  const abortControllerRef = useRef<AbortController | null>(null);

  // 更新状态
  const updateState = useCallback((updates: Partial<ToolExecutionState>) => {
    setState(prev => ({ ...prev, ...updates }));
  }, []);

  // 更新执行步骤
  const updateStep = useCallback((step: ExecutionStep, progress: number, config?: ExecutionConfig) => {
    const stepDescriptions = {
      [ExecutionStep.VALIDATING]: '验证输入参数...',
      [ExecutionStep.PREPARING]: '准备执行环境...',
      [ExecutionStep.RENDERING_PROMPT]: '生成AI提示词...',
      [ExecutionStep.CALLING_API]: '调用AI服务...',
      [ExecutionStep.PROCESSING_RESULT]: '处理执行结果...',
      [ExecutionStep.COMPLETED]: '执行完成',
      [ExecutionStep.FAILED]: '执行失败'
    };

    const description = stepDescriptions[step] || step;
    
    updateState({
      currentStep: description,
      progress
    });

    // 调用回调函数
    config?.onProgress?.(step, progress);
    config?.onStepChange?.(step, description);
  }, [updateState]);

  // 执行工具
  const executeToolWithInput = useCallback(async (
    toolId: string, 
    input: Record<string, any>,
    config: ExecutionConfig = {}
  ): Promise<ToolResult> => {
    // 如果正在执行，先取消
    if (state.isExecuting) {
      abortControllerRef.current?.abort();
    }

    // 创建新的中断控制器
    abortControllerRef.current = new AbortController();
    const startTime = Date.now();

    updateState({
      isExecuting: true,
      progress: 0,
      currentStep: '开始执行...',
      error: null,
      result: null,
      startTime,
      endTime: null
    });

    try {
      // 步骤1：验证输入参数 (10%)
      updateStep(ExecutionStep.VALIDATING, 10, config);
      
      const tool = getToolDefinition(toolId);
      if (!tool) {
        throw new Error(`工具 ${toolId} 不存在`);
      }

      const validation = validateToolInput(toolId, input);
      if (!validation.isValid) {
        throw new Error(`输入验证失败：${validation.errors.join(', ')}`);
      }

      // 步骤2：准备执行环境 (20%)
      updateStep(ExecutionStep.PREPARING, 20, config);
      
      // 验证模板变量
      const templateValidation = validateTemplateVariables(tool.promptTemplate, input);
      if (!templateValidation.isValid && templateValidation.missingVariables.length > 0) {
        console.warn('部分模板变量缺失:', templateValidation.missingVariables);
      }

      // 步骤3：生成AI提示词 (30%)
      updateStep(ExecutionStep.RENDERING_PROMPT, 30, config);
      
      let renderedPrompt: string;
      try {
        renderedPrompt = renderPrompt(tool.promptTemplate, input);
      } catch (error) {
        console.error('提示词渲染失败:', error);
        // 使用默认模板
        renderedPrompt = generateFallbackPrompt(tool, input);
      }

      // 检查是否被中断
      if (abortControllerRef.current?.signal.aborted) {
        throw new Error('执行已取消');
      }

      // 步骤4：调用AI服务 (70%)
      updateStep(ExecutionStep.CALLING_API, 70, config);

      const executionParams: ToolExecutionParams = {
        toolId,
        input: {
          ...input,
          _prompt: renderedPrompt,
          _tool: tool
        },
        options: {
          timeout: config.timeout || 30000,
          retries: config.retries || 1
        }
      };

      // 模拟执行过程（因为实际的AI调用在store中）
      const progressInterval = setInterval(() => {
        setState(prev => ({
          ...prev,
          progress: Math.min(prev.progress + 2, 90)
        }));
      }, 200);

      let result: ToolResult;
      try {
        result = await executeTool(executionParams);
      } finally {
        clearInterval(progressInterval);
      }

      // 检查是否被中断
      if (abortControllerRef.current?.signal.aborted) {
        throw new Error('执行已取消');
      }

      // 步骤5：处理执行结果 (90%)
      updateStep(ExecutionStep.PROCESSING_RESULT, 90, config);
      
      // 增强结果信息
      const enhancedResult = {
        ...result,
        metadata: {
          ...result.metadata,
          toolName: tool.name,
          toolCategory: tool.category,
          inputTokens: estimateTokens(renderedPrompt),
          executionTime: Date.now() - startTime,
          cacheUsed: config.enableCache || false
        }
      };

      // 步骤6：完成 (100%)
      updateStep(ExecutionStep.COMPLETED, 100, config);
      
      const endTime = Date.now();
      updateState({
        isExecuting: false,
        progress: 100,
        result: enhancedResult,
        endTime,
        error: null
      });

      message.success(`${tool.name} 执行成功！耗时 ${Math.round((endTime - startTime) / 1000)}秒`);
      
      return enhancedResult;

    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : '未知错误';
      
      updateStep(ExecutionStep.FAILED, 100, config);
      updateState({
        isExecuting: false,
        progress: 100,
        error: errorMessage,
        endTime: Date.now()
      });

      message.error(`工具执行失败: ${errorMessage}`);
      throw error;
    }
  }, [executeTool, state.isExecuting, updateState, updateStep]);

  // 取消执行
  const cancelExecution = useCallback(() => {
    if (abortControllerRef.current && !abortControllerRef.current.signal.aborted) {
      abortControllerRef.current.abort();
      updateState({
        isExecuting: false,
        error: '用户取消执行',
        endTime: Date.now()
      });
      message.info('已取消工具执行');
    }
  }, [updateState]);

  // 重置状态
  const resetState = useCallback(() => {
    updateState({
      isExecuting: false,
      progress: 0,
      currentStep: '',
      error: null,
      result: null,
      startTime: null,
      endTime: null
    });
  }, [updateState]);

  // 重新执行
  const retry = useCallback(async (
    toolId: string,
    input: Record<string, any>,
    config?: ExecutionConfig
  ) => {
    resetState();
    return executeToolWithInput(toolId, input, config);
  }, [executeToolWithInput, resetState]);

  // 批量执行工具
  const executeBatch = useCallback(async (
    tasks: Array<{
      toolId: string;
      input: Record<string, any>;
      id?: string;
    }>,
    config: ExecutionConfig = {}
  ): Promise<Array<{ id: string; result?: ToolResult; error?: string }>> => {
    const results: Array<{ id: string; result?: ToolResult; error?: string }> = [];
    
    updateState({
      isExecuting: true,
      progress: 0,
      currentStep: `批量执行 ${tasks.length} 个工具...`,
      error: null,
      result: null,
      startTime: Date.now(),
      endTime: null
    });

    try {
      for (let i = 0; i < tasks.length; i++) {
        const task = tasks[i];
        const taskId = task.id || `task_${i}`;
        
        const progress = Math.round(((i + 1) / tasks.length) * 100);
        updateState({
          progress,
          currentStep: `执行任务 ${i + 1}/${tasks.length}: ${task.toolId}`
        });

        try {
          const result = await executeToolWithInput(task.toolId, task.input, {
            ...config,
            onProgress: undefined, // 批量执行时不显示单个任务进度
            onStepChange: undefined
          });
          
          results.push({ id: taskId, result });
        } catch (error) {
          const errorMessage = error instanceof Error ? error.message : '未知错误';
          results.push({ id: taskId, error: errorMessage });
        }

        // 检查是否被中断
        if (abortControllerRef.current?.signal.aborted) {
          throw new Error('批量执行已取消');
        }
      }

      updateState({
        isExecuting: false,
        progress: 100,
        currentStep: `批量执行完成，共 ${tasks.length} 个任务`,
        endTime: Date.now()
      });

      const successCount = results.filter(r => r.result).length;
      const failureCount = results.filter(r => r.error).length;
      
      message.success(`批量执行完成！成功: ${successCount}, 失败: ${failureCount}`);
      
      return results;

    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : '未知错误';
      
      updateState({
        isExecuting: false,
        error: errorMessage,
        endTime: Date.now()
      });

      message.error(`批量执行失败: ${errorMessage}`);
      throw error;
    }
  }, [executeToolWithInput, updateState]);

  // 获取执行统计
  const getExecutionStats = useCallback(() => {
    if (!state.startTime) return null;

    const duration = (state.endTime || Date.now()) - state.startTime;
    
    return {
      duration,
      isCompleted: !!state.endTime,
      hasError: !!state.error,
      progress: state.progress,
      step: state.currentStep
    };
  }, [state]);

  return {
    // 状态
    ...state,
    
    // 方法
    executeToolWithInput,
    cancelExecution,
    resetState,
    retry,
    executeBatch,
    getExecutionStats,
    
    // 便利属性
    canCancel: state.isExecuting && !abortControllerRef.current?.signal.aborted,
    canRetry: !state.isExecuting && (!!state.error || !!state.result),
    executionDuration: state.startTime && state.endTime 
      ? state.endTime - state.startTime 
      : state.startTime 
        ? Date.now() - state.startTime 
        : 0
  };
}

// 生成后备提示词
function generateFallbackPrompt(tool: EduTool, input: Record<string, any>): string {
  const inputText = Object.entries(input)
    .map(([key, value]) => `${key}: ${value}`)
    .join('\n');

  return `请作为一名经验丰富的教师，使用以下工具帮助我：

工具名称：${tool.name}
工具描述：${tool.description}

输入信息：
${inputText}

请根据以上信息，生成相应的教育内容。要求：
1. 内容专业、实用
2. 符合教育教学规律
3. 语言表达清晰易懂
4. 格式规范、结构清晰

请开始生成：`;
}

// 估算token数量（简单估算）
function estimateTokens(text: string): number {
  // 简单估算：中文按字符数，英文按单词数
  const chineseChars = (text.match(/[\u4e00-\u9fa5]/g) || []).length;
  const englishWords = (text.match(/[a-zA-Z]+/g) || []).length;
  const symbols = text.length - chineseChars - englishWords;
  
  return Math.ceil(chineseChars * 1.2 + englishWords * 1.3 + symbols * 0.5);
}

export default useToolExecution;