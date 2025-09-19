#!/bin/bash
# 北冥智学开发环境设置脚本
# Bei Ming Intelligence Development Environment Setup

set -e

echo "🚀 北冥智学开发环境设置开始..."

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

# 检查系统要求
check_requirements() {
    log_step "检查系统要求..."
    
    # 检查Python版本
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version | cut -d " " -f 2)
        log_info "Python版本: $PYTHON_VERSION"
        
        # 检查是否为3.11+
        if [[ $(echo "$PYTHON_VERSION 3.11" | tr " " "\n" | sort -V | head -n1) != "3.11" ]]; then
            log_warn "建议使用Python 3.11+，当前版本: $PYTHON_VERSION"
        fi
    else
        log_error "Python3未安装，请先安装Python 3.11+"
        exit 1
    fi
    
    # 检查Git
    if ! command -v git &> /dev/null; then
        log_error "Git未安装，请先安装Git"
        exit 1
    fi
    
    # 检查Docker（可选）
    if command -v docker &> /dev/null; then
        log_info "Docker已安装: $(docker --version)"
    else
        log_warn "Docker未安装，将跳过Docker相关设置"
    fi
    
    # 检查Node.js（可选，用于前端）
    if command -v node &> /dev/null; then
        log_info "Node.js已安装: $(node --version)"
    else
        log_warn "Node.js未安装，前端开发需要安装Node.js"
    fi
}

# 设置Python虚拟环境
setup_python_env() {
    log_step "设置Python虚拟环境..."
    
    # 检查是否已有虚拟环境
    if [ -d ".venv" ]; then
        log_info "虚拟环境已存在"
        source .venv/bin/activate
    else
        log_info "创建新的虚拟环境..."
        python3 -m venv .venv
        source .venv/bin/activate
        log_info "虚拟环境创建成功"
    fi
    
    # 升级pip
    log_info "升级pip..."
    python -m pip install --upgrade pip
    
    # 安装开发依赖
    log_info "安装开发依赖..."
    if [ -f "requirements-dev.txt" ]; then
        pip install -r requirements-dev.txt
    else
        log_warn "requirements-dev.txt不存在，安装基础依赖..."
        pip install -r requirements.txt
    fi
    
    log_info "Python环境设置完成"
}

# 设置uv包管理器（推荐）
setup_uv() {
    log_step "设置uv包管理器..."
    
    if command -v uv &> /dev/null; then
        log_info "uv已安装: $(uv --version)"
    else
        log_info "安装uv包管理器..."
        curl -LsSf https://astral.sh/uv/install.sh | sh
        export PATH="$HOME/.cargo/bin:$PATH"
        
        if command -v uv &> /dev/null; then
            log_info "uv安装成功"
        else
            log_warn "uv安装失败，继续使用pip"
            return
        fi
    fi
    
    # 使用uv创建虚拟环境和安装依赖
    log_info "使用uv设置项目环境..."
    uv venv
    uv pip install -r requirements-dev.txt
}

# 设置pre-commit hooks
setup_pre_commit() {
    log_step "设置pre-commit hooks..."
    
    if [ -f ".pre-commit-config.yaml" ]; then
        # 安装pre-commit hooks
        pre-commit install
        
        # 运行一次检查
        log_info "运行pre-commit检查..."
        pre-commit run --all-files || log_warn "Pre-commit检查发现问题，请修复后再提交代码"
        
        log_info "Pre-commit hooks设置完成"
    else
        log_warn ".pre-commit-config.yaml不存在，跳过pre-commit设置"
    fi
}

# 设置数据库
setup_database() {
    log_step "设置开发数据库..."
    
    # 检查是否有Docker Compose文件
    if [ -f "docker-compose.yml" ]; then
        log_info "使用Docker Compose启动数据库服务..."
        
        if command -v docker-compose &> /dev/null; then
            docker-compose up -d postgres redis
            log_info "数据库服务启动成功"
            
            # 等待数据库启动
            log_info "等待数据库启动..."
            sleep 10
            
            # 运行数据库迁移
            if [ -f "alembic.ini" ]; then
                log_info "运行数据库迁移..."
                alembic upgrade head
                log_info "数据库迁移完成"
            fi
        else
            log_warn "docker-compose未安装，请手动设置数据库"
        fi
    else
        log_warn "docker-compose.yml不存在，请手动设置数据库"
        log_info "开发环境需要PostgreSQL和Redis"
        log_info "PostgreSQL: localhost:5432, 数据库: beiming_dev"
        log_info "Redis: localhost:6379"
    fi
}

