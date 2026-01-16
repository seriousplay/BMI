# AWS 快速部署指南 - 天道决策项目

## 📋 前提条件

- ✅ 项目已构建完成（`npm run build`）
- ✅ 已配置SSH密钥访问AWS服务器
- ✅ 服务器IP: 13.62.102.231

## 🚀 方法一：使用自动部署脚本（推荐）

### 步骤1：构建项目
```bash
npm run build
```

### 步骤2：执行部署脚本
```bash
./deploy.sh
```

脚本会自动完成：
- 检查本地构建
- 上传文件到服务器
- 安装必要的依赖（PM2、serve）
- 启动应用

### 步骤3：访问网站
打开浏览器访问：**http://13.62.102.231:3000**

---

## 🔧 方法二：手动部署

### 1. 连接到服务器
```bash
ssh ubuntu@13.62.102.231
```

### 2. 安装依赖
```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装 Node.js 18
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# 安装 PM2 和 serve
sudo npm install -g pm2 serve
```

### 3. 上传项目文件

**在本地执行：**
```bash
scp -r dist ubuntu@13.62.102.231:/home/ubuntu/daodecision
```

### 4. 在服务器上启动应用

**在服务器上执行：**
```bash
# 进入项目目录
cd ~/daodecision

# 使用 PM2 启动
pm2 start serve --name "daodecision" -- dist -l 3000

# 配置开机自启
pm2 save
pm2 startup
```

### 5. 开放防火墙端口
```bash
sudo ufw allow 3000/tcp
sudo ufw reload
```

### 6. 配置AWS安全组
在AWS控制台：
1. 进入 EC2 -> 安全组
2. 找到对应的安全组
3. 添加入站规则：
   - 类型：自定义 TCP
   - 端口范围：3000
   - 源：0.0.0.0/0

---

## 📊 方法三：使用Nginx反向代理（生产环境推荐）

### 1. 安装Nginx
```bash
sudo apt install -y nginx
```

### 2. 创建配置文件
```bash
sudo nano /etc/nginx/sites-available/daodecision
```

粘贴以下内容：
```nginx
server {
    listen 80;
    server_name 13.62.102.231;

    root /home/ubuntu/daodecision/dist;
    index index.html;

    gzip on;
    gzip_types text/plain text/css application/json application/javascript;

    location ~* \.(jpg|jpeg|png|gif|ico|css|js)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

### 3. 启用配置
```bash
sudo ln -s /etc/nginx/sites-available/daodecision /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 4. 开放80端口
```bash
sudo ufw allow 80/tcp
```

### 5. 访问网站
打开浏览器访问：**http://13.62.102.231**

---

## 🔄 更新部署

### 使用Git更新
```bash
ssh ubuntu@13.62.102.231
cd ~/daodecision
git pull origin main
npm install
npm run build
pm2 restart daodecision
```

### 上传新构建
```bash
# 本地构建
npm run build

# 上传
scp -r dist ubuntu@13.62.102.231:/home/ubuntu/daodecision/

# 重启
ssh ubuntu@13.62.102.231 'pm2 restart daodecision'
```

---

## 🛠️ 常用命令

### PM2管理
```bash
# 查看状态
pm2 status

# 查看日志
pm2 logs daodecision

# 重启应用
pm2 restart daodecision

# 停止应用
pm2 stop daodecision

# 查看详细信息
pm2 show daodecision
```

### 服务器监控
```bash
# 查看端口监听
sudo netstat -tulpn | grep :3000

# 查看系统资源
htop
free -h
df -h

# 查看Nginx日志
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

---

## 🐛 故障排查

### 应用无法访问
1. 检查PM2状态：`pm2 status`
2. 检查端口监听：`sudo netstat -tulpn | grep :3000`
3. 查看错误日志：`pm2 logs daodecision --err`
4. 检查防火墙：`sudo ufw status`

### 构建失败
```bash
# 清理缓存
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
npm run build
```

### SSH连接问题
1. 检查安全组是否开放22端口
2. 确认使用正确的用户名和密钥
3. 使用 `-v` 参数调试：`ssh -v ubuntu@13.62.102.231`

---

## 📈 性能优化

### 1. 启用HTTP/2
编辑 `/etc/nginx/nginx.conf`：
```nginx
http {
    http2 on;
}
```

### 2. 配置缓存策略
在Nginx配置中已包含（见方法三）

### 3. 使用CDN
考虑使用AWS CloudFront或Cloudflare CDN加速

---

## 🔒 安全建议

1. **配置HTTPS**
   ```bash
   sudo apt install -y certbot python3-certbot-nginx
   sudo certbot --nginx -d 13.62.102.231
   ```

2. **限制SSH访问**
   - 使用密钥认证，禁用密码登录
   - 修改默认SSH端口
   - 使用fail2ban防止暴力破解

3. **定期更新**
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

4. **配置备份**
   - 定期备份数据库
   - 备份重要配置文件

---

## 📞 获取帮助

- 查看完整文档：`cat DEPLOYMENT_GUIDE.md`
- PM2文档：https://pm2.keymetrics.io/
- Nginx文档：https://nginx.org/en/docs/
- AWS文档：https://docs.aws.amazon.com/

---

**祝部署顺利！** 🎉

如有问题，请查看 `DEPLOYMENT_GUIDE.md` 获取详细说明。
