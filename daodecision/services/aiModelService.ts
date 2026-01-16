import {
  AIProvider,
  AIProviderConfig,
  GenerateOptions,
  JSONSchema,
  UserProfile,
  DivinationAIResponse,
  TimelineAIResponse,
  MissionInsight,
  ScenarioType,
  DaYunInfo,
  LifeEvent,
  BaziChart,
  HistoricalRef
} from '../types';
import { APIClient } from '../utils/apiClient';

// ============ AI Service Interface ============

export interface AIModelService {
  generate(prompt: string, options?: GenerateOptions): Promise<string>;
  generateJSON<T>(prompt: string, schema: JSONSchema<T>, options?: GenerateOptions): Promise<T>;
  streamGenerate(prompt: string, onChunk: (chunk: string) => void, options?: GenerateOptions): Promise<void>;
  getProviderInfo(): AIProvider;
}

// ============ Base AI Service Class ============

export abstract class BaseAIService implements AIModelService {
  protected config: AIProviderConfig;

  constructor(config: AIProviderConfig) {
    this.config = config;
  }

  abstract generate(prompt: string, options?: GenerateOptions): Promise<string>;
  abstract generateJSON<T>(prompt: string, schema: JSONSchema<T>, options?: GenerateOptions): Promise<T>;
  abstract streamGenerate(prompt: string, onChunk: (chunk: string) => void, options?: GenerateOptions): Promise<void>;
  
  abstract getProviderInfo(): AIProvider;

  protected getApiKey(): string {
    return this.config.apiKey;
  }

  protected getProvider(): AIProvider {
    return this.config.provider;
  }
}

// ============ Tongyi Service (通义千问) ============

export class TongyiService extends BaseAIService {
  constructor(config: AIProviderConfig) {
    super(config);
  }

  async generate(prompt: string, options?: GenerateOptions): Promise<string> {
    const url = 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions';
    
    const body = {
      model: this.config.model,
      messages: [
        {
          role: 'user',
          content: prompt
        }
      ],
      max_tokens: options?.maxTokens || this.config.capabilities.maxTokens,
      temperature: options?.temperature || 0.7,
      response_format: options?.responseFormat === 'json_object' ? { type: 'json_object' } : undefined
    };

    const response = await APIClient.post(url, body, {
      headers: {
        'Authorization': `Bearer ${this.getApiKey()}`
      },
      timeout: 30000,
      retries: 3
    });

    if (!response.ok) {
      throw new Error(`通义千问API调用失败: ${response.statusText}`);
    }

    const data = await response.json();
    return data.choices[0].message.content;
  }

  async generateJSON<T>(prompt: string, schema: JSONSchema<T>, options?: GenerateOptions): Promise<T> {
    const responseText = await this.generate(prompt, {
      ...options,
      responseFormat: 'json_object'
    });

    try {
      return JSON.parse(responseText) as T;
    } catch (error) {
      throw new Error(`通义千问返回的JSON解析失败: ${error}`);
    }
  }

