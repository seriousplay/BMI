#!/bin/bash

# 天道决策 AWS部署脚本
# 目标服务器: 13.62.102.231 (daodecision.com)

set -e  # 遇到错误立即退出

# 颜色输出
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

# 配置
AWS_HOST="13.61.60.178"  # 新实例公网IP
AWS_USER="ubuntu"
INSTANCE_ID="i-08fc2ef4abc327e6f"  # 新实例ID
DOMAIN="daodecision.com"
PROJECT_NAME="daodecision"
REMOTE_DIR="/var/www/${PROJECT_NAME}"
SSH_KEY="${HOME}/.ssh/heyiqing.pem"  # SSH密钥文件路径
SSH_CMD="ssh -i ${SSH_KEY} -o ConnectTimeout=10 -o StrictHostKeyChecking=no"
SCP_CMD="scp -i ${SSH_KEY}"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}天道决策 - 自动部署到AWS${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Step 1: 检查本地环境
echo -e "${GREEN}[1/8] 检查本地环境...${NC}"
if [ ! -f "package.json" ]; then
    echo -e "${RED}错误: package.json不存在${NC}"
    exit 1
fi

# Step 2: 构建生产版本
echo -e "${GREEN}[2/8] 构建生产版本...${NC}"
npm run build

if [ ! -d "dist" ]; then
    echo -e "${RED}错误: 构建失败，dist目录不存在${NC}"
    exit 1
fi

# Step 3: 打包dist目录
echo -e "${GREEN}[3/8] 打包构建文件...${NC}"
cd dist
tar -czf ../dist.tar.gz .
cd ..

# Step 4: 测试SSH连接
echo -e "${GREEN}[4/8] 测试SSH连接...${NC}"
echo "目标: ${AWS_USER}@${AWS_HOST}"
echo "密钥: ${SSH_KEY}"

if [ ! -f "${SSH_KEY}" ]; then
    echo -e "${RED}错误: SSH密钥文件不存在: ${SSH_KEY}${NC}"
    exit 1
fi

if ! ${SSH_CMD} ${AWS_USER}@${AWS_HOST} "echo 'SSH连接成功'" 2>/dev/null; then
    echo -e "${RED}错误: 无法连接到AWS服务器${NC}"
    echo "请确保："
    echo "1. AWS安全组允许您的IP (120.245.23.171) 访问端口22"
    echo "2. EC2实例状态为'正在运行'"
    echo "3. 密钥文件 ${SSH_KEY} 与实例匹配"
    echo ""
    echo "📌 配置AWS安全组入站规则："
    echo "   类型: SSH | 协议: TCP | 端口: 22 | 源: 120.245.23.171/32"
    exit 1
fi

# Step 5: 创建远程目录
echo -e "${GREEN}[5/8] 创建远程目录...${NC}"
${SSH_CMD} ${AWS_USER}@${AWS_HOST} "sudo mkdir -p ${REMOTE_DIR} && sudo chown -R ${AWS_USER}:${AWS_USER} ${REMOTE_DIR}"

# Step 6: 上传文件
echo -e "${GREEN}[6/8] 上传构建文件...${NC}"
${SCP_CMD} dist.tar.gz ${AWS_USER}@${AWS_HOST}:${REMOTE_DIR}/

# Step 7: 在服务器上部署
echo -e "${GREEN}[7/8] 在服务器上部署应用...${NC}"
${SSH_CMD} ${AWS_USER}@${AWS_HOST} << 'ENDSSH'
set -e
cd /var/www/daodecision
rm -rf html
mkdir -p html
tar -xzf dist.tar.gz -C html/
rm dist.tar.gz
sudo chown -R www-data:www-data html/ 2>/dev/null || sudo chown -R nginx:nginx html/
echo "✅ 应用文件部署完成"
ENDSSH

# Step 8: 配置并重启Nginx
echo -e "${GREEN}[8/8] 配置Nginx...${NC}"
${SSH_CMD} ${AWS_USER}@${AWS_HOST} 'bash -s' << 'ENDSSH'
# 检测是否已配置SSL
if [ -d /etc/letsencrypt/live/daodecision.com ]; then
    echo "检测到SSL证书，跳过配置覆盖，仅重启Nginx"
    # 只重启Nginx，不覆盖配置
    if sudo nginx -t; then
        sudo systemctl reload nginx || sudo service nginx reload
        echo "✅ Nginx已重新加载"
    else
        echo "❌ Nginx配置测试失败"
        exit 1
    fi
else
    echo "首次部署，创建基础Nginx配置"
    # 创建Nginx配置
    sudo tee /etc/nginx/sites-available/daodecision > /dev/null << 'EOF'
server {
    listen 80;
    server_name daodecision.com www.daodecision.com 13.61.60.178;

    root /var/www/daodecision/html;
    index index.html;

    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/x-javascript application/xml+rss application/javascript application/json;

    location / {
        try_files $uri $uri/ /index.html;
        add_header Cache-Control "no-cache";
    }

    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    access_log /var/log/nginx/daodecision_access.log;
    error_log /var/log/nginx/daodecision_error.log;
}
EOF

    # 启用站点
    sudo mkdir -p /etc/nginx/sites-enabled
    sudo ln -sf /etc/nginx/sites-available/daodecision /etc/nginx/sites-enabled/
    sudo rm -f /etc/nginx/sites-enabled/default

    # 测试并重启Nginx
    if sudo nginx -t; then
        sudo systemctl restart nginx || sudo service nginx restart
        sudo systemctl enable nginx || sudo service nginx enable
        echo "✅ Nginx配置完成"
    else
        echo "❌ Nginx配置测试失败"
        exit 1
    fi
fi
ENDSSH

# 清理
echo ""
echo -e "${GREEN}清理临时文件...${NC}"
rm -f dist.tar.gz

# 完成
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}🎉 部署完成！${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo "📋 部署信息："
echo "  服务器IP: ${AWS_HOST}"
echo "  域名: http://${DOMAIN}"
echo "  实例ID: ${INSTANCE_ID}"
echo ""
echo "🔗 访问地址："
echo "  HTTP: http://${DOMAIN}"
echo "  直接IP: http://${AWS_HOST}"
echo ""
echo "📝 后续操作："
echo "  1. 确认域名DNS已解析到 ${AWS_HOST}"
echo "  2. 访问 http://${DOMAIN} 验证部署"
echo "  3. 配置SSL: ${SSH_CMD} ${AWS_USER}@${AWS_HOST} 'sudo certbot --nginx -d daodecision.com -d www.daodecision.com'"
echo ""
