# CLAUDE.md - 北冥智学项目配置

> 这是北冥智学(Bei Ming Intelligence)项目的Claude Code配置文件，定义了项目开发规范、架构约束和AI协作指南。

## 项目概述

**北冥智学**是一个基于AI技术的K12个性化学习平台，通过智能分析、个性推荐、实时辅导等功能，实现"千人千面"的教育体验。

- **项目名称**: 北冥智学 (Bei Ming Intelligence)
- **项目愿景**: 让每个孩子在AI赋能下，实现从鲲到鹏的蜕变
- **开发阶段**: MVP开发阶段
- **团队规模**: 6个核心AI Agent + 开发团队

## 技术栈

### 后端技术
- **语言**: Python 3.11+
- **框架**: FastAPI 0.104+
- **数据库**: PostgreSQL (主) + Redis (缓存)
- **ORM**: SQLAlchemy 2.0+ + Alembic
- **异步**: asyncio + asyncpg
- **认证**: JWT + OAuth2
- **API**: RESTful API + GraphQL

### AI技术栈
- **LLM**: OpenAI GPT-4 / Claude (主要)
- **备用模型**: 百度文心一言 / 阿里通义千问
- **向量数据库**: Chroma / Pinecone
- **知识图谱**: Neo4j + Python
- **OCR**: 阿里云OCR / 腾讯OCR
- **语音**: 讯飞语音识别

### 前端技术
- **框架**: Vue.js 3 + TypeScript
- **UI库**: Element Plus / Ant Design Vue
- **状态管理**: Pinia
- **构建工具**: Vite
- **样式**: Tailwind CSS

### 开发工具
- **包管理**: uv (推荐) / pip
- **代码质量**: pre-commit + black + isort + flake8
- **类型检查**: mypy
- **测试**: pytest + pytest-asyncio
- **容器**: Docker + Docker Compose
- **CI/CD**: GitHub Actions

## 项目架构

```
BMI/
├── app/                          # 主应用目录
│   ├── api/                      # API路由和端点
│   │   ├── routes/              # 路由模块
│   │   ├── dependencies/        # 依赖注入
│   │   └── middleware/          # 中间件
│   ├── core/                    # 核心配置
│   │   ├── config.py           # 应用配置
│   │   ├── database.py         # 数据库连接
│   │   └── security.py         # 安全配置
│   ├── models/                  # 数据模型
│   │   ├── user.py             # 用户模型
│   │   ├── course.py           # 课程模型
│   │   └── learning.py         # 学习记录模型
│   ├── schemas/                 # Pydantic模式
│   │   ├── user.py             # 用户Schema
│   │   └── course.py           # 课程Schema
│   ├── services/                # 业务逻辑服务
│   │   ├── ai_tutor.py         # AI导师服务
│   │   ├── personalization.py  # 个性化服务
│   │   └── analytics.py        # 数据分析服务
│   ├── repositories/            # 数据访问层
│   │   ├── user_repo.py        # 用户仓库
│   │   └── course_repo.py      # 课程仓库
│   └── utils/                   # 工具函数
├── agents/                      # AI Agent团队
│   ├── strategy_agent.py       # 战略官谋远
│   ├── technology_agent.py     # 技术官智臻
│   ├── education_agent.py      # 教育官育心
│   ├── operations_agent.py     # 运营官行知
│   ├── financial_agent.py      # 财务官算筹
│   ├── marketing_agent.py      # 市场官品文
│   └── agent_coordinator.py    # Agent协调器
├── tests/                       # 测试目录
│   ├── unit/                   # 单元测试
│   ├── integration/            # 集成测试
│   ├── e2e/                    # 端到端测试
│   └── conftest.py             # Pytest配置
├── alembic/                     # 数据库迁移
├── docs/                        # 项目文档
├── scripts/                     # 脚本工具
└── docker/                      # Docker配置
```

## 开发环境设置

### 必需的开发命令

