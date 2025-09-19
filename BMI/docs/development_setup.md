# 北冥智学开发环境设置指南

## 🎯 快速开始

```bash
# 1. 克隆项目
git clone <repository-url>
cd BMI

# 2. 运行自动设置脚本
./scripts/setup_dev.sh

# 3. 启动开发服务器
uvicorn app.main:app --reload
```

## 📋 环境要求

### 必需软件
- **Python 3.11+**: 主要开发语言
- **Git**: 版本控制
- **PostgreSQL 14+**: 主数据库
- **Redis 7+**: 缓存和会话存储

### 推荐软件
- **Docker & Docker Compose**: 容器化开发
- **uv**: 现代Python包管理器（比pip更快）
- **Node.js 18+**: 前端开发（未来）
- **VS Code**: 推荐IDE，配置文件已包含

## 🛠️ 手动设置步骤

### 1. Python环境设置

```bash
# 创建虚拟环境
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
# 或 .venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements-dev.txt

# 或使用uv（推荐）
curl -LsSf https://astral.sh/uv/install.sh | sh
uv venv
uv pip install -r requirements-dev.txt
```

### 2. 环境变量配置

创建 `.env` 文件：

```bash
# 开发环境配置
ENVIRONMENT=development
DEBUG=true

# 数据库配置
POSTGRES_SERVER=localhost
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=beiming_dev
POSTGRES_PORT=5432

# Redis配置
REDIS_URL=redis://localhost:6379

# AI模型配置
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# 安全配置
SECRET_KEY=your_secret_key_here
```

### 3. 数据库设置

#### 使用Docker Compose（推荐）

```bash
# 启动数据库服务
docker-compose up -d postgres redis

# 检查服务状态
docker-compose ps

# 查看日志
docker-compose logs postgres redis
```

#### 手动安装

**PostgreSQL安装:**
```bash
# macOS
brew install postgresql
brew services start postgresql

# Ubuntu
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql

# 创建数据库
createdb beiming_dev
```

**Redis安装:**
```bash
# macOS
brew install redis
brew services start redis

# Ubuntu
sudo apt install redis-server
sudo systemctl start redis
```

### 4. 数据库迁移

```bash
# 运行迁移
alembic upgrade head

# 创建新迁移（如果修改了模型）
alembic revision --autogenerate -m "描述"
```

### 5. 代码质量工具设置

```bash
# 安装pre-commit hooks
pre-commit install

# 手动运行所有检查
pre-commit run --all-files

# 单独运行各种检查
black --check .          # 代码格式化检查
isort --check-only .      # 导入排序检查
flake8 .                  # 代码风格检查
mypy app/ agents/         # 类型检查
bandit -r app/           # 安全扫描
```

## 🚀 开发工作流

### 日常开发

```bash
# 1. 激活虚拟环境
source .venv/bin/activate

# 2. 启动开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 3. 在另一个终端运行测试
pytest tests/unit/ -v

# 4. 代码提交前检查
pre-commit run --all-files
```

### 测试开发

```bash
# 运行所有测试
pytest

# 运行单元测试
pytest tests/unit/ -v

# 运行Agent测试
pytest tests/agents/ -v

# 运行集成测试
pytest tests/integration/ -v

# 测试覆盖率
pytest --cov=app --cov=agents --cov-report=html
```

### Agent开发

```bash
# 测试单个Agent
python agents/strategy_agent.py

# 测试Agent协调器
python agents/demo.py

# Agent团队会议模拟
python -c "
from agents import AgentCoordinator
coordinator = AgentCoordinator()
result = coordinator.hold_team_meeting('product_meeting', '讨论MVP功能设计')
print(result)
"
```

## 🔧 IDE配置

### VS Code设置

项目包含 `.vscode/` 配置：
- **扩展推荐**: Python、Pylance、Black、GitLens等
- **调试配置**: FastAPI应用调试
- **任务配置**: 测试、格式化等快捷任务
- **设置**: 自动格式化、类型检查等

### PyCharm设置

```python
# Python解释器: .venv/bin/python
# 代码风格: Black (88字符)
# 导入优化: isort
# 类型检查: MyPy插件
```

## 📊 性能监控

### 本地监控

```bash
# API性能测试
curl -w "@curl-format.txt" -o /dev/null -s "http://localhost:8000/health"

# 数据库性能
psql -d beiming_dev -c "SELECT * FROM pg_stat_activity;"

# Redis监控
redis-cli info memory
```

### 负载测试

```bash
# 安装locust
pip install locust

# 运行性能测试
cd tests/performance
locust -f locustfile.py --host=http://localhost:8000
```

## 🐛 常见问题

### 1. 导入模块失败

```bash
# 确保PYTHONPATH正确
export PYTHONPATH=$PWD:$PYTHONPATH

# 或在代码中添加
import sys
sys.path.append('.')
```

### 2. 数据库连接失败

```bash
# 检查PostgreSQL状态
pg_isready -h localhost -p 5432

# 检查连接字符串
echo $DATABASE_URL

# 重置数据库
dropdb beiming_dev
createdb beiming_dev
alembic upgrade head
```

### 3. Redis连接失败

```bash
# 检查Redis状态
redis-cli ping

# 查看Redis配置
redis-cli config get "*"
```

### 4. Pre-commit检查失败

```bash
# 跳过特定检查（临时）
git commit --no-verify

# 修复格式问题
black .
isort .

# 更新pre-commit hooks
pre-commit autoupdate
```

### 5. AI API调用失败

```bash
# 检查API密钥
echo $OPENAI_API_KEY
echo $ANTHROPIC_API_KEY

# 测试API连接
python -c "
import openai
openai.api_key = 'your-key'
print(openai.Model.list())
"
```

## 📚 开发资源

### API文档
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### 监控面板
- **应用健康**: http://localhost:8000/health
- **Agent状态**: http://localhost:8000/api/v1/agents/status

### 数据库工具
- **pgAdmin**: 图形化PostgreSQL管理
- **Redis Commander**: Redis可视化工具

## 🌟 最佳实践

### 代码规范
1. **遵循PEP 8**: 使用black和flake8
2. **类型注解**: 所有函数都要有类型注解
3. **文档字符串**: 使用Google风格
4. **测试覆盖**: 目标90%覆盖率
5. **Git提交**: 使用约定式提交

### 安全实践
1. **环境变量**: 敏感信息不写入代码
2. **API密钥**: 定期轮换
3. **依赖更新**: 定期检查安全漏洞
4. **输入验证**: 所有外部输入都要验证

### 性能优化
1. **数据库查询**: 使用索引和连接池
2. **缓存策略**: 合理使用Redis缓存
3. **异步编程**: 充分利用FastAPI异步特性
4. **资源监控**: 定期检查内存和CPU使用

---

## 🎯 下一步

设置完成后，您可以：

1. 📖 阅读 [技术架构文档](mvp_technical_architecture.md)
2. 🚀 开始开发第一个API端点
3. 🤖 调试Agent团队功能
4. 🧪 编写和运行测试
5. 📊 查看API文档和性能监控

祝您开发愉快！🎉