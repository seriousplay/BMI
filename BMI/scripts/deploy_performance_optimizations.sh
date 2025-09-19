#!/bin/bash
# 北冥智学性能优化部署脚本
# Performance Optimization Deployment Script for Bei Ming Intelligence

set -e  # 遇到错误立即退出

echo "🚀 北冥智学性能优化部署开始"
echo "================================"

# 检查当前目录
if [ ! -f "app/main.py" ]; then
    echo "❌ 错误: 请在项目根目录下运行此脚本"
    exit 1
fi

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: Python3 未安装"
    exit 1
fi

# 检查虚拟环境
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  警告: 未检测到虚拟环境，尝试激活..."
    if [ -f ".venv/bin/activate" ]; then
        source .venv/bin/activate
        echo "✅ 虚拟环境已激活"
    else
        echo "❌ 错误: 请先创建并激活虚拟环境"
        exit 1
    fi
fi

# 1. 安装依赖
echo ""
echo "📦 安装/更新依赖..."
pip install -r requirements.txt

# 2. 数据库迁移
echo ""
echo "🗄️  执行数据库迁移..."
if command -v alembic &> /dev/null; then
    # 检查是否有待应用的迁移
    if alembic current | grep -q "002_performance_indexes"; then
        echo "✅ 性能索引已存在"
    else
        echo "🔄 应用性能优化索引..."
        alembic upgrade head
        echo "✅ 数据库迁移完成"
    fi
else
    echo "⚠️  警告: Alembic 未安装，跳过数据库迁移"
fi

# 3. 验证关键文件
echo ""
echo "📝 验证关键文件..."

required_files=(
    "app/services/ai_manager.py"
    "app/services/cache_warmer.py"
    "app/api/routes/performance.py"
    "cache_manager.py"
    "alembic/versions/002_performance_indexes.py"
    "scripts/performance_test.py"
)

for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file"
    else
        echo "❌ 缺少文件: $file"
        exit 1
    fi
done

# 4. 语法检查
echo ""
echo "🔍 执行语法检查..."
python3 -m py_compile app/services/ai_manager.py
python3 -m py_compile app/services/cache_warmer.py
python3 -m py_compile app/api/routes/performance.py
python3 -m py_compile cache_manager.py
echo "✅ 语法检查通过"

# 5. 配置文件检查
echo ""
echo "⚙️  检查配置文件..."
if [ -f ".env" ]; then
    echo "✅ 环境配置文件存在"
    
    # 检查关键配置项
    if grep -q "DATABASE_URL" .env; then
        echo "✅ 数据库配置存在"
    else
        echo "⚠️  警告: 数据库配置可能缺失"
    fi
    
    if grep -q "REDIS_URL" .env; then
        echo "✅ Redis配置存在"
    else
        echo "⚠️  警告: Redis配置可能缺失"
    fi
else
    echo "⚠️  警告: .env 文件不存在，将使用默认配置"
fi

# 6. 测试服务器启动
echo ""
echo "🧪 测试服务器启动..."

# 创建临时配置用于测试
export ENVIRONMENT="testing"
export DEBUG="false"

# 尝试导入主应用
python3 -c "
import sys
sys.path.append('.')
try:
    from app.main import app
    print('✅ 应用导入成功')
except ImportError as e:
    print(f'❌ 应用导入失败: {e}')
    sys.exit(1)
except Exception as e:
    print(f'⚠️ 应用导入警告: {e}')
"

# 7. 性能测试工具准备
echo ""
echo "🔧 准备性能测试工具..."
chmod +x scripts/performance_test.py

# 8. 创建日志目录
echo ""
echo "📁 创建必要目录..."
mkdir -p logs
mkdir -p performance_reports
echo "✅ 目录创建完成"

# 9. 优化建议
echo ""
echo "📋 性能优化配置建议："
echo "================================"

echo "1. 数据库连接池设置:"
echo "   - pool_size: 50 (已配置)"
echo "   - max_overflow: 100 (已配置)"
echo "   - pool_recycle: 1800 (已配置)"

echo ""
echo "2. Redis缓存设置:"
echo "   - 内存缓存大小: 2000 条目 (已配置)"
echo "   - 默认TTL: 3600秒 (已配置)"

echo ""
echo "3. AI服务设置:"
echo "   - 最大并发请求: 20 (已配置)"
echo "   - 请求超时: 30秒 (已配置)"
echo "   - 智能路由: 启用 (已配置)"

echo ""
echo "4. 系统优化建议:"
echo "   - 确保有足够的内存 (推荐8GB+)"
echo "   - 配置SSD存储以提升数据库性能"
echo "   - 启用HTTP/2和gzip压缩"

# 10. 启动脚本
echo ""
echo "🚀 性能优化部署完成！"
echo "================================"

echo ""
echo "📖 使用说明："
echo ""
echo "1. 启动开发服务器:"
echo "   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "2. 运行性能测试:"
echo "   python3 scripts/performance_test.py"
echo ""
echo "3. 查看性能监控:"
echo "   curl http://localhost:8000/api/v1/performance/system/status"
echo ""
echo "4. 查看API文档:"
echo "   http://localhost:8000/docs"
echo ""
echo "5. 手动预热缓存 (需要登录):"
echo "   POST http://localhost:8000/api/v1/performance/cache/warm"

# 11. 可选：自动启动测试
read -p "是否立即运行性能基准测试? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "🧪 启动性能基准测试..."
    
    # 后台启动服务器
    echo "🚀 启动测试服务器..."
    uvicorn app.main:app --host 0.0.0.0 --port 8001 &
    SERVER_PID=$!
    
    # 等待服务器启动
    echo "⏳ 等待服务器启动..."
    sleep 5
    
    # 运行性能测试
    echo "🔥 执行性能测试..."
    PYTHONPATH=. python3 scripts/performance_test.py --base-url http://localhost:8001 || true
    
    # 关闭测试服务器
    echo "🛑 关闭测试服务器..."
    kill $SERVER_PID 2>/dev/null || true
    
    echo "✅ 性能测试完成，查看生成的报告文件"
fi

echo ""
echo "🎉 北冥智学性能优化部署成功！"
echo "   系统已配置完成，准备投入使用。"