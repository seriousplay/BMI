# 天道决策 - 紧急修复任务清单

> 基于2026-01-02安全性与稳定性审计报告
> 本清单包含必须在**本周内**完成的紧急修复任务

---

## 🔴 今天必须完成 (Day 1)

### ✅ 任务1: 移除代码中的硬编码密钥
**文件**: `supabaseClient.ts`
**当前风险**: 🔴 严重

**待修复代码**:
```typescript
// ❌ 当前代码 (Line 5-6)
const supabaseUrl = import.meta.env.VITE_SUPABASE_URL || 'https://uspohbkmqzgnirfmuurx.supabase.co';
const supabaseKey = import.meta.env.VITE_SUPABASE_ANON_KEY || 'eyJhbGci...';
```

**修复后代码**:
```typescript
// ✅ 修复代码
const supabaseUrl = import.meta.env.VITE_SUPABASE_URL;
const supabaseKey = import.meta.env.VITE_SUPABASE_ANON_KEY;

if (!supabaseUrl || !supabaseKey) {
  throw new Error('❌ Supabase配置缺失。请在.env文件中设置VITE_SUPABASE_URL和VITE_SUPABASE_ANON_KEY');
}

export const supabase = createClient(supabaseUrl, supabaseKey);
```

- [ ] 修改代码
- [ ] 本地测试
- [ ] 提交commit

---

### ✅ 任务2: 确认.env文件安全
**风险**: 🔴 严重

**检查步骤**:
```bash
# 1. 检查.env是否被Git追踪
git ls-files | grep "\.env$"

# 如果有输出，说明.env已被追踪，执行下面的命令：
git rm --cached .env
git commit -m "chore: remove .env from git tracking"

# 2. 检查Git历史中是否存在.env
git log --all --full-history -- ".env"

# 如果有历史记录，需要清理（危险操作，建议咨询DevOps）
# git filter-branch --force --index-filter \
#   'git rm --cached --ignore-unmatch .env' \
#   --prune-empty --tag-name-filter cat -- --all
```

**更新.gitignore**:
```bash
# 添加以下内容到.gitignore
echo "" >> .gitignore
echo "# Environment variables (CRITICAL - DO NOT COMMIT)" >> .gitignore
echo ".env" >> .gitignore
echo ".env.local" >> .gitignore
echo ".env.*.local" >> .gitignore
echo ".env.development" >> .gitignore
echo ".env.production" >> .gitignore
echo "" >> .gitignore
echo "# Sensitive files" >> .gitignore
echo "*.pem" >> .gitignore
echo "*.key" >> .gitignore
echo "credentials/" >> .gitignore
```

**检查清单**:
- [ ] .env已从Git追踪中移除
- [ ] .gitignore已更新
- [ ] 提交.gitignore修改
- [ ] 如果.env曾被提交，已在Supabase/AI平台重新生成所有密钥

---

### ✅ 任务3: 撤销已泄露的API密钥
**如果.env曾被提交到Git，必须执行此步骤**

**Supabase密钥撤销**:
1. 登录Supabase Dashboard: https://app.supabase.com
2. 选择项目 `uspohbkmqzgnirfmuurx`
3. Settings → API → Reset API Key → 生成新的anon key
4. 更新本地.env文件

**AI服务密钥撤销**:
- [ ] **通义千问**: https://dashscope.console.aliyun.com/apiKey
- [ ] **智谱AI**: https://open.bigmodel.cn/dev/api#new_key
- [ ] **DeepSeek**: https://platform.deepseek.com/api_keys
- [ ] **Gemini**: https://makersuite.google.com/app/apikey

**检查清单**:
- [ ] 所有密钥已重新生成
- [ ] 新密钥已更新到.env
- [ ] 旧密钥已在平台上禁用
- [ ] 已通知团队成员更新本地.env

---

## 🟡 本周必须完成 (Week 1)

### ✅ 任务4: 移除localStorage中的API密钥存储
**文件**: `App.tsx`, `AIConfigView.tsx`, `services/energyAnalysisService.ts`
**风险**: 🔴 严重

