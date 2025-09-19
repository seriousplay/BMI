#!/bin/bash

# 北冥智学 - 一键启动所有服务脚本
# Bei Ming Intelligence - Start All Services Script

echo "🚀 启动北冥智学完整服务栈..."
echo "================================================"

# 检查当前目录
if [[ ! -f "start_all_services.sh" ]]; then
    echo "❌ 请在BMI项目根目录下运行此脚本"
    exit 1
fi

# 定义颜色
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 检查端口是否被占用
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null ; then
        echo -e "${YELLOW}⚠️  端口 $1 已被占用${NC}"
        return 1
    else
        return 0
    fi
}

# 启动后端服务
echo -e "${GREEN}📚 启动后端服务...${NC}"

# 1. AI代理服务 (端口8002)
if check_port 8002; then
    echo "🤖 启动AI代理服务 (端口8002)..."
    python3 ai-proxy-server.py &
    AI_PROXY_PID=$!
    sleep 2
else
    echo "🤖 AI代理服务已在运行"
fi

# 2. 核心演示服务器 (端口8001)
if check_port 8001; then
    echo "📊 启动核心演示服务器 (端口8001)..."
    python3 demo_server.py &
    DEMO_SERVER_PID=$!
    sleep 2
else
    echo "📊 核心演示服务器已在运行"
fi

# 3. 用户注册服务 (端口8003)
if check_port 8003; then
    echo "🔐 启动用户注册服务 (端口8003)..."
    python3 demo_registration.py &
    REGISTRATION_PID=$!
    sleep 2
else
    echo "🔐 用户注册服务已在运行"
fi

# 4. Supabase认证服务 (端口8004)
if check_port 8004; then
    echo "🔑 启动Supabase认证服务 (端口8004)..."
    python3 supabase_auth_server.py &
    SUPABASE_PID=$!
    sleep 2
else
    echo "🔑 Supabase认证服务已在运行"
fi

echo ""
echo -e "${GREEN}🎨 启动前端服务...${NC}"

# 5. 前端开发服务器 (端口5175)
if check_port 5175; then
    echo "🌐 启动前端开发服务器 (端口5175)..."
    cd frontend
    npm run dev &
    FRONTEND_PID=$!
    cd ..
    sleep 3
else
    echo "🌐 前端开发服务器已在运行"
fi

echo ""
echo "⏳ 等待所有服务启动完成..."
sleep 5

echo ""
echo -e "${GREEN}✅ 服务启动完成！${NC}"
echo "================================================"

# 检查服务健康状态
echo "🔍 检查服务健康状态..."
echo ""

services=(
    "8002:AI代理服务:🤖"
    "8001:核心服务:📊" 
    "8003:注册服务:🔐"
    "8004:Supabase认证:🔑"
    "5175:前端界面:🌐"
)

for service in "${services[@]}"; do
    port="${service%%:*}"
    temp="${service#*:}"
    name="${temp%%:*}"
    emoji="${service##*:}"
    
    if curl -s http://localhost:$port/health > /dev/null 2>&1 || \
       ([ "$port" = "5175" ] && curl -s http://localhost:$port > /dev/null 2>&1); then
        echo -e "$emoji ${GREEN}$name (端口$port) - 正常运行${NC}"
    else
        echo -e "$emoji ${RED}$name (端口$port) - 启动失败${NC}"
    fi
done

echo ""
echo "🌟 服务访问地址:"
echo "=================================="
echo "🎨 前端界面:     http://localhost:5175"
echo "🤖 AI代理API:    http://localhost:8002"
echo "📊 核心API:      http://localhost:8001"
echo "🔐 认证API:      http://localhost:8003"
echo "🔑 Supabase API: http://localhost:8004"
echo ""

echo "📋 快速测试命令:"
echo "=================================="
echo "# 测试AI服务"
echo "curl http://localhost:8002/health"
echo ""
echo "# 测试核心服务"  
echo "curl http://localhost:8001/health"
echo ""
echo "# 测试前端"
echo "open http://localhost:5175"
echo ""

echo "🛑 停止所有服务:"
echo "=================================="
echo "# 停止所有服务"
echo "pkill -f 'python3 ai-proxy-server.py'"
echo "pkill -f 'python3 demo_server.py'"
echo "pkill -f 'python3 demo_registration.py'"
echo "pkill -f 'python3 supabase_auth_server.py'"
echo "pkill -f 'npm run dev'"
echo ""

echo -e "${GREEN}🎉 北冥智学服务已全部启动！${NC}"
echo "现在可以通过 http://localhost:5175 访问前端界面"

# 自动打开浏览器 (可选)
# open http://localhost:5175