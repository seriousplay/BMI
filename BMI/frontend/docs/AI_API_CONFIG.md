# AI API配置指南

本文档介绍如何配置北冥智学平台支持的各种大语言模型API。

## 📋 支持的LLM提供商

- **OpenAI GPT-4**: 国外主流AI模型，功能强大
- **Anthropic Claude-3**: 注重安全性和有用性的AI助手
- **百度文心一言**: 百度开发的中文大语言模型
- **阿里云通义千问**: 阿里巴巴开发的多模态大模型

## 🔧 配置步骤

### 1. 基础环境配置

复制环境变量模板：
```bash
cp .env.example .env
```

### 2. 阿里云通义千问（推荐）

#### 2.1 获取API Key

1. 访问[阿里云DashScope控制台](https://dashscope.console.aliyun.com/)
2. 登录/注册阿里云账号
3. 开通DashScope服务
4. 在API-KEY管理页面创建API Key

#### 2.2 配置环境变量

在 `.env` 文件中配置：
```bash
# 阿里云通义千问配置
VITE_ALIYUN_API_KEY=sk-your-actual-api-key-here
VITE_DASHSCOPE_API_KEY=sk-your-actual-api-key-here

# 设置默认LLM提供商为千问
VITE_DEFAULT_LLM_PROVIDER=qianwen
```

#### 2.3 API调用限制

- **免费额度**: 每月100万token
- **计费方式**: 按token使用量计费
- **并发限制**: 20次/分钟（免费用户）
- **支持模型**: qwen-turbo, qwen-plus, qwen-max

### 3. OpenAI GPT-4

#### 3.1 获取API Key

1. 访问[OpenAI平台](https://platform.openai.com/)
2. 注册账号并完成验证
3. 在API Keys页面创建新的API密钥

#### 3.2 配置环境变量

```bash
# OpenAI GPT-4 配置
VITE_OPENAI_API_KEY=sk-your-openai-api-key-here
```

#### 3.3 注意事项

- **需要海外信用卡**进行验证
- **需要科学上网**访问API
- **计费较高**，建议设置使用限额

### 4. Anthropic Claude-3

#### 4.1 获取API Key

1. 访问[Anthropic控制台](https://console.anthropic.com/)
2. 注册账号并申请API访问
3. 创建API密钥

#### 4.2 配置环境变量

```bash
# Anthropic Claude-3 配置
VITE_ANTHROPIC_API_KEY=your-anthropic-api-key-here
```

### 5. 百度文心一言

#### 5.1 获取API Key

1. 访问[百度智能云控制台](https://console.bce.baidu.com/)
2. 开通文心一言服务
3. 获取API Key和Secret Key
4. 通过API Key和Secret Key获取Access Token

#### 5.2 配置环境变量

```bash
# 百度文心一言配置
VITE_BAIDU_API_KEY=your-baidu-api-key
VITE_BAIDU_SECRET_KEY=your-baidu-secret-key
VITE_BAIDU_ACCESS_TOKEN=your-baidu-access-token
```

## ⚙️ 高级配置

### AI参数调整

```bash
# AI配置参数
VITE_AI_TEMPERATURE=0.7          # 控制回答的随机性(0-2)
VITE_AI_MAX_TOKENS=2048          # 最大token数
VITE_DEFAULT_LLM_PROVIDER=qianwen # 默认使用的LLM提供商
```

### 多模型负载均衡

系统会自动根据API可用性进行切换：

1. **主模型不可用**时自动切换到备用模型
2. **API限流**时会暂时使用其他提供商
3. **成本控制**可以设置优先级顺序

## 🚀 快速开始

### 推荐配置（仅使用千问）

对于国内用户，推荐仅配置通义千问：

```bash
# 1. 只配置千问API
VITE_DASHSCOPE_API_KEY=sk-your-dashscope-key
VITE_DEFAULT_LLM_PROVIDER=qianwen

# 2. 其他LLM留空即可
VITE_OPENAI_API_KEY=
VITE_ANTHROPIC_API_KEY=
VITE_BAIDU_ACCESS_TOKEN=
```

### 测试配置

配置完成后，重启开发服务器测试：

```bash
npm run dev
```

在AI教学助手中测试对话功能，确认API调用正常。

## 🔒 安全注意事项

### 1. API密钥安全

- **不要**将API密钥提交到版本控制系统
- **不要**在前端代码中硬编码API密钥
- **定期轮换**API密钥
- **设置合理的使用限额**

### 2. 成本控制

- **设置月度预算**限制
- **监控API调用次数**
- **实现本地缓存**减少重复请求
- **设置请求频率限制**

### 3. 数据隐私

- **不要发送敏感信息**到AI模型
- **了解各厂商的数据处理政策**
- **考虑数据本地化**要求

## ❗ 常见问题

### Q: 千问API调用失败？

**A: 检查以下几点：**

1. API Key是否正确且有效
2. 账户余额是否充足
3. 是否超出调用频率限制
4. 网络连接是否正常

### Q: 如何切换LLM提供商？

**A: 修改环境变量：**

```bash
# 切换到GPT-4
VITE_DEFAULT_LLM_PROVIDER=gpt-4

# 切换到Claude-3
VITE_DEFAULT_LLM_PROVIDER=claude-3

# 切换到文心一言
VITE_DEFAULT_LLM_PROVIDER=wenxin
```

### Q: 如何调试API调用？

**A: 检查浏览器控制台：**

1. 打开浏览器开发者工具
2. 查看Console面板的错误信息
3. 检查Network面板的API请求
4. 确认返回的错误码和信息

### Q: API响应太慢？

**A: 优化建议：**

1. 减少`max_tokens`参数
2. 降低`temperature`参数
3. 使用更快的模型版本
4. 考虑实现本地缓存

## 📞 支持与反馈

如果在配置过程中遇到问题，请：

1. 检查本文档的常见问题部分
2. 查看控制台错误日志
3. 联系技术支持团队

---

**更新时间**: 2024-01-16
**版本**: v1.0.0