**创建新文件**: `utils/secureConfig.ts`
```typescript
import { AppError, ErrorType } from './errorHandler';

class SecureConfigManager {
  private static instance: SecureConfigManager;

  private constructor() {}

  static getInstance(): SecureConfigManager {
    if (!SecureConfigManager.instance) {
      SecureConfigManager.instance = new SecureConfigManager();
    }
    return SecureConfigManager.instance;
  }

  getAPIKey(provider: 'tongyi' | 'zhipu' | 'deepseek' | 'gemini'): string {
    const envKey = `VITE_${provider.toUpperCase()}_API_KEY`;
    const apiKey = import.meta.env[envKey];

    if (!apiKey) {
      throw new AppError(
        ErrorType.VALIDATION,
        '系统配置错误，请联系管理员',
        `Missing API key for ${provider}`
      );
    }

    return apiKey;
  }

  // 移除所有localStorage中的API密钥
  cleanupLegacyKeys(): void {
    const keysToRemove = [
      'tongyi_api_key',
      'zhipu_api_key',
      'deepseek_api_key',
      'gemini_api_key'
    ];

    keysToRemove.forEach(key => {
      if (localStorage.getItem(key)) {
        console.warn(`Removing legacy API key from localStorage: ${key}`);
        localStorage.removeItem(key);
      }
    });
  }
}

export const secureConfig = SecureConfigManager.getInstance();
```

**修改所有使用localStorage获取API密钥的地方**:

**App.tsx (Line 93-109)** - 替换为:
```typescript
// ❌ 删除这些代码
// const savedProvider = localStorage.getItem('ai_provider') as 'tongyi' | 'zhipu' | 'deepseek' | 'gemini' || 'tongyi';
// let apiKey: string;
// if (savedProvider === 'tongyi') {
//   apiKey = import.meta.env.VITE_TONGYI_API_KEY || localStorage.getItem('tongyi_api_key') || '';
// } else if ...

// ✅ 新代码
import { secureConfig } from './utils/secureConfig';

const savedProvider = localStorage.getItem('ai_provider') as 'tongyi' | 'zhipu' | 'deepseek' | 'gemini' || 'tongyi';
const apiKey = secureConfig.getAPIKey(savedProvider);
const model = savedProvider === 'tongyi' ? 'qwen-turbo' :
              savedProvider === 'zhipu' ? 'glm-4' :
              savedProvider === 'gemini' ? 'gemini-1.5-flash' : 'deepseek-chat';
```

**检查清单**:
- [ ] 创建`utils/secureConfig.ts`
- [ ] 修改`App.tsx`
- [ ] 修改`AIConfigView.tsx`
- [ ] 修改`services/energyAnalysisService.ts`
- [ ] 删除AIConfigView中的密钥输入UI（如果存在）
- [ ] 测试所有AI功能
- [ ] 提交commit

---

### ✅ 任务5: 添加API调用超时和重试机制
**新建文件**: `utils/apiClient.ts`
**风险**: 🟡 高

```typescript
import { AppError, ErrorType } from './errorHandler';
import * as Sentry from '@sentry/react';

export interface FetchOptions extends RequestInit {
  timeout?: number;
  retries?: number;
  retryDelay?: number;
}

export class APIClient {
  /**
   * 带超时和重试的fetch
   */
  static async fetchWithRetry(
    url: string,
    options: FetchOptions = {}
  ): Promise<Response> {
    const {
      timeout = 30000, // 30秒
      retries = 3,
      retryDelay = 1000,
      ...fetchOptions
    } = options;

    let lastError: Error | null = null;

    for (let attempt = 0; attempt < retries; attempt++) {
      try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), timeout);

        const response = await fetch(url, {
          ...fetchOptions,
          signal: controller.signal
        });

        clearTimeout(timeoutId);

        // 5xx错误重试
        if (response.status >= 500 && response.status < 600 && attempt < retries - 1) {
          console.warn(`Server error ${response.status}, retrying... (${attempt + 1}/${retries})`);
          await this.delay(retryDelay * Math.pow(2, attempt)); // 指数退避
          continue;
        }

        return response;

      } catch (error: any) {
        lastError = error;

        // 超时或网络错误，重试
        if (
          (error.name === 'AbortError' || error.message?.includes('fetch')) &&
          attempt < retries - 1
        ) {
          console.warn(`Request failed, retrying... (${attempt + 1}/${retries})`, error.message);

          Sentry.addBreadcrumb({
            category: 'network',
            message: `Request retry ${attempt + 1}`,
            level: 'warning',
            data: { url, error: error.message }
          });

          await this.delay(retryDelay * Math.pow(2, attempt));
          continue;
        }

        // 不重试，抛出错误
        throw error;
      }
    }

    throw lastError || new Error('Request failed after retries');
  }

  private static delay(ms: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, ms));
  }
}
```

**修改aiModelService.ts中的所有fetch调用**:
```typescript
// ❌ 旧代码
const response = await fetch(url, {
  method: 'POST',
  headers: { ... },
  body: JSON.stringify(body)
});

// ✅ 新代码
import { APIClient } from '../utils/apiClient';

const response = await APIClient.fetchWithRetry(url, {
  method: 'POST',
  headers: { ... },
  body: JSON.stringify(body),
  timeout: 30000,
  retries: 3
});
```