  async streamGenerate(prompt: string, onChunk: (chunk: string) => void, options?: GenerateOptions): Promise<void> {
    const url = 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions';
    
    const body = {
      model: this.config.model,
      messages: [
        {
          role: 'user',
          content: prompt
        }
      ],
      stream: true,
      max_tokens: options?.maxTokens || this.config.capabilities.maxTokens,
      temperature: options?.temperature || 0.7
    };

    const response = await APIClient.fetchWithRetry(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${this.getApiKey()}`
      },
      body: JSON.stringify(body),
      timeout: 60000, // Longer timeout for streaming
      retries: 2
    });

    if (!response.ok) {
      throw new Error(`通义千问流式API调用失败: ${response.statusText}`);
    }

    const reader = response.body?.getReader();
    const decoder = new TextDecoder();

    if (!reader) {
      throw new Error('无法获取流式响应');
    }

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      const chunk = decoder.decode(value);
      const lines = chunk.split('\n').filter(line => line.startsWith('data: '));

      for (const line of lines) {
        const data = line.slice(6);
        if (data === '[DONE]') continue;

        try {
          const parsed = JSON.parse(data);
          const content = parsed.choices?.[0]?.delta?.content;
          if (content) {
            onChunk(content);
          }
        } catch (error) {
          // Ignore parse errors in streaming
        }
      }
    }
  }

  getProviderInfo(): AIProvider {
    return 'tongyi';
  }
}

// ============ Zhipu Service (智谱AI) ============

export class ZhipuService extends BaseAIService {
  constructor(config: AIProviderConfig) {
    super(config);
  }

  async generate(prompt: string, options?: GenerateOptions): Promise<string> {
    const url = 'https://open.bigmodel.cn/api/paas/v4/chat/completions';
    
    const body = {
      model: this.config.model,
      messages: [
        {
          role: 'user',
          content: prompt
        }
      ],
      max_tokens: options?.maxTokens || this.config.capabilities.maxTokens,
      temperature: options?.temperature || 0.7,
      response_format: options?.responseFormat === 'json_object' ? { type: 'json_object' } : undefined
    };

    const response = await APIClient.post(url, body, {
      headers: {
        'Authorization': `Bearer ${this.getApiKey()}`
      },
      timeout: 30000,
      retries: 3
    });

    if (!response.ok) {
      throw new Error(`智谱AI API调用失败: ${response.statusText}`);
    }

    const data = await response.json();
    return data.choices[0].message.content;
  }

  async generateJSON<T>(prompt: string, schema: JSONSchema<T>, options?: GenerateOptions): Promise<T> {
    const responseText = await this.generate(prompt, {
      ...options,
      responseFormat: 'json_object'
    });

    try {
      return JSON.parse(responseText) as T;
    } catch (error) {
      throw new Error(`智谱AI返回的JSON解析失败: ${error}`);
    }
  }

  async streamGenerate(prompt: string, onChunk: (chunk: string) => void, options?: GenerateOptions): Promise<void> {
    const url = 'https://open.bigmodel.cn/api/paas/v4/chat/completions';
    
    const body = {
      model: this.config.model,
      messages: [
        {
          role: 'user',
          content: prompt
        }
      ],
      stream: true,
      max_tokens: options?.maxTokens || this.config.capabilities.maxTokens,
      temperature: options?.temperature || 0.7
    };

    const response = await APIClient.fetchWithRetry(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${this.getApiKey()}`
      },
      body: JSON.stringify(body),
      timeout: 60000,
      retries: 2
    });

    if (!response.ok) {
      throw new Error(`智谱AI流式API调用失败: ${response.statusText}`);
    }

    const reader = response.body?.getReader();
    const decoder = new TextDecoder();

    if (!reader) {
      throw new Error('无法获取流式响应');
    }

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      const chunk = decoder.decode(value);
      const lines = chunk.split('\n').filter(line => line.startsWith('data: '));

      for (const line of lines) {
        const data = line.slice(6);
        if (data === '[DONE]') continue;

        try {
          const parsed = JSON.parse(data);
          const content = parsed.choices?.[0]?.delta?.content;
          if (content) {
            onChunk(content);
          }
        } catch (error) {
          // Ignore parse errors in streaming
        }
      }
    }
  }

  getProviderInfo(): AIProvider {
    return 'zhipu';
  }
}

// ============ DeepSeek Service (深度求索) ============

export class DeepSeekService extends BaseAIService {
  constructor(config: AIProviderConfig) {
    super(config);
  }

  async generate(prompt: string, options?: GenerateOptions): Promise<string> {
    const url = 'https://api.deepseek.com/v1/chat/completions';
    
    const body = {
      model: this.config.model,
      messages: [
        {
          role: 'user',
          content: prompt
        }
      ],
      max_tokens: options?.maxTokens || this.config.capabilities.maxTokens,
      temperature: options?.temperature || 0.7,
      response_format: options?.responseFormat === 'json_object' ? { type: 'json_object' } : undefined
    };

    const response = await APIClient.post(url, body, {
      headers: {
        'Authorization': `Bearer ${this.getApiKey()}`
      },
      timeout: 30000,
      retries: 3
    });

    if (!response.ok) {
      throw new Error(`DeepSeek API调用失败: ${response.statusText}`);
    }

    const data = await response.json();
    return data.choices[0].message.content;
  }

