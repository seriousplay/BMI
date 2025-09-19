#!/bin/bash

# Harmoniz 应用部署脚本

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
NC='\033[0m' # 无颜色

# 显示帮助信息
show_help() {
    echo -e "${BLUE}Harmoniz 应用部署脚本${NC}"
    echo -e "用法: $0 [选项]"
    echo -e "选项:"
    echo -e "  -u, --up          启动所有服务"
    echo -e "  -d, --down        停止所有服务"
    echo -e "  -r, --restart     重启所有服务"
    echo -e "  -b, --build       构建服务镜像并启动"
    echo -e "  -m, --migrate     运行数据库迁移"
    echo -e "  -s, --seed        运行数据库种子数据"
    echo -e "  -h, --help        显示此帮助信息"
}

# 检查是否安装了 Docker 和 Docker Compose
check_dependencies() {
    # 如果命令是help并且设置了SKIP_DEP_CHECK=true，则跳过依赖检查
    if [ "$command" = "help" ] && [ "$SKIP_DEP_CHECK" = "true" ]; then
        return 0
    fi

    if ! command -v docker &> /dev/null; then
        echo -e "${RED}错误: 未找到 Docker。请先安装 Docker。${NC}"
        echo -e "${YELLOW}提示: 您可以访问 https://docs.docker.com/get-docker/ 获取安装指南。${NC}"
        echo -e "${YELLOW}或者使用 --no-check 选项跳过依赖检查（仅能查看帮助信息）。${NC}"
        exit 1
    fi

    if ! command -v docker-compose &> /dev/null; then
        echo -e "${RED}错误: 未找到 Docker Compose。请先安装 Docker Compose。${NC}"
        echo -e "${YELLOW}提示: 您可以访问 https://docs.docker.com/compose/install/ 获取安装指南。${NC}"
        echo -e "${YELLOW}或者使用 --no-check 选项跳过依赖检查（仅能查看帮助信息）。${NC}"
        exit 1
    fi
}

# 启动服务
start_services() {
    echo -e "${YELLOW}正在启动服务...${NC}"
    docker-compose up -d
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}服务已成功启动!${NC}"
        echo -e "${BLUE}后端服务: http://localhost:5000${NC}"
        echo -e "${BLUE}PostgreSQL: localhost:5432${NC}"
        echo -e "${BLUE}Redis: localhost:6379${NC}"
    else
        echo -e "${RED}启动服务失败!${NC}"
    fi
}

# 停止服务
stop_services() {
    echo -e "${YELLOW}正在停止服务...${NC}"
    docker-compose down
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}服务已成功停止!${NC}"
    else
        echo -e "${RED}停止服务失败!${NC}"
    fi
}

# 重启服务
restart_services() {
    echo -e "${YELLOW}正在重启服务...${NC}"
    docker-compose restart
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}服务已成功重启!${NC}"
    else
        echo -e "${RED}重启服务失败!${NC}"
    fi
}

# 构建镜像并启动服务
build_and_start() {
    echo -e "${YELLOW}正在构建镜像并启动服务...${NC}"
    docker-compose up --build -d
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}镜像构建完成并成功启动服务!${NC}"
    else
        echo -e "${RED}构建镜像或启动服务失败!${NC}"
    fi
}

# 运行数据库迁移
run_migrations() {
    echo -e "${YELLOW}正在运行数据库迁移...${NC}"
    docker-compose exec backend npm run migrate
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}数据库迁移成功完成!${NC}"
    else
        echo -e "${RED}数据库迁移失败!${NC}"
    fi
}

# 运行数据库种子数据
run_seeds() {
    echo -e "${YELLOW}正在运行数据库种子数据...${NC}"
    docker-compose exec backend npm run seed
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}数据库种子数据成功加载!${NC}"
    else
        echo -e "${RED}加载数据库种子数据失败!${NC}"
    fi
}

# 初始化依赖检查标志
SKIP_DEP_CHECK=false

# 默认为显示帮助
command="help"

# 解析命令行参数
while [[ $# -gt 0 ]]; do
    case $1 in
        -u|--up)
            command="up"
            shift
            ;;
        -d|--down)
            command="down"
            shift
            ;;
        -r|--restart)
            command="restart"
            shift
            ;;
        -b|--build)
            command="build"
            shift
            ;;
        -m|--migrate)
            command="migrate"
            shift
            ;;
        -s|--seed)
            command="seed"
            shift
            ;;
        -h|--help)
            command="help"
            shift
            ;;
        --no-check)
            SKIP_DEP_CHECK=true
            shift
            ;;
        *)
            echo -e "${RED}未知选项: $1${NC}"
            show_help
            exit 1
            ;;
    esac
done

# 检查依赖
check_dependencies

# 如果跳过依赖检查且命令不是help，则提示用户
if [ "$SKIP_DEP_CHECK" = "true" ] && [ "$command" != "help" ]; then
    echo -e "${YELLOW}警告: 跳过依赖检查仅支持查看帮助信息。其他命令需要Docker和Docker Compose。${NC}"
    show_help
    exit 0
fi

# 执行命令
case $command in
    up)
        start_services
        ;;
    down)
        stop_services
        ;;
    restart)
        restart_services
        ;;
    build)
        build_and_start
        ;;
    migrate)
        run_migrations
        ;;
    seed)
        run_seeds
        ;;
    help)
        show_help
        ;;
    *)
        show_help
        ;;
 esac

exit 0