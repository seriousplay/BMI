#!/bin/bash

# Harmoniz 环境变量设置脚本

# 检查是否已经存在 .env 文件
if [ -f server/.env ]; then
    echo "服务器 .env 文件已存在，跳过创建。"
else
    # 复制环境变量示例文件
    cp server/.env.example server/.env
    echo "已创建服务器 .env 文件。"
    echo "请编辑 server/.env 文件，设置正确的数据库连接信息、JWT 密钥和 Firebase 配置。"
fi

# 为移动应用创建 .env 文件（如果需要）
if [ ! -f client/mobile/.env ]; then
    echo "# React Native 环境变量" > client/mobile/.env
    echo "API_URL=http://localhost:5000/api" >> client/mobile/.env
    echo "已创建移动应用 .env 文件。"
else
    echo "移动应用 .env 文件已存在，跳过创建。"
fi

# 显示完成信息
echo "环境变量设置完成！"
echo "请确保编辑 server/.env 文件以匹配您的环境配置。"