# 创建环境配置文件
setup_env_config() {
    log_step "设置环境配置..."
    
    if [ ! -f ".env" ]; then
        log_info "创建环境配置文件..."
        cat > .env << EOF
# 北冥智学开发环境配置
ENVIRONMENT=development
DEBUG=true

# 数据库配置
POSTGRES_SERVER=localhost
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=beiming_dev

# Redis配置
REDIS_URL=redis://localhost:6379

# AI模型配置（请填入您的API密钥）
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# 安全配置
SECRET_KEY=$(openssl rand -hex 32)

# 日志配置
LOG_LEVEL=DEBUG
EOF
        log_info "环境配置文件已创建: .env"
        log_warn "请编辑.env文件，填入正确的API密钥"
    else
        log_info ".env文件已存在"
    fi
}

# 运行测试
run_tests() {
    log_step "运行测试套件..."
    
    # 运行单元测试
    if [ -d "tests" ]; then
        log_info "运行单元测试..."
        pytest tests/unit/ -v || log_warn "单元测试失败"
        
        # 运行Agent测试
        if [ -d "tests/agents" ]; then
            log_info "运行Agent测试..."
            pytest tests/agents/ -v || log_warn "Agent测试失败"
        fi
    else
        log_warn "tests目录不存在，跳过测试"
    fi
}

# 验证安装
verify_installation() {
    log_step "验证安装..."
    
    # 检查应用是否能启动
    log_info "验证应用启动..."
    if [ -f "app/main.py" ]; then
        python -c "
try:
    from app.main import app
    print('✅ FastAPI应用导入成功')
except Exception as e:
    print(f'❌ FastAPI应用导入失败: {e}')
"
    fi
    
    # 检查Agent是否正常
    if [ -d "agents" ]; then
        python -c "
try:
    from agents import AgentCoordinator
    coordinator = AgentCoordinator()
    print('✅ Agent团队导入成功')
    print(f'📝 可用Agent: {len(coordinator.agents)}个')
except Exception as e:
    print(f'❌ Agent团队导入失败: {e}')
"
    fi
}

# 显示开发指南
show_dev_guide() {
    log_step "开发环境设置完成！"
    
    echo ""
    echo "🎉 北冥智学开发环境已准备就绪！"
    echo ""
    echo "📚 常用开发命令:"
    echo "  启动开发服务器: uvicorn app.main:app --reload"
    echo "  运行测试:       pytest"
    echo "  代码格式化:     black ."
    echo "  类型检查:       mypy app/"
    echo "  启动数据库:     docker-compose up -d"
    echo ""
    echo "🔗 重要链接:"
    echo "  API文档:        http://localhost:8000/docs"
    echo "  项目文档:       docs/"
    echo "  技术架构:       docs/mvp_technical_architecture.md"
    echo ""
    echo "⚠️  下一步操作:"
    echo "  1. 编辑 .env 文件，填入API密钥"
    echo "  2. 启动数据库服务: docker-compose up -d"
    echo "  3. 运行数据库迁移: alembic upgrade head"
    echo "  4. 启动开发服务器: uvicorn app.main:app --reload"
    echo ""
    echo "🚀 开始您的开发之旅吧！"
}

# 主函数
main() {
    echo "🎯 北冥智学 - 让每个孩子在AI赋能下，实现从鲲到鹏的蜕变"
    echo ""
    
    check_requirements
    
    # 选择包管理器
    if command -v uv &> /dev/null || [ "$1" = "--use-uv" ]; then
        setup_uv
    else
        setup_python_env
    fi
    
    setup_env_config
    setup_pre_commit
    setup_database
    
    # 可选操作
    if [ "$1" = "--with-tests" ]; then
        run_tests
    fi
    
    verify_installation
    show_dev_guide
}

# 执行主函数
main "$@"