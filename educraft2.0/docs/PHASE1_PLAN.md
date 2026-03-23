# Phase 1: 对话核心 - 开发计划

**阶段目标**: 实现可对话生成完整课程的MVP  
**时间周期**: Week 1-3 (3周)  
**验收标准**: 教师能用自然语言生成完整课程大纲  

---

## Week 1: 环境搭建 + 对话界面

### Day 1-2: 项目初始化

#### 任务清单
- [ ] 初始化Next.js项目
- [ ] 配置TypeScript严格模式
- [ ] 配置Tailwind CSS + shadcn/ui
- [ ] 配置ESLint + Prettier
- [ ] 配置Git工作流
- [ ] 创建基础目录结构

#### 验收标准
```
✅ 项目可正常启动
✅ 热更新正常工作
✅ 代码提交触发检查
✅ 基础组件可渲染
```

#### 交付物
```
educraft/
├── apps/web/
│   ├── src/
│   │   ├── app/           # Next.js App Router
│   │   ├── components/    # 组件
│   │   ├── hooks/         # 自定义Hooks
│   │   ├── lib/           # 工具函数
│   │   └── types/         # 类型定义
│   ├── public/
│   └── package.json
```

---

### Day 3-4: 对话界面开发

#### 任务清单
- [ ] 设计对话界面布局
- [ ] 实现消息列表组件
- [ ] 实现消息输入组件
- [ ] 实现消息气泡组件
- [ ] 实现加载状态
- [ ] 实现错误状态

#### 界面原型
```
┌─────────────────────────────────────────────────────────────┐
│  EduCraft AI                                    [设置] [我] │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  💬 对话区                                                   │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │
│                                                              │
│  🤖 AI助手                                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 您好！我是您的AI课程设计助手。                      │   │
│  │ 请告诉我您想设计什么课程？                          │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                              │
│  👤 您                                                      │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 我要设计一节45分钟的初中数学课，讲一元二次方程      │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                              │
│  🤖 AI助手                                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ [生成中...]                                         │   │
│  │ ⏳⏳⏳                                               │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                              │
│  ─────────────────────────────────────────────────────────  │
│                                                              │
│  ┌────────────────────────────────────┐  ┌────┐ ┌────┐    │
│  │ 输入消息...                        │  │ 📎 │ │ ➤  │    │
│  └────────────────────────────────────┘  └────┘ └────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

#### 组件清单
```typescript
// 核心组件
components/
├── chat/
│   ├── ChatContainer.tsx      # 对话容器
│   ├── MessageList.tsx        # 消息列表
│   ├── MessageBubble.tsx      # 消息气泡
│   ├── MessageInput.tsx       # 消息输入
│   ├── TypingIndicator.tsx    # 输入指示器
│   └── ErrorMessage.tsx       # 错误消息
```

#### 验收标准
```
✅ 界面美观，响应式适配
✅ 消息可正常显示
✅ 输入框可正常输入
✅ 发送按钮可点击
✅ 加载状态正常显示
```

---

### Day 5-7: AI集成 + 基础对话

#### 任务清单
- [ ] 集成Deepseek API
- [ ] 实现消息发送API
- [ ] 实现流式响应
- [ ] 实现错误处理
- [ ] 实现重试机制
- [ ] 连接前端界面

#### API设计
```typescript
// API端点
POST /api/chat/send
Request: {
  message: string;
  conversationId?: string;
}

Response: Stream<TextChunk>

// 流式响应格式
data: { chunk: string; done: false }
data: { chunk: ""; done: true; conversationId: string }
```

#### 前端实现
```typescript
// hooks/useChat.ts
export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  
  const sendMessage = async (content: string) => {
    // 添加用户消息
    setMessages(prev => [...prev, { role: 'user', content }]);
    setIsLoading(true);
    
    // 调用API
    const response = await fetch('/api/chat/send', {
      method: 'POST',
      body: JSON.stringify({ message: content }),
    });
    
    // 处理流式响应
    const reader = response.body?.getReader();
    // ... 流式处理逻辑
  };
  
  return { messages, isLoading, sendMessage };
}
```

#### 验收标准
```
✅ 可正常调用Deepseek API
✅ 流式响应正常显示
✅ 错误时显示友好提示
✅ 网络异常可重试
✅ 响应时间<5秒
```

---

## Week 2: 上下文管理 + 多轮对话

### Day 8-10: 对话上下文管理

#### 任务清单
- [ ] 设计上下文数据结构
- [ ] 实现上下文提取
- [ ] 实现上下文持久化
- [ ] 实现上下文恢复
- [ ] 设计上下文压缩策略

#### 上下文模型
```typescript
interface ConversationContext {
  // 基本信息
  subject?: string;           // 学科
  grade?: string;             // 年级
  topic?: string;             // 主题
  duration?: number;          // 课时
  
