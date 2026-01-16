# AWS 云服务器部署指南

## 服务器信息
- **实例ID**: i-0bc273134f58f68b5
- **公有 IPv4**: 13.62.102.231
- **项目名称**: 天道决策 (DaoDecision)

## 前置要求

### 本地环境
1. 确保已安装 `npm` 和 `node`
2. 确保项目已构建完成：`npm run build`

### AWS 服务器环境
1. 确保服务器已安装 Node.js (建议版本 >= 18)
2. 确保服务器已安装 `pm2` (进程管理器)

## 部署步骤

### 方案一：使用 PM2 部署 (推荐)

#### 1. 连接到服务器
```bash
# 使用 SSH 连接到您的 AWS 服务器
ssh ubuntu@13.62.102.231

# 或者使用您的用户名
ssh <username>@13.62.102.231
```

#### 2. 安装必要的依赖
```bash
# 更新系统包
sudo apt update && sudo apt upgrade -y

# 安装 Node.js (如果未安装)
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# 安装 PM2
sudo npm install -g pm2

# 安装简单的 HTTP 服务器
sudo npm install -g serve
```

#### 3. 上传项目文件

**方式 A: 使用 SCP 上传**
```bash
# 在本地执行
scp -r dist ubuntu@13.62.102.231:/home/ubuntu/daodecision

# 或者指定目录
scp -r dist ubuntu@13.62.102.231:~/
```

**方式 B: 使用 Git (推荐)**
```bash
# 在服务器上执行
cd ~
git clone https://github.com/seriousplay/BMI.git daodecision
cd daodecision
npm install
npm run build
```

#### 4. 使用 PM2 启动应用

```bash
# 进入项目目录
cd ~/daodecision

# 启动应用（使用 serve 作为静态文件服务器）
pm2 start serve --name "daodecision" -- dist -l 3000

# 或者使用 ecosystem 文件（见下方）
pm2 start ecosystem.config.js
```

#### 5. 配置 PM2 开机自启
```bash
# 保存 PM2 进程列表
pm2 save

# 设置开机自启
pm2 startup

# 按照提示执行生成的命令
```

#### 6. 配置防火墙
```bash
# 开放 3000 端口
sudo ufw allow 3000/tcp

# 或者使用 AWS 安全组配置
# 在 AWS 控制台 -> EC2 -> 安全组 -> 添加入站规则
# 端口: 3000, 协议: TCP, 源: 0.0.0.0/0
```

### 方案二：使用 Nginx 反向代理 (生产环境推荐)

#### 1. 安装 Nginx
```bash
sudo apt install -y nginx
```

#### 2. 创建 Nginx 配置文件
```bash
sudo nano /etc/nginx/sites-available/daodecision
```

#### 3. 配置内容
```nginx
server {
    listen 80;
    server_name 13.62.102.231;

    root /home/ubuntu/daodecision/dist;
    index index.html;

    # 开启 gzip 压缩
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml text/javascript;

    # 缓存静态资源
    location ~* \.(jpg|jpeg|png|gif|ico|css|js)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # SPA 路由支持
    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

#### 4. 启用配置
```bash
# 创建符号链接
sudo ln -s /etc/nginx/sites-available/daodecision /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重启 Nginx
sudo systemctl restart nginx
```

#### 5. 使用 PM2 管理 Node.js 应用（如果需要 API）
```bash
pm2 start node --name "daodecision-api" -- app.js -l 3001
```

## PM2 生态系统配置文件

创建 `ecosystem.config.js` 文件：

```javascript
module.exports = {
  apps: [
    {
      name: 'daodecision-frontend',
      script: 'serve',
      args: 'dist -l 3000',
      cwd: '/home/ubuntu/daodecision',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '1G',
      env: {
        NODE_ENV: 'production'
      }
    }
  ]
};
```

## 验证部署

### 1. 检查 PM2 状态
```bash
pm2 status
pm2 logs daodecision
```

### 2. 测试网站访问
在浏览器中访问：
- http://13.62.102.231:3000 (如果使用 PM2 直接托管)
- http://13.62.102.231 (如果使用 Nginx 反向代理)

### 3. 查看日志
```bash
# PM2 日志
pm2 logs daodecision --lines 100

# Nginx 日志
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

## 常用 PM2 命令

```bash
# 启动应用
pm2 start daodecision

# 停止应用
pm2 stop daodecision

# 重启应用
pm2 restart daodecision

# 查看状态
pm2 status

# 查看日志
pm2 logs daodecision

# 清除日志
pm2 flush

# 删除应用
pm2 delete daodecision

# 重置列表
pm2 reset
```

## 更新部署

### 快速更新步骤
```bash
# 1. 在服务器上拉取最新代码
cd ~/daodecision
git pull origin main

# 2. 安装依赖
npm install

# 3. 构建新版本
npm run build

# 4. 重启应用
pm2 restart daodecision
```

## 故障排查

### 应用无法启动
```bash
# 检查端口占用
sudo netstat -tulpn | grep :3000

# 检查 PM2 日志
pm2 logs daodecision --err

# 手动测试
cd /home/ubuntu/daodecision/dist
serve -l 3000
```

### 网络访问问题
```bash
# 检查防火墙状态
sudo ufw status

# 检查 Nginx 状态
sudo systemctl status nginx

# 检查端口监听
sudo netstat -tulpn | grep :80
sudo netstat -tulpn | grep :3000
```

### 构建问题
```bash
# 清除缓存后重新构建
rm -rf node_modules
npm cache clean --force
npm install
npm run build
```

## 性能优化建议

### 1. 启用 HTTP/2 (Nginx)
编辑 `/etc/nginx/nginx.conf`：
```nginx
http {
    # ... 其他配置
    http2 on;
}
```

### 2. 配置缓存
编辑 Nginx 配置：
```nginx
location /assets/ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}

location ~* \.(?:js|css)$ {
    expires 30d;
    add_header Cache-Control "public";
}
```

### 3. 启用压缩
在 Nginx 配置中已包含 gzip 配置（见上文）

## 安全建议

1. **使用 HTTPS**
   - 申请 SSL 证书（Let's Encrypt 免费）
   - 配置 Nginx SSL

2. **配置防火墙**
   - 只开放必要的端口（80, 443）
   - 使用安全组限制访问

3. **定期更新**
   - 定期更新系统包
   - 更新 Node.js 版本

4. **监控**
   - 配置 AWS CloudWatch 监控
   - 设置告警通知

## 域名配置（可选）

如果您有域名，可以配置域名指向服务器 IP：

1. 在域名提供商处添加 A 记录：
   - 记录类型: A
   - 主机记录: @ 或 www
   - 记录值: 13.62.102.231
   - TTL: 3600

2. 更新 Nginx 配置中的 server_name

## 联系与支持

如有问题，请检查：
- AWS EC2 控制台
- PM2 文档: https://pm2.keymetrics.io/
- Nginx 文档: https://nginx.org/en/docs/

---

**祝部署顺利！** 🚀