  async generateJSON<T>(prompt: string, schema: JSONSchema<T>, options?: GenerateOptions): Promise<T> {
    const responseText = await this.generate(prompt, {
      ...options,
      responseFormat: 'json_object'
    });

    try {
      return JSON.parse(responseText) as T;
    } catch (error) {
      throw new Error(`DeepSeek返回的JSON解析失败: ${error}`);
    }
  }

  async streamGenerate(prompt: string, onChunk: (chunk: string) => void, options?: GenerateOptions): Promise<void> {
    const url = 'https://api.deepseek.com/v1/chat/completions';
    
    const body = {
      model: this.config.model,
      messages: [
        {
          role: 'user',
          content: prompt
        }
      ],
      stream: true,
      max_tokens: options?.maxTokens || this.config.capabilities.maxTokens,
      temperature: options?.temperature || 0.7
    };

    const response = await APIClient.fetchWithRetry(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${this.getApiKey()}`
      },
      body: JSON.stringify(body),
      timeout: 60000,
      retries: 2
    });

    if (!response.ok) {
      throw new Error(`DeepSeek流式API调用失败: ${response.statusText}`);
    }

    const reader = response.body?.getReader();
    const decoder = new TextDecoder();

    if (!reader) {
      throw new Error('无法获取流式响应');
    }

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      const chunk = decoder.decode(value);
      const lines = chunk.split('\n').filter(line => line.startsWith('data: '));

      for (const line of lines) {
        const data = line.slice(6);
        if (data === '[DONE]') continue;

        try {
          const parsed = JSON.parse(data);
          const content = parsed.choices?.[0]?.delta?.content;
          if (content) {
            onChunk(content);
          }
        } catch (error) {
          // Ignore parse errors in streaming
        }
      }
    }
  }

  getProviderInfo(): AIProvider {
    return 'deepseek';
  }
}

// ============ Gemini Service (Google Gemini) ============

export class GeminiService extends BaseAIService {
  constructor(config: AIProviderConfig) {
    super(config);
  }

  async generate(prompt: string, options?: GenerateOptions): Promise<string> {
    // 使用正确的模型名称
    const modelName = this.config.model || 'gemini-2.0-flash';
    const url = `https://generativelanguage.googleapis.com/v1beta/models/${modelName}:generateContent`;

    const body = {
      contents: [
        {
          parts: [
            {
              text: prompt
            }
          ]
        }
      ],
      generationConfig: {
        temperature: options?.temperature || 0.7,
        maxOutputTokens: options?.maxTokens || this.config.capabilities.maxTokens,
      }
    };

    // 使用header传递API key而不是URL参数（更安全）
    const response = await APIClient.post(url, body, {
      headers: {
        'x-goog-api-key': this.getApiKey()
      },
      timeout: 30000,
      retries: 3
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(`Gemini API调用失败: ${response.statusText} - ${errorData.error?.message || 'Unknown error'}`);
    }

    const data = await response.json();
    return data.candidates?.[0]?.content?.parts?.[0]?.text || '';
  }

  async generateJSON<T>(prompt: string, schema: JSONSchema<T>, options?: GenerateOptions): Promise<T> {
    // Gemini原生不支持JSON mode，使用prompt引导
    const jsonPrompt = `${prompt}\n\n请以JSON格式输出，严格遵循以下schema：\n${JSON.stringify(schema, null, 2)}`;
    const responseText = await this.generate(jsonPrompt, options);

    try {
      return JSON.parse(responseText) as T;
    } catch (error) {
      throw new Error(`Gemini返回的JSON解析失败: ${error}`);
    }
  }

  async streamGenerate(prompt: string, onChunk: (chunk: string) => void, options?: GenerateOptions): Promise<void> {
    // 使用正确的模型名称
    const modelName = this.config.model || 'gemini-2.0-flash';
    const url = `https://generativelanguage.googleapis.com/v1beta/models/${modelName}:streamGenerateContent?alt=sse`;

    const body = {
      contents: [
        {
          parts: [
            {
              text: prompt
            }
          ]
        }
      ],
      generationConfig: {
        temperature: options?.temperature || 0.7,
        maxOutputTokens: options?.maxTokens || this.config.capabilities.maxTokens,
      }
    };

    // 使用header传递API key
    const response = await APIClient.fetchWithRetry(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-goog-api-key': this.getApiKey()
      },
      body: JSON.stringify(body),
      timeout: 60000,
      retries: 2
    });

    if (!response.ok) {
      throw new Error(`Gemini流式API调用失败: ${response.statusText}`);
    }

    const reader = response.body?.getReader();
    const decoder = new TextDecoder();

    if (!reader) {
      throw new Error('无法获取流式响应');
    }

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      const chunk = decoder.decode(value);
      const lines = chunk.split('\n').filter(line => line.startsWith('data: '));

      for (const line of lines) {
        const data = line.slice(6);
        if (data === '[DONE]') continue;

        try {
          const parsed = JSON.parse(data);
          const content = parsed.candidates?.[0]?.content?.parts?.[0]?.text;
          if (content) {
            onChunk(content);
          }
        } catch (error) {
          // Ignore parse errors in streaming
        }
      }
    }
  }

  getProviderInfo(): AIProvider {
    return 'gemini';
  }
}

