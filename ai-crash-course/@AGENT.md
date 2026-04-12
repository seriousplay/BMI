# Agent Build Instructions — AI Crash Course

## Project Type

This is a **content creation project**, not a software build project.

- **No compilation or build step required**
- **No test suite to run** (content quality is verified through review)
- **No dependencies to install**
- All content is in Markdown format

## Project Setup

No setup needed. The project is ready to work on immediately.

```bash
# Working directory
cd /Users/heyiqing/LLM/ai-crash-course/

# Key reference files
cat PRD.md           # Product requirements (source of truth)
cat COURSE_OUTLINE.md # Course outline and content specs (source of truth)
```

## File Organization

```
ai-crash-course/
├── PRD.md                          # Product requirements — DO NOT modify
├── COURSE_OUTLINE.md               # Course outline — DO NOT modify
├── PROMPT.md                       # Ralph development instructions
├── @fix_plan.md                    # Task priorities — UPDATE as tasks complete
├── @AGENT.md                       # This file
│
├── content/
│   └── cases/                      # Case library (Markdown files)
│       ├── writing/                # A类：写作与表达 (A01-A05)
│       ├── research/               # B类：信息检索与摘要 (B01-B04)
│       ├── planning/               # C类：规划与方案 (C01-C04)
│       └── skill-demo/             # D类：Skill 示例展示 (D01-D06)
│
├── skills/
│   ├── examples/                   # Official Skill examples (four-layer structure)
│   │   ├── weekly-report/          # D01 周报生成器
│   │   ├── client-email/           # D02 客户邮件助手
│   │   ├── competitor-analysis/    # D03 竞品快照
│   │   ├── interview-helper/       # D04 面试官助手
│   │   ├── code-review/            # D05 代码评审助手
│   │   └── study-notes/            # D06 学习笔记整理
│   └── SKILL_TEMPLATE.md           # Skill creation template
│
├── docs/
│   └── generated/                  # Generated documentation
└── logs/                           # Ralph operation logs
```

## Creating Content

### Case Files

Location: `content/cases/<category>/<id>-<name>.md`

Required sections:
```markdown
# <案例编号>: <案例名称>

## 场景描述
<!-- who, what, why — 真实工作场景（脱敏后） -->

## CRSPO 模板
### C — 背景
<!-- 我的角色、任务目标、受众对象、已有材料 -->
### R — 角色
<!-- AI 的专业身份、经验水平、沟通风格 -->
### S — 步骤
<!-- 标准三步法：先提问 → 给选项 → 自检清单 -->
### P — 目的
<!-- 一句话锚定最终目标 -->
### O — 输出约束
<!-- 格式约束、质量标准、绝对底线 -->

## 示例输出
<!-- AI 按上述 CRSPO 生成的示例结果 -->

## 评估标准
<!-- 判断输出质量的 checklist -->

## 教学要点
<!-- 这个案例要教给学员什么关键洞察 -->
```

### Skill Files

Location: `skills/examples/<skill-name>/`

Required structure:
```
<skill-name>/
├── SKILL.md              # 核心手册（必填）
├── references/           # 参考资料
│   └── standards.md      # 行业标准或参考规范
├── assets/               # 资产库
│   └── template.md       # 固定输出模板
└── README.md             # 使用说明
```

SKILL.md required sections (see `COURSE_OUTLINE.md` Skill 示例库结构):
- 概述 + 元信息（作者、版本、标签、适用段位）
- 触发条件（2-3 个典型场景）
- 输入字段（必填 + 可选，含类型、说明、示例）
- 执行步骤（4 步：澄清提问 → 初稿生成 → 质量自检 → 交付选项）
- 输出模板（固定 Markdown 格式）
- 质量底线（3+ 条硬性约束）
- 批量模式（可选）

## Quality Verification (代替测试)

Since this is a content project, verify quality through these checks:

```bash
# Check file exists and is non-empty
wc -l content/cases/writing/A01-collection-email.md

# Check SKILL.md has all required sections
grep -c "^## " skills/examples/weekly-report/SKILL.md

# Check for sensitive info (should return nothing)
grep -rn "手机号\|身份证\|银行卡\|真实姓名" content/cases/ skills/examples/

# Verify all files are valid Markdown (basic check)
for f in content/cases/**/*.md skills/examples/*/SKILL.md; do
  head -1 "$f" | grep -q "^# " && echo "OK: $f" || echo "MISSING TITLE: $f"
done
```

## Git Workflow

### Commit Convention

Use conventional commits with Chinese descriptions:

```bash
git add content/cases/writing/A01-collection-email.md
git commit -m "feat(cases): 创作案例 A01 催款邮件"
```

Commit types:
- `feat(cases)`: 新增案例
- `feat(skills)`: 新增 Skill 示例
- `feat(exercises)`: 新增练习内容
- `docs`: 文档更新
- `chore`: 项目维护（fix_plan 更新等）

### Branch Strategy

- Work on `main` branch for content creation (this is a content project, not a production app)
- Commit frequently — each case or Skill gets its own commit
- Push after each significant content unit is complete

### Before Committing

1. Verify file has all required sections
2. Check for sensitive information (names, numbers, etc.)
3. Confirm terminology matches PRD.md
4. Verify Markdown renders correctly

## Key Learnings

- COURSE_OUTLINE.md has detailed case requirements at the bottom ("案例库素材需求清单")
- COURSE_OUTLINE.md has the Skill template and directory structure ("Skill 示例库结构")
- PRD.md Section 4 defines the core methodology (CRSPO, Skill four-layer structure, safety red lines)
- All content MUST be in Simplified Chinese
- The "脱敏替身法" (desensitization substitution) is defined in PRD.md Section 4.5

## Feature Development Quality Standards

### Content Quality Gates

Every piece of content must pass these checks before being considered complete:

1. **Completeness**: All required sections are present
2. **Accuracy**: Terminology matches PRD.md definitions
3. **Desensitization**: No real names, financial data, or sensitive info
4. **Actionability**: Learner can follow steps and reproduce results
5. **Consistency**: Formatting matches existing content patterns

### Content Completion Checklist

Before marking ANY content as complete in @fix_plan.md:

- [ ] All required sections present (case: 6 sections; Skill: 8 sections)
- [ ] Desensitization verified (no real names, numbers, sensitive info)
- [ ] Terminology consistent with PRD.md
- [ ] CRSPO has all 5 dimensions (C, R, S, P, O)
- [ ] Markdown renders correctly
- [ ] File placed in correct directory
- [ ] @fix_plan.md updated
- [ ] Git commit created with conventional commit message
