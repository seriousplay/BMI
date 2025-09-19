import OpenAI from 'openai';
import crypto from 'crypto';
import { config } from '@/config/env';
import { AIGenerateOptions, AIGenerateResult } from '@/types';
import { logger } from '@/utils/logger';
import { redisService, CacheKeys } from '@/utils/redis';
import { ApiError } from '@/utils/errors';

// OpenAI客户端配置
const openai = new OpenAI({
  apiKey: config.OPENAI_API_KEY,
  baseURL: config.OPENAI_BASE_URL
});

// AI服务类
export class AIService {
  private defaultOptions: AIGenerateOptions = {
    temperature: config.OPENAI_TEMPERATURE,
    maxTokens: config.OPENAI_MAX_TOKENS,
    model: config.OPENAI_MODEL,
    stream: false
  };

  // 生成文本
  async generateText(
    prompt: string,
    options: AIGenerateOptions = {}
  ): Promise<AIGenerateResult> {
    try {
      const mergedOptions = { ...this.defaultOptions, ...options };
      
      // 生成缓存键
      const cacheKey = this.generateCacheKey(prompt, mergedOptions);
      
      // 尝试从缓存获取
      if (!options.stream) {
        const cachedResult = await this.getCachedResult(cacheKey);
        if (cachedResult) {
          logger.debug('AI result served from cache', { cacheKey });
          return cachedResult;
        }
      }

      logger.info('Generating AI response', {
        model: mergedOptions.model,
        temperature: mergedOptions.temperature,
        maxTokens: mergedOptions.maxTokens,
        promptLength: prompt.length
      });

      const startTime = Date.now();
      
      // 调用OpenAI API
      const response = await openai.chat.completions.create({
        model: mergedOptions.model!,
        messages: [{ role: 'user', content: prompt }],
        temperature: mergedOptions.temperature,
        max_tokens: mergedOptions.maxTokens,
        stream: mergedOptions.stream
      });

      const duration = Date.now() - startTime;

      if (mergedOptions.stream) {
        // 流式响应处理
        throw new ApiError(501, 'Stream mode not implemented in this version');
      }

      const completion = response.choices[0];
      if (!completion || !completion.message) {
        throw new ApiError(502, 'Invalid response from AI service');
      }

      const result: AIGenerateResult = {
        content: completion.message.content || '',
        usage: response.usage ? {
          promptTokens: response.usage.prompt_tokens,
          completionTokens: response.usage.completion_tokens,
          totalTokens: response.usage.total_tokens
        } : undefined,
        model: response.model
      };

      logger.info('AI response generated successfully', {
        model: result.model,
        contentLength: result.content.length,
        duration,
        usage: result.usage
      });

      // 缓存结果 (24小时)
      if (!options.stream) {
        await this.cacheResult(cacheKey, result, 24 * 60 * 60);
      }

      return result;
    } catch (error) {
      logger.error('AI generation error:', error);
      
      if (error instanceof OpenAI.APIError) {
        if (error.status === 429) {
          throw new ApiError(429, 'AI service rate limit exceeded, please try again later');
        } else if (error.status === 401) {
          throw new ApiError(502, 'AI service authentication failed');
        } else if (error.status >= 500) {
          throw new ApiError(502, 'AI service temporarily unavailable');
        } else {
          throw new ApiError(400, `AI service error: ${error.message}`);
        }
      }
      
      throw error;
    }
  }

  // 解析模板
  parseTemplate(template: string, variables: Record<string, any>): string {
    let parsedTemplate = template;
    
    // 替换变量
    for (const [key, value] of Object.entries(variables)) {
      const regex = new RegExp(`\\$\\{${key}\\}`, 'g');
      parsedTemplate = parsedTemplate.replace(regex, String(value));
    }

    // 检查是否还有未替换的变量
    const unresolved = parsedTemplate.match(/\$\{[^}]+\}/g);
    if (unresolved) {
      logger.warn('Unresolved template variables found:', unresolved);
    }

