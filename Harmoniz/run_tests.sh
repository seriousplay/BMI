#!/bin/bash

# Harmoniz 应用测试脚本

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
NC='\033[0m' # 无颜色

# 显示帮助信息
show_help() {
    echo -e "${BLUE}Harmoniz 应用测试脚本${NC}"
    echo -e "用法: $0 [选项]"
    echo -e "选项:"
    echo -e "  -b, --backend     仅运行后端测试"
    echo -e "  -f, --frontend    仅运行前端测试"
    echo -e "  -a, --all         运行所有测试 (默认)"
    echo -e "  -h, --help        显示此帮助信息"
}

# 运行后端测试
run_backend_tests() {
    echo -e "${YELLOW}开始运行后端测试...${NC}"
    cd server
    npm test
    local exit_code=$?
    cd ..
    if [ $exit_code -eq 0 ]; then
        echo -e "${GREEN}后端测试成功完成!${NC}"
    else
        echo -e "${RED}后端测试失败!${NC}"
    fi
    return $exit_code
}

# 运行前端测试
run_frontend_tests() {
    echo -e "${YELLOW}开始运行前端测试...${NC}"
    cd client/mobile
    npm test
    local exit_code=$?
    cd ../..
    if [ $exit_code -eq 0 ]; then
        echo -e "${GREEN}前端测试成功完成!${NC}"
    else
        echo -e "${RED}前端测试失败!${NC}"
    fi
    return $exit_code
}

# 默认为运行所有测试
test_type="all"

# 解析命令行参数
while [[ $# -gt 0 ]]; do
    case $1 in
        -b|--backend)
            test_type="backend"
            shift
            ;;
        -f|--frontend)
            test_type="frontend"
            shift
            ;;
        -a|--all)
            test_type="all"
            shift
            ;;
        -h|--help)
            show_help
            exit 0
            ;;
        *)
            echo -e "${RED}未知选项: $1${NC}"
            show_help
            exit 1
            ;;
    esac
done

# 运行测试
case $test_type in
    backend)
        run_backend_tests
        ;;
    frontend)
        run_frontend_tests
        ;;
    all)
        run_backend_tests
        backend_exit_code=$?
        run_frontend_tests
        frontend_exit_code=$?
        if [ $backend_exit_code -eq 0 ] && [ $frontend_exit_code -eq 0 ]; then
            echo -e "${GREEN}所有测试成功完成!${NC}"
            exit 0
        else
            echo -e "${RED}部分测试失败!${NC}"
            exit 1
        fi
        ;;
esac