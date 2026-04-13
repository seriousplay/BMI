# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI Crash Course is an **open-source AI productivity curriculum** designed to take users from AI novices to power users in a single day. The project vision: "让每个人都能在一天之内，从对 AI 感到陌生，到将 AI 变成随身携带的生产力外挂。"

This is a **content creation project**, not a software build project. All content is Markdown — no compilation, build step, test suite, or dependencies.

- **Content License**: CC BY-SA 4.0
- **Code License**: MIT (for future platform code in Phase 2+)
- **Language**: All course content is written in **Simplified Chinese**

## Key Reference Files

| File | Role | Editability |
|---|---|---|
| `PRD.md` | Product requirements, methodology definitions, user personas | Source of truth — do NOT modify casually |
| `COURSE_OUTLINE.md` | Detailed module content, case requirements, Skill structure specs | Source of truth — do NOT modify casually |
| `@fix_plan.md` | Current task priorities and progress tracking | **UPDATE** as tasks complete |
| `@AGENT.md` | Ralph development instructions and quality standards | Reference |
| `PROMPT.md` | Prompt engineering guide | Reference |

## Project Structure

```
content/cases/
├── writing/      # A类：写作与表达 (A01-A05)
├── research/     # B类：信息检索与摘要 (B01-B04)
├── planning/     # C类：规划与方案 (C01-C04)
└── skill-demo/   # D类：Skill 示例展示 (D01-D06)

skills/examples/  # Official Skill examples (four-layer structure)
├── weekly-report/
├── client-email/
├── code-review/
├── interview-helper/
├── competitor-analysis/   (not yet created)
└── study-notes/           (not yet created)
```

## Content Architecture

### Core Methodology: CRSPO Alignment Formula

All prompts in the course follow this five-dimension framework:
- **C**ontext (背景): Role, goal, audience, available materials
- **R**ole (角色): Professional identity assigned to AI
- **S**tep (步骤): Three-step method — ask questions → give options → self-check
- **P**urpose (目的): One-sentence anchoring of the final goal
- **O**utput Constraints (输出约束): Format, quality standards, absolute bottom lines

### Five-Level Rank System (段位体系)

L0 蛰龙 → L1 潜龙 → L2 见龙 → L3 飞龙 → L4 御龙. Target progression: L1 → L2 → L3.

### Five-Dimension Capability Model (五维能力)

指令力 (Prompting), 工具驱动 (Tool Driving), 专家逻辑 (Expert Logic), 环境集成 (Env Integration), 系统编排 (System Orchestration).

### Course Modules

- **M0-M7**: Core modules (~3.5-4 hours), covering mindset → CRSPO → four scenarios → Skill packaging → knowledge base → agents → safety
- **M8-M11**: Advanced modules for deep users (desktop AI, multi-agent, carbon-silicon org)

## Creating Content

### Case Files (`content/cases/<category>/<id>-<name>.md`)

Required sections in order: 场景描述 → CRSPO 模板 (all 5 dimensions) → 示例输出 → 评估标准 → 教学要点.

### Skill Files (`skills/examples/<skill-name>/`)

Four-layer structure:
```
<skill-name>/
├── SKILL.md          # Core manual (required)
├── references/       # Reference materials
├── assets/           # Asset library (templates)
└── README.md         # Usage instructions
```

SKILL.md required sections: 概述+元信息 → 触发条件 → 输入字段 → 执行步骤(4步) → 输出模板 → 质量底线 → 批量模式(可选).

## Quality Standards

### Content Must Be

1. **Real** (真实性): Based on real work scenarios (desensitized). No fabricated examples.
2. **Desensitized** (脱敏): No real names ("张经理", "客户A"), no real financial data, no sensitive business info. Method: 改名 → 改数字 → 换行业 → 保留结构.
3. **Actionable** (可操作性): Learner can follow steps and reproduce results.
4. **Consistent** (一致性): Terminology must match PRD.md. Formatting matches COURSE_OUTLINE.md patterns.

### Content Verification (No Test Suite)

```bash
# Check for sensitive info (should return nothing)
grep -rn "手机号\|身份证\|银行卡\|真实姓名" content/cases/ skills/examples/

# Verify case files have required sections (should see 6+ ## headings)
grep -c "^## " content/cases/writing/A01-collection-email.md

# Verify SKILL.md has required sections
grep -c "^## " skills/examples/weekly-report/SKILL.md
```

## Git Workflow

### Commit Convention

Conventional commits with Chinese descriptions:
- `feat(cases)`: 新增案例 — e.g., `"feat(cases): 创作案例 A01 催款邮件"`
- `feat(skills)`: 新增 Skill 示例
- `feat(exercises)`: 新增练习内容
- `docs`: 文档更新
- `chore`: 项目维护（fix_plan 更新等）

Commit frequently — each case or Skill gets its own commit. Work directly on `main`.

### Before Committing

1. All required sections present (case: 6 sections; Skill: 8 sections in SKILL.md)
2. Desensitization verified — no real names, financial data, or sensitive info
3. Terminology consistent with PRD.md
4. CRSPO has all 5 dimensions (C, R, S, P, O)
5. File placed in correct directory
6. `@fix_plan.md` updated with completion status