// ============ AI Model Factory ============

export class AIModelFactory {
  private static instance: AIModelService | null = null;
  private static currentConfig: AIProviderConfig | null = null;

  static createProvider(config: AIProviderConfig): AIModelService {
    this.currentConfig = config;

    switch (config.provider) {
      case 'tongyi':
        return new TongyiService(config);
      case 'zhipu':
        return new ZhipuService(config);
      case 'deepseek':
        return new DeepSeekService(config);
      case 'gemini':
        return new GeminiService(config);
      case 'wenxin':
        // TODO: 实现文心一言服务
        throw new Error('文心一言服务暂未实现，请选择通义千问、智谱AI或Gemini');
      default:
        throw new Error(`不支持的AI提供商: ${config.provider}`);
    }
  }

  static getInstance(config?: AIProviderConfig): AIModelService {
    if (!this.instance || config) {
      if (!config) {
        throw new Error('首次使用必须提供配置');
      }
      this.instance = this.createProvider(config);
    }
    return this.instance;
  }

  static resetInstance(): void {
    this.instance = null;
    this.currentConfig = null;
  }

  static getCurrentConfig(): AIProviderConfig | null {
    return this.currentConfig;
  }
}

// ============ Helper Functions ============

const SCENARIO_LABELS: Record<ScenarioType, string> = {
  career: '功名 · 前程 (事业/使命)',
  wealth: '财禄 · 显化 (财富/物质)',
  relationship: '因缘 · 羁绊 (情感/人际)',
  health: '身心 · 能量 (健康/状态)',
  general: '通识 · 抉择 (综合/迷津)'
};

const getLineDescription = (val: number, position: number) => {
  const posName = ["初爻", "二爻", "三爻", "四爻", "五爻", "上爻"][position];
  switch (val) {
    case 6: return `${posName}: 老阴 (变数：柔极而刚)`;
    case 7: return `${posName}: 少阳 (稳定之阳)`;
    case 8: return `${posName}: 少阴 (稳定之阴)`;
    case 9: return `${posName}: 老阳 (变数：刚极而柔)`;
    default: return "Unknown";
  }
};

// ============ Divination Analysis ============