  // 教学目标
  objectives?: string[];
  
  // 当前状态
  currentPhase?: 'outline' | 'content' | 'refinement';
  
  // 已生成内容
  generatedOutline?: Outline;
  generatedContent?: Content;
  
  // 用户偏好
  preferences?: {
    teachingStyle?: string;
    difficulty?: string;
  };
}

// 上下文提取Prompt
const contextExtractionPrompt = `
从以下对话中提取课程设计上下文信息：

对话历史：
{{conversationHistory}}

请提取并返回JSON格式：
{
  "subject": "学科",
  "grade": "年级", 
  "topic": "主题",
  "duration": 课时分钟数,
  "objectives": ["目标1", "目标2"],
  "currentPhase": "当前阶段"
}
`;
```

#### 验收标准
```
✅ 可从对话中提取上下文
✅ 上下文可正确持久化
✅ 对话恢复时上下文不丢失
✅ 长对话上下文可压缩
```

---

### Day 11-13: 多轮对话优化

#### 任务清单
- [ ] 实现意图识别
- [ ] 实现对话状态机
- [ ] 实现追问策略
- [ ] 实现对话分支
- [ ] 优化对话体验

#### 意图识别
```typescript
enum Intent {
  CREATE_COURSE = 'create_course',       // 创建课程
  MODIFY_OUTLINE = 'modify_outline',     // 修改大纲
  ADD_CONTENT = 'add_content',           // 添加内容
  ASK_QUESTION = 'ask_question',         // 提问
  GENERATE_CONTENT = 'generate_content', // 生成内容
  REFINE = 'refine',                     // 优化
  UNKNOWN = 'unknown'
}

// 意图识别Prompt
const intentRecognitionPrompt = `
分析用户输入，识别意图：

用户输入："{{userInput}}"
当前上下文：{{context}}

可能的意图：
- create_course: 创建新课程
- modify_outline: 修改现有大纲
- add_content: 添加教学内容
- ask_question: 询问问题
- generate_content: 生成内容
- refine: 优化改进

请返回最可能的意图和置信度。
`;
```

#### 对话状态机
```typescript
type DialogState = 
  | 'idle'           // 空闲
  | 'collecting_info' // 收集信息
  | 'generating'     // 生成中
  | 'reviewing'      // 审阅中
  | 'refining';      // 优化中

interface DialogStateMachine {
  state: DialogState;
  transitions: {
    [key in DialogState]: {
      [intent: string]: DialogState;
    };
  };
}
```

#### 验收标准
```
✅ 可正确识别用户意图
✅ 对话流程顺畅自然
✅ 支持多轮迭代优化
✅ 缺失信息时主动追问
✅ 对话历史可回溯
```

---

### Day 14: 集成测试

#### 测试场景
```
场景1: 完整课程生成
1. 用户: "我要设计一节数学课"
2. AI: 询问年级和主题
3. 用户: "初中，一元二次方程"
4. AI: 生成完整大纲
5. 用户: "导入环节再生动一些"
6. AI: 优化导入环节
7. 用户: "生成详细教案"
8. AI: 生成详细内容

场景2: 信息收集
1. 用户: "设计课程"
2. AI: 逐步询问必要信息
3. 用户: 逐步回答
4. AI: 确认信息完整后生成

