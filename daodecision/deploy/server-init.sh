#!/bin/bash
# AWS服务器初始化脚本
# 在AWS EC2实例上运行此脚本以配置环境

set -e

echo "========================================="
echo "AWS服务器环境初始化"
echo "========================================="
echo ""

# 更新系统
echo "[1/6] 更新系统包..."
sudo apt-get update
sudo apt-get upgrade -y

# 安装Nginx
echo "[2/6] 安装Nginx..."
sudo apt-get install -y nginx

# 安装Node.js (如果需要后端服务)
echo "[3/6] 安装Node.js..."
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# 安装PM2 (用于后端进程管理)
echo "[4/6] 安装PM2..."
sudo npm install -g pm2

# 安装Certbot (SSL证书)
echo "[5/6] 安装Certbot..."
sudo apt-get install -y certbot python3-certbot-nginx

# 创建项目目录
echo "[6/6] 创建项目目录..."
sudo mkdir -p /var/www/daodecision
sudo chown -R $USER:$USER /var/www/daodecision

# 配置防火墙
echo "配置防火墙规则..."
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw --force enable

echo ""
echo "✅ 服务器初始化完成！"
echo ""
echo "下一步："
echo "1. 在本地运行: ./deploy.sh"
echo "2. 配置域名DNS指向此服务器"
echo "3. 配置SSL: sudo certbot --nginx -d daodecision.com"