export const interpretDivinationWithAI = async (
  user: UserProfile,
  question: string,
  lines: number[],
  userBazi: Partial<BaziChart>,
  currentBazi: Partial<BaziChart>,
  historicalRef: HistoricalRef | null | undefined,
  scenario: ScenarioType,
  aiService: AIModelService
): Promise<string> => {
  const hexagramStructure = lines.map((l, i) => getLineDescription(l, i)).join("\n");

  const systemInstruction = `
    你不仅是命理宗师，更是一位具备深厚人本主义色彩的"生命蓝图战略架构师"。
    
    【核心分析框架】：
    1. **天道**: 利用六爻逻辑，分析此事的时空能量流向。是"生"还是"成"？是"潜"还是"跃"？
    2. **地道**: 分析现实条件的硬约束与资源支持。
    3. **人道**: 分析此决策中的众生博弈、情感纠缠与社会责任。
    4. **己道**: 这是最重要的部分。根据八字日主特质，分析该决策是否符合用户的"生命原型"和"核心使命感"。

    【分析深度】：
    - 不要只说结果好坏，要解析这个决策对用户"意识进化"的意义。
    - 评估决策中的"内在冲突"：用户内心深处真正恐惧的是什么？真正渴望的是什么？
    - 识别用户的"生命原型"（如：开拓者、守护者、智者、连接者等）。

    【语气要求】：
    极具感染力、富有洞察力、充满智慧且能激发行动。广泛使用 **双星号加粗** 强调核心见解。
  `;

  const userPrompt = `
    【问道人】：${user.name || '有缘人'}
    【生命原色 (八字)】：年：${userBazi.yearColumn} 月：${userBazi.monthColumn} 日：${userBazi.dayColumn} 时：${userBazi.timeColumn}
    【此瞬时空变局 (六爻)】：${historicalRef?.hexagramName} -> ${historicalRef?.transformedName}
    【深度意图】：${question}
    【领域】：${SCENARIO_LABELS[scenario]}

    【卦位动态】：
    ${hexagramStructure}

    请生成 JSON 响应，必须严格包含以下三个字段：
    1. summary: (string) 极其精炼的"天机锦囊"。不要重复卦辞，而是用简练的语言（50字以内）直接告诉用户当下的核心策略或心态（例如："潜龙勿用，韬光养晦之时，切忌强出头"）。
    2. missionInsight: (object) 包含 alignmentScore, primaryArchetype, spiritualLesson。
    3. markdownAnalysis: (string) 完整的 Markdown 分析报告。严格包含以下章节，并在内容中深度结合八字日干与六爻卦意的共振：
    
    # 壹 · 意识图谱：决策背后的生命原型分析
    # 贰 · 天人合一：外部趋势与内在节奏的同步率
    # 叁 · 使命共振：此项选择对长期生命意义的贡献
    # 肆 · 阴阳调和：现实阻力与意识觉醒的辩证统一
    # 伍 · 觉者行动：一份通往使命感的战略指引
    
    JSON 格式：
    {
      "summary": "一句直击人心的话",
      "missionInsight": { "alignmentScore": 85, "primaryArchetype": "xxx", "spiritualLesson": "xxx" },
      "markdownAnalysis": "Markdown 内容"
    }
  `;

  const response = await aiService.generateJSON<DivinationAIResponse>(
    systemInstruction + userPrompt,
    {
      type: 'object',
      properties: {
        summary: { type: 'string', description: '精炼的天机锦囊（50字以内）' },
        missionInsight: {
          type: 'object',
          properties: {
            alignmentScore: { type: 'number', description: '使命共振度 0-100' },
            primaryArchetype: { type: 'string', description: '主要生命原型' },
            spiritualLesson: { type: 'string', description: '精神课题' }
          },
          required: ['alignmentScore', 'primaryArchetype', 'spiritualLesson']
        },
        markdownAnalysis: { type: 'string', description: '完整的Markdown分析报告' }
      },
      required: ['summary', 'missionInsight', 'markdownAnalysis']
    },
    { maxTokens: 4000 }
  );

  return JSON.stringify(response);
};

// ============ Timeline Analysis ============

const getLifeStageContext = (startAge: number, endAge: number): string => {
  const avg = (startAge + endAge) / 2;
  if (avg < 6) return "童蒙养正期 (学前)";
  if (avg < 12) return "启智少年期 (小学)";
  if (avg < 18) return "青春叛逆与求学期 (中学)";
  if (avg < 23) return "象牙塔与初涉世期 (大学/实习)";
  if (avg < 30) return "立身破局期 (职场探索/婚恋)";
  if (avg < 40) return "中流砥柱期 (事业爬坡/家庭责任)";
  if (avg < 50) return "知命沉淀期 (管理/转型/二度出发)";
  if (avg < 60) return "圆融传承期 (巅峰/退休准备)";
  return "归真颐养期 (晚年)";
};