**检查清单**:
- [ ] 创建`utils/apiClient.ts`
- [ ] 修改`services/aiModelService.ts`中的TongyiService
- [ ] 修改ZhipuService
- [ ] 修改DeepSeekService
- [ ] 修改GeminiService
- [ ] 测试超时场景
- [ ] 测试重试机制
- [ ] 提交commit

---

### ✅ 任务6: 实现Rate Limiting
**新建文件**: `utils/rateLimiter.ts`
**风险**: 🟡 中等

```typescript
import { AppError, ErrorType } from './errorHandler';

interface RateLimitConfig {
  maxRequests: number;
  windowMs: number;
}

class RateLimiter {
  private requests: Map<string, number[]> = new Map();
  private config: RateLimitConfig;

  constructor(config: RateLimitConfig = { maxRequests: 10, windowMs: 60000 }) {
    this.config = config;
  }

  async checkLimit(userId: string): Promise<void> {
    const now = Date.now();
    const userRequests = this.requests.get(userId) || [];

    // 清除过期请求
    const validRequests = userRequests.filter(
      timestamp => now - timestamp < this.config.windowMs
    );

    if (validRequests.length >= this.config.maxRequests) {
      const oldestRequest = Math.min(...validRequests);
      const resetTime = new Date(oldestRequest + this.config.windowMs);

      throw new AppError(
        ErrorType.NETWORK,
        `请求过于频繁，请在 ${resetTime.toLocaleTimeString()} 后重试`,
        'Rate limit exceeded',
        { userId, requests: validRequests.length, limit: this.config.maxRequests }
      );
    }

    validRequests.push(now);
    this.requests.set(userId, validRequests);
  }

  reset(userId: string): void {
    this.requests.delete(userId);
  }
}

// AI调用速率限制：每分钟10次
export const aiRateLimiter = new RateLimiter({
  maxRequests: 10,
  windowMs: 60 * 1000
});

// 数据库查询速率限制：每分钟50次
export const dbRateLimiter = new RateLimiter({
  maxRequests: 50,
  windowMs: 60 * 1000
});
```

**在aiModelService.ts中应用**:
```typescript
import { aiRateLimiter } from '../utils/rateLimiter';

export abstract class BaseAIService implements AIModelService {
  // ...

  async generate(prompt: string, options?: GenerateOptions): Promise<string> {
    // 获取当前用户ID
    const userId = await this.getCurrentUserId();

    // 检查速率限制
    await aiRateLimiter.checkLimit(userId);

    // 继续原有逻辑...
  }

  private async getCurrentUserId(): Promise<string> {
    const { data: { user } } = await supabase.auth.getUser();
    return user?.id || 'anonymous';
  }
}
```

**检查清单**:
- [ ] 创建`utils/rateLimiter.ts`
- [ ] 修改`services/aiModelService.ts`中的BaseAIService
- [ ] 测试速率限制（连续发送11个请求）
- [ ] 确认错误提示友好
- [ ] 提交commit

---

### ✅ 任务7: 添加输入验证
**新建文件**: `utils/inputValidator.ts`

```typescript
import { AppError, ErrorType } from './errorHandler';
import { UserProfile } from '../types';

export class InputValidator {
  /**
   * 验证占卜问题
   */
  static validateDivinationQuestion(question: string): void {
    if (!question || question.trim().length === 0) {
      throw new AppError(
        ErrorType.VALIDATION,
        '请输入您的问题',
        'Question is empty'
      );
    }

    if (question.length > 500) {
      throw new AppError(
        ErrorType.VALIDATION,
        '问题长度不能超过500字',
        `Question too long: ${question.length} characters`
      );
    }

    // XSS防护：检查HTML标签
    const htmlPattern = /<[^>]*>/g;
    if (htmlPattern.test(question)) {
      throw new AppError(
        ErrorType.VALIDATION,
        '问题不能包含HTML标签',
        'HTML tags detected in question'
      );
    }
  }

  /**
   * 验证用户档案
   */
  static validateUserProfile(profile: UserProfile): void {
    // 姓名验证
    if (!profile.name || profile.name.trim().length === 0) {
      throw new AppError(
        ErrorType.VALIDATION,
        '请输入姓名',
        'Name is required'
      );
    }

    if (profile.name.length > 50) {
      throw new AppError(
        ErrorType.VALIDATION,
        '姓名长度不能超过50字',
        'Name too long'
      );
    }

    // 出生日期验证
    if (!profile.birthDate || !/^\d{4}-\d{2}-\d{2}$/.test(profile.birthDate)) {
      throw new AppError(
        ErrorType.VALIDATION,
        '出生日期格式不正确，应为YYYY-MM-DD',
        'Invalid birth date format'
      );
    }

    const birthDate = new Date(profile.birthDate);
    const now = new Date();
    const minDate = new Date('1900-01-01');

    if (birthDate > now) {
      throw new AppError(
        ErrorType.VALIDATION,
        '出生日期不能晚于今天',
        'Birth date in future'
      );
    }

    if (birthDate < minDate) {
      throw new AppError(
        ErrorType.VALIDATION,
        '出生日期不能早于1900年',
        'Birth date too old'
      );
    }

    // 出生时间验证
    if (profile.birthTime && !/^\d{2}:\d{2}$/.test(profile.birthTime)) {
      throw new AppError(
        ErrorType.VALIDATION,
        '出生时间格式不正确，应为HH:MM',
        'Invalid birth time format'
      );
    }

    // 经纬度验证
    if (typeof profile.longitude !== 'number' || profile.longitude < -180 || profile.longitude > 180) {
      throw new AppError(
        ErrorType.VALIDATION,
        '经度超出有效范围（-180至180）',
        `Invalid longitude: ${profile.longitude}`
      );
    }

    if (typeof profile.latitude !== 'number' || profile.latitude < -90 || profile.latitude > 90) {
      throw new AppError(
        ErrorType.VALIDATION,
        '纬度超出有效范围（-90至90）',
        `Invalid latitude: ${profile.latitude}`
      );
    }
  }

  /**
   * 通用字符串清理（防XSS）
   */
  static sanitizeString(input: string): string {
    return input
      .replace(/<[^>]*>/g, '') // 移除HTML标签
      .replace(/[<>\"']/g, '') // 移除特殊字符
      .trim();
  }
}
```