场景3: 错误处理
1. 网络中断时友好提示
2. 生成失败时可重试
3. 输入不清晰时追问
```

#### 验收标准
```
✅ 完整流程可跑通
✅ 边界情况处理正确
✅ 错误处理友好
✅ 性能满足要求
```

---

## Week 3: 优化迭代 + 教师测试

### Day 15-17: 生成质量优化

#### 任务清单
- [ ] 优化Prompt模板
- [ ] 实现Few-Shot示例
- [ ] 实现输出格式化
- [ ] 实现质量检查
- [ ] A/B测试不同Prompt

#### Prompt优化
```typescript
// 大纲生成Prompt v2
const outlineGenerationPrompt = `
你是一位资深数学教研员，擅长设计符合新课标要求的课程。

请为以下主题设计教学大纲：

【课程信息】
- 学科：{{subject}}
- 主题：{{topic}}
- 年级：{{grade}}
- 课时：{{duration}}分钟

【设计要求】
1. 符合{{grade}}学生认知发展水平
2. 体现数学核心素养（抽象、推理、建模）
3. 包含情境导入、探究建构、应用迁移三阶段
4. 每个环节注明师生活动和时间分配

【输出格式】
{
  "phases": [
    {
      "name": "阶段名称",
      "duration": 分钟数,
      "objective": "阶段目标",
      "activities": [
        {
          "name": "活动名称",
          "type": "活动类型",
          "description": "活动描述",
          "teacherAction": "教师行为",
          "studentAction": "学生行为",
          "duration": 分钟数
        }
      ]
    }
  ]
}

【示例】
{{fewShotExamples}}
`;
```

#### 验收标准
```
✅ 生成大纲结构完整
✅ 内容符合教学规律
✅ 时间分配合理
✅ 师生活动具体可操作
✅ 教师评分>4分
```

---

### Day 18-19: 用户体验优化

#### 任务清单
- [ ] 优化界面动画
- [ ] 优化加载体验
- [ ] 添加快捷操作
- [ ] 优化移动端适配
- [ ] 添加新手引导

#### 快捷操作
```
快捷指令:
/大纲 - 快速生成大纲
/内容 - 生成详细内容
/问题 - 设计课堂提问
/调整 [环节] - 调整指定环节
/保存 - 保存当前课程

快捷按钮:
[生成大纲] [添加活动] [调整时间] [保存课程]
```

#### 验收标准
```
✅ 界面流畅无卡顿
✅ 加载体验良好
✅ 快捷操作可用
✅ 移动端体验良好
✅ 新手可快速上手
```

---

### Day 20-21: 教师测试

#### 测试计划
```
测试对象: 5位初中数学教师
测试场景:
1. 首次使用完成课程设计
2. 使用对话优化课程
3. 导出课程内容

测试指标:
- 任务完成率: >80%
- 平均用时: <30分钟
- 满意度评分: >4分
- NPS评分: >50
```

#### 反馈收集
```
问卷内容:
1. 整体体验评分 (1-5)
2. 对话交互满意度 (1-5)
3. 生成内容质量 (1-5)
4. 最满意的功能
5. 最需要改进的地方
6. 是否愿意推荐给同事
```

#### 验收标准
```
✅ 5位教师完成测试
✅ 平均评分>4分
✅ 收集到有效反馈
✅ 识别出关键改进点
```

---

## 技术规范

### 代码规范
```typescript
// 组件规范
interface ComponentProps {
  // Props定义
}

export function ComponentName({ prop1, prop2 }: ComponentProps) {
  // 组件实现
}

// Hook规范
export function useHookName() {
  // Hook实现
  return { data, loading, error };
}

// API规范
export async function apiFunction(params: Params): Promise<Result> {
  // API实现
}
```

### 测试规范
```typescript
// 单元测试
describe('ComponentName', () => {
  it('should render correctly', () => {
    // 测试代码
  });
  
  it('should handle user interaction', () => {
    // 测试代码
  });
});

// E2E测试
test('complete course generation flow', async () => {
  // 测试代码
});
```

---

## 风险管理

| 风险 | 概率 | 影响 | 应对 |
|------|------|------|------|
| AI响应慢 | 中 | 高 | 流式输出+优化Prompt |
| 生成质量不稳定 | 中 | 高 | 多模型备份+持续优化 |
| 教师反馈不佳 | 低 | 高 | 早期介入+快速迭代 |
| 技术实现复杂 | 中 | 中 | 分阶段交付+简化范围 |

---

## 每日站会模板

```
日期: YYYY-MM-DD
参与者: [前端] [后端] [AI]

昨日完成:
- [姓名]: 完成的任务

今日计划:
- [姓名]: 计划的任务

阻塞问题:
- [姓名]: 遇到的问题

需要帮助:
- [姓名]: 需要的支持
```

---

## 阶段验收清单

### 功能验收
- [ ] 教师能用自然语言创建对话
- [ ] AI能正确理解意图
- [ ] 可生成完整课程大纲
- [ ] 支持多轮对话优化
- [ ] 对话历史可保存

### 质量验收
- [ ] 单元测试覆盖率>80%
- [ ] E2E测试通过
- [ ] 代码审查通过
- [ ] 性能测试通过

### 用户验收
- [ ] 5位教师完成测试
- [ ] 平均评分>4分
- [ ] 关键问题已修复

---

**Phase 1 负责人**: [待定]  
**开始日期**: Week 1 Day 1  
**预计结束**: Week 3 Day 21  
**状态**: 待启动

---

*Phase 1 开发计划制定: 2026-03-23*  
*制定人: Q (总协调)*  
*状态: 已制定，待团队确认*
