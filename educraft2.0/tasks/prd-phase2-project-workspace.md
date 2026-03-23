# EduCraft AI 2.0 - Phase 2 PRD

**功能名称**: 项目空间（Project Workspace）

**目标**: 实现 GitHub 式的课程管理系统，支持版本控制、文件管理和协作功能

---

## 功能概述

Phase 1 实现了对话式课程生成，Phase 2 将实现"项目空间"，让教师可以：
1. 保存和管理生成的课程
2. 查看和回滚历史版本
3. 管理课程相关文件
4. 导出课程内容

---

## 用户故事

### Story 1: 课程列表页面
**优先级**: 1
**描述**: 教师需要查看所有创建的课程

**验收标准**:
- 创建 `/courses` 路由页面
- 显示课程列表（卡片视图）
- 每个课程卡片显示：标题、学科、年级、更新时间
- 支持筛选（按学科、年级）
- 支持搜索（按标题）
- 点击卡片进入课程详情页
- 添加"新建课程"按钮（跳转到对话界面）

### Story 2: 课程详情页
**优先级**: 1
**描述**: 查看单个课程的完整信息

**验收标准**:
- 创建 `/courses/[id]` 路由页面
- 显示课程基本信息（标题、描述、学科、年级、课时）
- 显示课程内容（markdown 渲染）
- 显示创建时间和最后更新时间
- 提供"编辑"按钮（重新进入对话）
- 提供"导出"按钮
- 提供"删除"按钮（带确认）

### Story 3: 本地存储课程数据
**优先级**: 1
**描述**: 使用 localStorage 持久化课程数据

**验收标准**:
- 创建 `lib/courseStorage.ts`
- 实现 `saveCourse(course)` - 保存课程
- 实现 `getCourses()` - 获取所有课程
- 实现 `getCourse(id)` - 获取单个课程
- 实现 `deleteCourse(id)` - 删除课程
- 实现 `updateCourse(id, data)` - 更新课程
- 数据结构包含：id, title, description, subject, grade, content, createdAt, updatedAt
- 添加数据验证和错误处理

### Story 4: 版本历史系统
**优先级**: 2
**描述**: 记录课程的所有修改历史

**验收标准**:
- 创建 `lib/versionManager.ts`
- 每次保存课程时自动创建版本快照
- 版本包含：版本号、修改时间、修改内容、修改说明
- 实现 `getVersions(courseId)` - 获取版本列表
- 实现 `getVersion(courseId, versionId)` - 获取特定版本
- 在课程详情页显示"版本历史"侧边栏
- 点击版本可以预览历史内容
- 提供"恢复到此版本"功能

### Story 5: 文件管理组件
**优先级**: 2
**描述**: 管理课程相关的附件文件

**验收标准**:
- 创建 `components/files/FileManager.tsx`
- 显示文件列表（名称、类型、大小、上传时间）
- 支持上传文件（拖拽 + 点击）
- 文件类型支持：PDF, Word, PPT, 图片
- 实现文件预览（PDF 和图片）
- 实现文件删除
- 文件存储在课程对象中（base64 或 URL）
- 显示文件大小（人性化格式）

### Story 6: 课程导出功能
**优先级**: 2
**描述**: 导出课程为多种格式

**验收标准**:
- 创建 `lib/exporter.ts`
- 支持 Markdown 导出（.md）
- 支持 PDF 导出（使用 jsPDF 或类似库）
- 支持 Word 导出（.docx）
- 导出内容包含：课程标题、描述、大纲、详细内容
- 在课程详情页添加导出按钮组
- 导出时显示加载状态
- 导出完成后自动下载文件

### Story 7: 课程卡片组件
**优先级**: 3
**描述**: 美观的课程展示卡片

**验收标准**:
- 创建 `components/course/CourseCard.tsx`
- 使用 shadcn/ui Card 组件
- 显示课程封面（默认或生成）
- 显示学科标签（彩色 Badge）
- 显示年级标签
- 显示最后更新时间（相对时间）
- 悬停效果（阴影、边框）
- 响应式布局（grid 自适应）
- 加载骨架屏状态

### Story 8: 搜索和筛选组件
**优先级**: 3
**描述**: 快速查找课程

**验收标准**:
- 创建 `components/course/CourseFilters.tsx`
- 学科下拉选择（语文、数学、英语等）
- 年级下拉选择（小学1-6、初中1-3、高中1-3）
- 搜索输入框（实时搜索）
- 清除筛选按钮
- 筛选结果实时更新
- 显示当前筛选条件标签
- 支持组合筛选

### Story 9: 空状态页面
**优先级**: 3
**描述**: 当没有课程时的友好提示

**验收标准**:
- 创建 `components/course/EmptyState.tsx`
- 显示插图（Icon 或 Image）
- 显示提示文字"还没有课程"
- 提供"开始创建"按钮（跳转到对话）
- 提供"查看示例"按钮（显示示例课程）
- 美观的布局和动画

### Story 10: 删除确认对话框
**优先级**: 3
**描述**: 防止误删课程

**验收标准**:
- 使用 shadcn/ui AlertDialog 组件
- 点击删除时弹出确认对话框
- 显示警告信息"删除后无法恢复"
- 显示课程标题
- 提供"取消"和"确认删除"按钮
- 确认后执行删除并关闭对话框
- 删除成功后显示 Toast 通知

---

## 数据模型

```typescript
interface Course {
  id: string;
  title: string;
  description: string;
  subject: string;
  grade: string;
  duration: number; // 分钟
  content: CourseContent;
  files: CourseFile[];
  versions: CourseVersion[];
  createdAt: Date;
  updatedAt: Date;
}

interface CourseContent {
  outline?: CourseOutline;
  details?: string; // markdown
  [key: string]: any;
}

interface CourseFile {
  id: string;
  name: string;
  type: string;
  size: number;
  url: string; // base64 或外部 URL
  uploadedAt: Date;
}

interface CourseVersion {
  id: string;
  version: string; // "1.0.0", "1.0.1", etc.
  message: string;
  content: CourseContent;
  createdAt: Date;
}
```

---

## 技术实现要点

### 状态管理
- 使用 React hooks (useState, useEffect)
- 课程数据存储在 localStorage
- 版本历史存储在课程对象中

### 文件存储
- 小文件（< 1MB）转换为 base64 存储
- 大文件使用外部存储 URL（Phase 3 实现）

### 导出功能
- Markdown: 直接生成 .md 文件
- PDF: 使用 jsPDF 或 print CSS
- Word: 使用 docx 库

### 路由
- `/courses` - 课程列表
- `/courses/[id]` - 课程详情
- `/courses/new` - 新建课程（跳转到对话）

---

## 验收标准

- [ ] 所有用户故事完成
- [ ] 单元测试覆盖率 > 70%
- [ ] E2E 测试覆盖核心流程
- [ ] ESLint 和 TypeScript 检查通过
- [ ] 移动端响应式适配
- [ ] 性能：页面加载 < 2秒

---

## 优先级说明

**P1 (必须)**: Story 1, 2, 3 - 核心功能
**P2 (重要)**: Story 4, 5, 6 - 增强功能
**P3 (可选)**: Story 7, 8, 9, 10 - 体验优化

---

**创建时间**: 2026-03-23
**预计完成**: Phase 2 Week 4-6 (3周)