```bash
# 环境设置 (推荐使用uv)
uv venv                          # 创建虚拟环境
source .venv/bin/activate        # 激活环境 (Linux/Mac)
uv pip install -r requirements.txt  # 安装依赖

# 开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 数据库管理
alembic upgrade head             # 运行数据库迁移
alembic revision --autogenerate -m "描述"  # 创建新迁移

# 测试命令
pytest                          # 运行所有测试
pytest tests/unit/             # 运行单元测试
pytest tests/integration/      # 运行集成测试
pytest --cov=app               # 测试覆盖率报告

# 代码质量检查
pre-commit run --all-files     # 运行所有预提交钩子
black .                        # 代码格式化
isort .                        # 导入排序
flake8 .                       # 代码风格检查
mypy app/                      # 类型检查

# Docker开发
docker-compose up -d           # 启动开发环境
docker-compose down            # 停止开发环境
docker-compose logs -f app     # 查看应用日志
```

### Agent团队使用

```bash
# 单独咨询Agent
python agents/strategy_agent.py    # 咨询战略问题
python agents/technology_agent.py  # 咨询技术问题

# 运行Agent协调器
python agents/demo.py              # 完整演示
python -c "from agents import AgentCoordinator; AgentCoordinator().route_question('问题')"
```

## 代码风格和约定

### Python代码风格
- **格式化**: 使用Black (line-length=88)
- **导入排序**: 使用isort (profile=black)
- **代码风格**: 遵循PEP 8 + flake8
- **类型注解**: 使用Python 3.11+类型注解，必须有mypy检查
- **文档字符串**: 使用Google风格的docstring

### 命名约定
```python
# 文件名: snake_case
user_service.py

# 类名: PascalCase
class UserService:

# 函数/变量名: snake_case
def get_user_by_id():
    user_id = 123

# 常量: UPPER_SNAKE_CASE
MAX_RETRY_COUNT = 3

# 私有成员: 单下划线前缀
def _internal_method():

# 异步函数: async前缀清晰标识
async def async_get_user():
```

### FastAPI特定约定
- 路由函数使用动词+名词命名: `get_users`, `create_course`
- Schema类以用途为后缀: `UserCreate`, `UserResponse`  
- 依赖函数以`get_`开头: `get_current_user`
- 异常处理使用HTTPException，状态码要准确

### AI Agent开发约定
- Agent类名格式: `{Domain}Agent` (如StrategyAgent)
- 核心方法: `provide_{domain}_advice(question, context)`
- 响应格式: 结构化字典，包含analysis、recommendations等
- 协作方法: 通过AgentCoordinator进行跨Agent协作

## 数据库约定

### 模型定义
- 使用SQLAlchemy 2.0+ 语法
- 表名使用复数形式: `users`, `courses` 
- 主键统一命名为`id`
- 时间戳字段: `created_at`, `updated_at`
- 软删除字段: `is_deleted`, `deleted_at`

### 迁移管理
- 每个功能分支创建独立迁移
- 迁移文件描述要清晰具体
- 生产环境迁移必须向下兼容
- 数据迁移和结构迁移分离

## 测试策略

### 测试分层
1. **单元测试**: 测试单个函数/方法，Mock外部依赖
2. **集成测试**: 测试组件间集成，使用测试数据库
3. **端到端测试**: 测试完整用户流程
4. **Agent测试**: 测试AI Agent的响应质量和协作

### 测试约定
- 测试文件命名: `test_{module_name}.py`
- 测试函数命名: `test_{what_it_tests}`
- 使用pytest fixtures管理测试数据
- 测试覆盖率目标: >90%
- 异步测试使用pytest-asyncio

### TDD工作流
1. **红**: 先写失败的测试
2. **绿**: 写最少代码让测试通过
3. **重构**: 优化代码质量
4. **AI协作**: 让Claude帮助生成测试用例和实现

## 安全约束

### 绝对禁止的操作
- **禁止直接修改生产数据库**
- **禁止提交包含密钥、密码等敏感信息的代码**
- **禁止在main分支直接提交代码**
- **禁止跳过代码审查流程**
- **禁止在未经测试的情况下部署到生产环境**

