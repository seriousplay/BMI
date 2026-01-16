# 天道决策 - AWS部署指南

## 📋 部署前准备

### 1. AWS服务器配置

**实例信息**:
- 实例ID: `i-0bc273134f58f68b5`
- 公网IP: `13.62.102.231`
- 域名: `daodecision.com`

**安全组规则**（AWS控制台 → EC2 → 安全组）:
```
入站规则:
- SSH (22)     - 来源: 您的IP
- HTTP (80)    - 来源: 0.0.0.0/0
- HTTPS (443)  - 来源: 0.0.0.0/0
```

### 2. SSH密钥配置

将AWS密钥添加到SSH配置：

```bash
# 方法A: 使用密钥文件
ssh -i /path/to/your-key.pem ubuntu@13.62.102.231

# 方法B: 添加到SSH config (~/.ssh/config)
Host daodecision
    HostName 13.62.102.231
    User ubuntu
    IdentityFile ~/.ssh/your-key.pem
```

### 3. 域名DNS配置

在域名提供商（如Cloudflare/阿里云/腾讯云）添加A记录：

```
类型: A
主机: @
值: 13.62.102.231
TTL: 自动

类型: A
主机: www
值: 13.62.102.231
TTL: 自动
```

验证DNS解析：
```bash
dig daodecision.com
# 应显示: daodecision.com. IN A 13.62.102.231
```

---

## 🚀 部署步骤

### Step 1: 初始化AWS服务器（仅首次）

SSH登录到服务器并运行初始化脚本：

```bash
# 上传初始化脚本
scp deploy/server-init.sh ubuntu@13.62.102.231:~/

# SSH登录
ssh ubuntu@13.62.102.231

# 运行初始化
chmod +x server-init.sh
./server-init.sh
```

**或直接在本地运行**:
```bash
ssh ubuntu@13.62.102.231 'bash -s' < deploy/server-init.sh
```

### Step 2: 配置生产环境变量

复制并编辑生产环境配置：

```bash
cp .env.production .env
vim .env
```

填入真实的API密钥和配置。

### Step 3: 执行部署

```bash
# 确保deploy.sh有执行权限
chmod +x deploy.sh

# 执行部署
./deploy.sh
```

部署脚本会自动：
1. ✅ 构建生产版本 (`npm run build`)
2. ✅ 打包dist文件
3. ✅ 上传到AWS服务器
4. ✅ 解压并配置Nginx
5. ✅ 重启Nginx服务

### Step 4: 配置SSL证书

DNS解析生效后（通常1-24小时），配置HTTPS：

```bash
ssh ubuntu@13.62.102.231

# 自动获取Let's Encrypt证书
sudo certbot --nginx -d daodecision.com -d www.daodecision.com
```

Certbot会自动：
- 获取SSL证书
- 配置Nginx使用HTTPS
- 设置HTTP到HTTPS的自动重定向
- 配置证书自动续期

---

## 🔧 常用维护命令

### 查看Nginx状态
```bash
ssh ubuntu@13.62.102.231 'sudo systemctl status nginx'
```

### 查看Nginx日志
```bash
# 实时查看访问日志
ssh ubuntu@13.62.102.231 'sudo tail -f /var/log/nginx/daodecision_access.log'

# 查看错误日志
ssh ubuntu@13.62.102.231 'sudo tail -f /var/log/nginx/daodecision_error.log'
```

### 重启Nginx
```bash
ssh ubuntu@13.62.102.231 'sudo systemctl restart nginx'
```

### 测试Nginx配置
```bash
ssh ubuntu@13.62.102.231 'sudo nginx -t'
```

### 更新部署
```bash
# 简单执行
./deploy.sh

# 仅更新前端资源（不重启Nginx）
npm run build
scp -r dist/* ubuntu@13.62.102.231:/var/www/daodecision/html/
```

### 查看SSL证书状态
```bash
ssh ubuntu@13.62.102.231 'sudo certbot certificates'
```

### 手动续期SSL证书
```bash
ssh ubuntu@13.62.102.231 'sudo certbot renew'
```

---

## 🐛 故障排查

### 1. SSH连接失败

**问题**: `ssh: connect to host 13.62.102.231 port 22: Connection refused`

**解决方案**:
- 检查AWS安全组是否允许SSH (端口22)
- 检查实例是否正在运行
- 使用正确的SSH密钥和用户名

### 2. 网站无法访问

**检查清单**:
```bash
# 1. 检查Nginx是否运行
ssh ubuntu@13.62.102.231 'sudo systemctl status nginx'

# 2. 检查端口是否监听
ssh ubuntu@13.62.102.231 'sudo netstat -tlnp | grep :80'

# 3. 检查防火墙规则
ssh ubuntu@13.62.102.231 'sudo ufw status'

# 4. 检查文件是否存在
ssh ubuntu@13.62.102.231 'ls -la /var/www/daodecision/html/'
```

### 3. SSL证书申请失败

**常见原因**:
- DNS尚未解析到正确IP
- 80端口未开放
- 域名被其他证书占用

**验证DNS**:
```bash
dig daodecision.com +short
# 应输出: 13.62.102.231
```

### 4. 构建失败

**检查**:
```bash
# 查看Node版本
node --version  # 应为 v16+

# 清除缓存重新安装
rm -rf node_modules dist
npm install
npm run build
```

---

## 📊 性能优化建议

### 1. 启用CDN（可选）

使用Cloudflare CDN加速全球访问：
1. 将域名DNS迁移到Cloudflare
2. 启用代理（橙色云朵）
3. 配置缓存规则

### 2. 数据库连接池

如果使用自己的后端API，配置Supabase连接池：
```javascript
// supabase.js
const supabase = createClient(url, key, {
  auth: {
    persistSession: true,
    autoRefreshToken: true,
  },
  db: {
    schema: 'public'
  },
  global: {
    fetch: (...args) => fetch(...args),
  }
})
```

### 3. Gzip压缩

已在Nginx配置中启用，可调整压缩级别：
```nginx
gzip_comp_level 6;  # 1-9，越高压缩越好但CPU消耗越大
```

---

## 🔒 安全检查清单

- [x] SSL证书已配置
- [x] HTTP自动重定向到HTTPS
- [x] 安全头已添加 (X-Frame-Options, X-XSS-Protection等)
- [x] 防火墙规则已配置
- [ ] 定期更新系统和软件包
- [ ] 配置fail2ban防止暴力攻击
- [ ] 设置定期备份

---

## 📞 支持

如有问题，请检查：
1. Nginx错误日志: `/var/log/nginx/daodecision_error.log`
2. Certbot日志: `/var/log/letsencrypt/letsencrypt.log`
3. 系统日志: `journalctl -xe`

---

**最后更新**: 2026-01-02
