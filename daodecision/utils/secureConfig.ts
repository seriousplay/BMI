import { AppError, ErrorType } from './errorHandler';

/**
 * 安全配置管理器
 * 用于安全地获取API密钥，防止从localStorage读取
 */
class SecureConfigManager {
  private static instance: SecureConfigManager;

  private constructor() {
    // 清理遗留的不安全存储
    this.cleanupLegacyKeys();
  }

  static getInstance(): SecureConfigManager {
    if (!SecureConfigManager.instance) {
      SecureConfigManager.instance = new SecureConfigManager();
    }
    return SecureConfigManager.instance;
  }

  /**
   * 安全地获取API密钥（仅从环境变量）
   */
  getAPIKey(provider: 'tongyi' | 'zhipu' | 'deepseek' | 'gemini'): string {
    const envKey = `VITE_${provider.toUpperCase()}_API_KEY`;
    const apiKey = import.meta.env[envKey];

    if (!apiKey) {
      throw new AppError(
        ErrorType.VALIDATION,
        '系统配置错误，请联系管理员配置AI服务',
        `Missing API key for ${provider}. Environment variable ${envKey} is not set.`
      );
    }

    // 验证密钥格式（基本检查）
    if (apiKey.length < 10) {
      throw new AppError(
        ErrorType.VALIDATION,
        'API密钥格式不正确',
        `Invalid API key format for ${provider}`
      );
    }

    return apiKey;
  }

  /**
   * 获取AI模型名称
   */
  getModelName(provider: 'tongyi' | 'zhipu' | 'deepseek' | 'gemini'): string {
    const modelMap: Record<string, string> = {
      tongyi: 'qwen-turbo',
      zhipu: 'glm-4',
      deepseek: 'deepseek-chat',
      gemini: 'gemini-2.0-flash'  // 使用最新稳定版本（无需models/前缀）
    };

    return modelMap[provider];
  }

  /**
   * 清理localStorage中的遗留API密钥（安全措施）
   */
  private cleanupLegacyKeys(): void {
    if (typeof window === 'undefined') return;

    const keysToRemove = [
      'tongyi_api_key',
      'zhipu_api_key',
      'deepseek_api_key',
      'gemini_api_key',
      'api_key' // 通用密钥名
    ];

    let removedCount = 0;
    keysToRemove.forEach(key => {
      if (localStorage.getItem(key)) {
        console.warn(`[Security] Removing insecure API key from localStorage: ${key}`);
        localStorage.removeItem(key);
        removedCount++;
      }
    });

    if (removedCount > 0) {
      console.info(`[Security] Cleaned up ${removedCount} insecure API keys from localStorage`);
    }
  }

  /**
   * 获取当前配置的AI提供商
   */
  getCurrentProvider(): 'tongyi' | 'zhipu' | 'deepseek' | 'gemini' {
    const saved = localStorage.getItem('ai_provider') as 'tongyi' | 'zhipu' | 'deepseek' | 'gemini';

    // 验证保存的provider是否有对应的API密钥
    if (saved) {
      try {
        this.getAPIKey(saved);
        return saved;
      } catch (error) {
        console.warn(`Saved provider ${saved} has no API key, falling back to default`);
      }
    }

    // 默认顺序：tongyi -> zhipu -> deepseek -> gemini
    const providers: Array<'tongyi' | 'zhipu' | 'deepseek' | 'gemini'> = [
      'tongyi',
      'zhipu',
      'deepseek',
      'gemini'
    ];

    for (const provider of providers) {
      try {
        this.getAPIKey(provider);
        return provider;
      } catch (error) {
        continue;
      }
    }

    throw new AppError(
      ErrorType.VALIDATION,
      '未配置任何AI服务，请联系管理员',
      'No AI provider configured. Please set at least one API key in environment variables.'
    );
  }

  /**
   * 设置当前AI提供商（仅存储provider名称，不存储密钥）
   */
  setCurrentProvider(provider: 'tongyi' | 'zhipu' | 'deepseek' | 'gemini'): void {
    // 验证该provider是否有有效的API密钥
    this.getAPIKey(provider);

    // 只存储provider名称
    localStorage.setItem('ai_provider', provider);
  }
}

export const secureConfig = SecureConfigManager.getInstance();