export const analyzeTimelineWithAI = async (
  user: UserProfile,
  daYun: DaYunInfo,
  events: LifeEvent[],
  bazi: Partial<BaziChart>,
  aiService: AIModelService
): Promise<string> => {
  const birthYear = user.birthDate ? new Date(user.birthDate).getFullYear() : new Date().getFullYear();
  const startAge = daYun.startYear - birthYear;
  const endAge = daYun.endYear - birthYear;
  const lifeStage = getLifeStageContext(startAge, endAge);

  const eventList = events.map(e => `[${e.year}年 | ${e.year - birthYear}岁] ${e.title}: ${e.description} (影响: ${e.impact})`).join("\n");
  const hasEvents = events.length > 0;

  const prompt = `
    你是一位能够洞察命运因果的"流年传记作家"和"五行能量分析师"。你的核心任务是**连接**：连接大运的抽象五行能量与用户真实发生的具体人生事件。
    
    【核心档案】：
    - 命主: ${user.name}
    - 本命日元 (Core Self): ${bazi.dayColumn} (代表自己)
    
    【时空背景 (The Stage)】：
    - 大运周期: ${daYun.ganZhi} (${daYun.startYear}-${daYun.endYear})
    - 年龄阶段: ${startAge}-${endAge}岁 (${lifeStage})
    - 能量关系: ${daYun.relationLabel} (${daYun.ganWuXing}${daYun.zhiWuXing})
    - 意象描述: ${daYun.relationDesc}
    
    【用户真实印记 (The Reality)】：
    ${eventList || "用户暂未记录具体事件。"}
    
    【深度分析指令】：
    ${hasEvents 
      ? `用户提供了上述真实发生的事件。请不要泛泛而谈！你必须**强行**分析这些事件为什么会发生在这个大运里？
         - 用五行生克解释因果。例如：如果大运是七杀（克身），用户记录了"离职"或"生病"，请指出这是金克木（或水克火等）的具体显化。
         - 用大运意象解释心境。例如：大运是食伤（泄秀），用户记录了"创作"或"创业"，请指出这是能量寻找出口的必然。
         - 将"社会情境"与"真实事件"结合。` 
      : `用户未提供具体事件。请基于【${lifeStage}】的普适规律与【${daYun.ganZhi}】的能量场，进行精准的预判与建议。`
    }

    请生成 JSON 响应：
    
    1. **summary**: (string) 30字以内的核心判词。${hasEvents ? '必须结合用户真实发生的大事进行总结。' : '基于大运能量的预测。'}
    2. **socialContext**: (string) 红尘羁绊分析 (120字)。${hasEvents ? '直接点评用户发生的这些事，指出它们背后的社会学意义（如：这是职场突围的代价，还是家庭责任的回归？）。' : '基于年龄段预测可能面临的社会压力。'}
    3. **energyField**: (string) 五行能量分析 (100字)。${hasEvents ? '解释大运五行是如何"促成"或"阻碍"上述事件发生的？是相生之喜，还是相克之痛？' : '分析大运五行对日主的生克关系。'}
    4. **consciousness**: (string) 灵性觉知 (80字)。${hasEvents ? '这些经历（无论好坏）是为了教会命主什么？' : '这十年灵魂渴望学习什么课题？'}
  `;

  const response = await aiService.generateJSON<TimelineAIResponse>(
    prompt,
    {
      type: 'object',
      properties: {
        summary: { type: 'string', description: '30字以内的核心判词' },
        socialContext: { type: 'string', description: '红尘羁绊分析 (120字)' },
        energyField: { type: 'string', description: '五行能量分析 (100字)' },
        consciousness: { type: 'string', description: '灵性觉知 (80字)' }
      },
      required: ['summary', 'socialContext', 'energyField', 'consciousness']
    },
    { maxTokens: 2000 }
  );

  return JSON.stringify(response);
};