    return parsedTemplate;
  }

  // 批量处理
  async batchProcess(
    tasks: Array<{
      id: string;
      prompt: string;
      options?: AIGenerateOptions;
    }>
  ): Promise<Array<{
    id: string;
    result?: AIGenerateResult;
    error?: string;
  }>> {
    const results = [];
    const maxConcurrent = 3; // 限制并发数

    logger.info(`Starting batch AI processing: ${tasks.length} tasks`);

    // 分批处理
    for (let i = 0; i < tasks.length; i += maxConcurrent) {
      const batch = tasks.slice(i, i + maxConcurrent);
      
      const batchResults = await Promise.allSettled(
        batch.map(async (task) => {
          try {
            const result = await this.generateText(task.prompt, task.options);
            return { id: task.id, result };
          } catch (error) {
            return { 
              id: task.id, 
              error: error instanceof Error ? error.message : 'Unknown error' 
            };
          }
        })
      );

      batchResults.forEach((result) => {
        if (result.status === 'fulfilled') {
          results.push(result.value);
        } else {
          results.push({ 
            id: 'unknown', 
            error: result.reason?.message || 'Processing failed' 
          });
        }
      });

      // 批次间延迟，避免触发限流
      if (i + maxConcurrent < tasks.length) {
        await this.delay(1000);
      }
    }

    logger.info(`Batch AI processing completed: ${results.length} results`);
    return results;
  }

  // 流式生成（占位符实现）
  async streamGenerate(
    prompt: string,
    options: AIGenerateOptions,
    onChunk: (chunk: string) => void
  ): Promise<void> {
    try {
      const mergedOptions = { ...this.defaultOptions, ...options, stream: true };

      logger.info('Starting streaming AI generation', {
        model: mergedOptions.model,
        promptLength: prompt.length
      });

      const stream = await openai.chat.completions.create({
        model: mergedOptions.model!,
        messages: [{ role: 'user', content: prompt }],
        temperature: mergedOptions.temperature,
        max_tokens: mergedOptions.maxTokens,
        stream: true
      });

      for await (const chunk of stream) {
        const content = chunk.choices[0]?.delta?.content || '';
        if (content) {
          onChunk(content);
        }
      }

      logger.info('Streaming AI generation completed');
    } catch (error) {
      logger.error('Streaming AI generation error:', error);
      throw error;
    }
  }

  // 优化提示词
  async optimizePrompt(
    userPrompt: string,
    context: {
      toolCategory?: string;
      userRole?: string;
      previousResults?: string[];
    }
  ): Promise<string> {
    const optimizationPrompt = `
作为一个提示词优化专家，请帮我优化以下提示词，使其更加清晰、具体和有效。

原始提示词：
${userPrompt}

上下文信息：
- 工具分类：${context.toolCategory || '未知'}
- 用户角色：${context.userRole || '未知'}
- 应用场景：教育场景

请提供优化后的提示词，要求：
1. 保持原意不变
2. 增加必要的背景说明
3. 明确输出格式要求
4. 适合教育工作者使用

只返回优化后的提示词，不要其他解释。
    `.trim();

    try {
      const result = await this.generateText(optimizationPrompt, {
        temperature: 0.3, // 降低随机性
        maxTokens: 1000
      });

      return result.content.trim();
    } catch (error) {
      logger.warn('Prompt optimization failed, using original:', error);
      return userPrompt;
    }
  }

  // 生成相似推荐
  async generateRecommendations(
    currentPrompt: string,
    category: string,
    count = 3
  ): Promise<string[]> {
    const recommendationPrompt = `
基于以下提示词，为教育工作者生成${count}个相关的优化建议或变体：

当前提示词：${currentPrompt}
分类：${category}

要求：
1. 每个建议都要实用且具体
2. 适合教育场景
3. 每行一个建议
4. 不要序号或符号

请生成${count}个建议：
    `.trim();

    try {
      const result = await this.generateText(recommendationPrompt, {
        temperature: 0.7,
        maxTokens: 500
      });

      return result.content
        .split('\n')
        .map(line => line.trim())
        .filter(line => line.length > 0)
        .slice(0, count);
    } catch (error) {
      logger.warn('Recommendations generation failed:', error);
      return [];
    }
  }

  // 分析内容质量
  async analyzeContent(content: string): Promise<{
    quality: 'excellent' | 'good' | 'fair' | 'poor';
    score: number;
    suggestions: string[];
  }> {
    const analysisPrompt = `
请分析以下教育内容的质量，并给出评分和改进建议：

内容：
${content}

请从以下维度评估：
1. 教育价值
2. 内容准确性
3. 语言表达
4. 实用性
5. 结构清晰度

输出格式（JSON）：
{
  "quality": "excellent|good|fair|poor",
  "score": 85,
  "suggestions": ["建议1", "建议2", "建议3"]
}
    `.trim();

    try {
      const result = await this.generateText(analysisPrompt, {
        temperature: 0.2,
        maxTokens: 800
      });

      const analysis = JSON.parse(result.content);
      return {
        quality: analysis.quality || 'fair',
        score: Math.max(0, Math.min(100, analysis.score || 70)),
        suggestions: Array.isArray(analysis.suggestions) 
          ? analysis.suggestions.slice(0, 5) 
          : []
      };
    } catch (error) {
      logger.warn('Content analysis failed:', error);
      return {
        quality: 'fair',
        score: 70,
        suggestions: ['建议定期检查内容质量', '保持内容与教学目标一致']
      };
    }
  }

  // 健康检查
  async healthCheck(): Promise<{ status: 'up' | 'down'; responseTime?: number; error?: string }> {
    const startTime = Date.now();
    
    try {
      await openai.models.list();
      const responseTime = Date.now() - startTime;
      
      return {
        status: 'up',
        responseTime
      };
    } catch (error) {
      return {
        status: 'down',
        error: error instanceof Error ? error.message : 'Unknown error'
      };
    }
  }

  // 私有方法
  private generateCacheKey(prompt: string, options: AIGenerateOptions): string {
    const key = JSON.stringify({ prompt, options });
    return CacheKeys.aiCache(crypto.createHash('sha256').update(key).digest('hex'));
  }

  private async getCachedResult(cacheKey: string): Promise<AIGenerateResult | null> {
    try {
      return await redisService.getJSON<AIGenerateResult>(cacheKey);
    } catch (error) {
      logger.warn('Failed to get cached AI result:', error);
      return null;
    }
  }

  private async cacheResult(
    cacheKey: string,
    result: AIGenerateResult,
    ttl: number
  ): Promise<void> {
    try {
      await redisService.setJSON(cacheKey, result, ttl);
    } catch (error) {
      logger.warn('Failed to cache AI result:', error);
    }
  }

  private delay(ms: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, ms));
  }
}

// 创建AI服务实例
export const aiService = new AIService();

export default aiService;