**在App.tsx和ProfileSettings.tsx中应用**:
```typescript
import { InputValidator } from './utils/inputValidator';

// 在提交问题前验证
const handleSubmitQuestion = () => {
  try {
    InputValidator.validateDivinationQuestion(divination.question);
    setStep('meditation');
  } catch (error) {
    if (error instanceof AppError) {
      alert(error.userMessage);
    }
  }
};

// 在保存档案前验证
const handleSaveProfile = async (profile: UserProfile) => {
  try {
    InputValidator.validateUserProfile(profile);
    await saveProfile(profile);
  } catch (error) {
    if (error instanceof AppError) {
      alert(error.userMessage);
    }
  }
};
```

**检查清单**:
- [ ] 创建`utils/inputValidator.ts`
- [ ] 修改`App.tsx`添加问题验证
- [ ] 修改`components/ProfileSettings.tsx`添加档案验证
- [ ] 测试各种边界情况
- [ ] 提交commit

---

## 📋 每日检查清单

### 每天下班前

- [ ] 运行`git status`确认没有.env文件在待提交列表中
- [ ] 检查新代码是否有硬编码的密钥或密码
- [ ] 确认所有console.log中没有打印敏感信息
- [ ] 测试修改的功能是否正常工作

### 每天早上

- [ ] 查看Sentry错误报告
- [ ] 检查是否有新的安全告警
- [ ] 更新本任务清单的完成状态

---

## 🎯 完成标准

### Week 1结束时

**必须达成**:
- ✅ 所有P0任务完成
- ✅ 代码中无硬编码密钥
- ✅ .env未被Git追踪
- ✅ 如果密钥曾泄露，已全部重新生成
- ✅ localStorage不存储API密钥
- ✅ 所有API调用有超时和重试
- ✅ 实施了Rate Limiting
- ✅ 关键输入有验证

**测试验证**:
```bash
# 1. 检查Git状态
git status # 不应显示.env

# 2. 搜索硬编码密钥
grep -r "sk-" --include="*.ts" --include="*.tsx" .
grep -r "eyJhbGci" --include="*.ts" --include="*.tsx" .
# 应该没有输出

# 3. 检查localStorage
# 打开浏览器控制台执行:
# Object.keys(localStorage).filter(k => k.includes('api_key'))
# 应该返回空数组 []

# 4. 功能测试
npm run dev
# 测试占卜功能是否正常
# 测试AI是否能正常响应
# 测试速率限制（连续发送11个请求应该被拒绝）
```

---

## 📞 遇到问题联系

- **Git历史清理**: DevOps团队
- **密钥重新生成**: 各服务平台管理员
- **代码审查**: 技术Lead
- **紧急问题**: 立即上报项目经理

---

## 📝 进度追踪

| 日期 | 完成任务 | 负责人 | 备注 |
|------|---------|--------|------|
| 2026-01-02 | | | |
| 2026-01-03 | | | |
| 2026-01-04 | | | |
| 2026-01-05 | | | |
| 2026-01-06 | | | |
| 2026-01-07 | | | 周末review |

---

**重要提醒**:
1. 每完成一个任务，立即提交commit
2. Commit message格式: `fix(security): 任务描述`
3. 每天下班前更新本清单
4. Week 1结束时进行团队code review
