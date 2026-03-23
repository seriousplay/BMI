# Ralph 快速入门指南

## 什么是 Ralph？

Ralph 是一个自主 AI agent loop，可以自动执行产品需求文档（PRD）中的用户故事。它反复调用 Claude Code，每次迭代都使用全新的上下文，直到所有任务完成。

## 项目结构

```
educraft2.0/
├── scripts/ralph/          # Ralph 脚本和模板
│   ├── ralph.sh           # 主循环脚本
│   └── CLAUDE.md          # Claude Code 提示模板
├── .claude/skills/         # Claude Code 技能
│   ├── prd/               # PRD 生成技能
│   └── ralph/             # PRD 转换技能
├── prd.json               # 当前 PRD（用户故事列表）
├── progress.txt           # 学习笔记和进展记录
└── .env.example           # 环境变量示例
```

## 两种开发模式

### 模式 1：手动开发（推荐）

适合：新手、需要精细控制的场景

```bash
# 1. 查看待完成的用户故事
cat prd.json | jq '.userStories[] | select(.passes == false)'

# 2. 选择一个故事，按照验收标准完成开发
# 例如：实现 /api/chat 路由

# 3. 运行质量检查
cd apps/web && npm run lint

# 4. 提交代码
git add .
git commit -m "feat: 实现 /api/chat 路由"

# 5. 更新 prd.json，将该故事的 passes 改为 true
# 6. 在 progress.txt 中记录学习笔记
```

### 模式 2：Ralph 自动循环

适合：高级用户、需要快速迭代大量任务

⚠️ **注意**: Ralph 会创建新分支并自动提交，建议先在测试环境尝试。

```bash
# 确保在 main 分支且工作目录干净
git checkout main
git status

# 运行 Ralph（10次迭代）
./scripts/ralph/ralph.sh --tool claude 10

# Ralph 会：
# 1. 创建 feature/phase1-chat-core 分支
# 2. 自动实现每个用户故事
# 3. 运行质量检查
# 4. 提交通过的代码
# 5. 更新 prd.json 和 progress.txt
```

## 当前 PRD 状态

查看当前进度：

```bash
# 查看所有故事
cat prd.json | jq '.userStories[] | {id, title, priority, passes}'

# 只看未完成的故事
cat prd.json | jq '.userStories[] | select(.passes == false)'

# 统计完成进度
echo "已完成: $(cat prd.json | jq '[.userStories[] | select(.passes == true)] | length')"
echo "总数: $(cat prd.json | jq '.userStories | length')"
```

## 使用 Ralph Skills

### /prd - 生成 PRD

当你需要为新功能创建需求文档时：

```
Load the prd skill and create a PRD for [功能描述]
```

示例：
```
Load the prd skill and create a PRD for 实现用户认证系统
```

### /ralph - 转换 PRD

将 Markdown PRD 转换为 prd.json 格式：

```
Load the ralph skill and convert tasks/prd-[feature-name].md to prd.json
```

## 质量检查

Ralph 会在每次迭代后运行以下检查：

```bash
# TypeScript 检查
cd apps/web && npm run lint

# 单元测试（未来）
cd apps/web && npm test

# 构建检查（未来）
cd apps/web && npm run build
```

## 学习笔记 (progress.txt)

每次迭代后，在 `progress.txt` 中记录：

- 发现的模式和约定
- 常见陷阱和解决方案
- API 使用示例
- 架构决策

这些笔记会被下个迭代的 AI 实例读取。

## 常见问题

### Q: Ralph 创建了错误的分支怎么办？
A: Ralph 会在每次运行时检查 `branchName`。如果改变了，会自动归档之前的运行。

### Q: 如何中断 Ralph？
A: 按 `Ctrl+C`。已提交的代码会保留，可以手动继续。

### Q: Ralph 运行太慢？
A: 每次迭代都是全新的 AI 实例，需要重新读取代码。这是正常的。

### Q: 如何添加新的用户故事？
A: 编辑 `prd.json`，在 `userStories` 数组中添加新故事。

## 下一步

1. **推荐**: 从手动模式开始，选择优先级 1 的故事
2. 阅读 `prd.json` 中的验收标准
3. 开始开发！
4. 完成后更新 `prd.json` 和 `progress.txt`

祝开发愉快！🚀