### 受保护的文件和目录
```bash
# 禁止修改的文件
.env.production                # 生产环境配置
docker/production/             # 生产Docker配置
scripts/production/            # 生产脚本

# 需要特殊权限的操作
alembic/versions/              # 数据库迁移文件需要DBA审核
app/core/security.py           # 安全配置需要安全审查
```

### 数据安全要求
- 用户数据必须加密存储
- API调用必须有rate limiting
- 敏感操作必须记录审计日志
- 测试环境不能使用生产数据

## AI开发最佳实践

### 与Claude Code协作
- 每次新功能开发前使用`/clear`清理上下文
- 使用describe模式让AI先理解需求再编码
- 重要决策通过Agent团队会议模式讨论
- 代码生成后立即运行质量检查

### Agent团队协作模式
```python
# 战略决策: 找谋远
coordinator.route_question("我们的市场定位策略是什么？")

# 技术方案: 找智臻  
coordinator.route_question("MVP的技术架构如何设计？")

# 教育理念: 找育心
coordinator.route_question("如何确保AI不削弱师生关系？")

# 运营执行: 找行知
coordinator.route_question("试点学校的实施步骤是什么？")

# 财务规划: 找算筹
coordinator.route_question("需要多少启动资金？")

# 市场推广: 找品文
coordinator.route_question("如何建立品牌知名度？")
```

### 复杂问题协作
- 产品发布: strategy + technology + marketing + operations
- 融资准备: financial + strategy + marketing  
- 学校试点: operations + education + technology

## 质量门禁

### 代码提交前必须通过
1. ✅ 所有测试通过 (pytest)
2. ✅ 代码风格检查通过 (black + isort + flake8)
3. ✅ 类型检查通过 (mypy) 
4. ✅ 安全扫描通过 (bandit)
5. ✅ 代码审查通过 (至少1人review)

### 部署前必须满足
1. ✅ 集成测试通过
2. ✅ 性能测试达标
3. ✅ 安全审计通过
4. ✅ 文档更新完成

## 开发工作流

### 功能开发流程
1. 创建功能分支: `feature/功能名称`
2. TDD开发: 测试->实现->重构
3. 代码审查: 创建PR，等待审核
4. 合并主分支: Squash merge
5. 部署测试: 自动部署到测试环境

### 多Agent协作流程
1. 问题分析: AgentCoordinator智能路由
2. 专业咨询: 找对应领域的Agent
3. 团队会议: 复杂问题多Agent协作
4. 方案实施: 按Agent建议执行
5. 效果评估: 回顾和优化

### 发布流程
1. 版本规划: 谋远制定发布策略
2. 技术准备: 智臻负责技术实现
3. 内容准备: 育心负责教育内容
4. 运营准备: 行知负责实施计划
5. 财务评估: 算筹评估成本收益
6. 市场推广: 品文制定营销策略

## 性能要求

### API响应时间
- 简单查询: <200ms
- 复杂查询: <1s  
- AI推理: <3s
- 文件上传: <10s

### 并发能力
- 同时在线用户: 10,000+
- API QPS: 1,000+
- 数据库连接池: 100

### 可用性目标
- 系统可用性: 99.9%
- 数据丢失率: 0%
- 恢复时间: <30分钟

---

## 重要提醒

🎯 **始终记住项目愿景**: 让每个孩子都能找到适合自己的学习路径

💡 **优先考虑教育价值**: 技术服务于教育，而非为了技术而技术

🤝 **重视团队协作**: 充分利用6个Agent的专业能力，实现真正的智能协作

📈 **持续改进**: 基于用户反馈和数据分析，不断优化产品和流程

⚡ **快速迭代**: 保持敏捷开发节奏，快速验证和调整

🔒 **安全第一**: 保护用户数据，确保系统安全稳定

---

*这个文档是活的文档，会根据项目发展不断更新和完善。*