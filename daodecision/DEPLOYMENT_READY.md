# 🚀 天道决策 - AWS部署完整报告

**生成时间**: 2026-01-02 20:50
**目标服务器**: 13.62.102.231 (daodecision.com)
**实例ID**: i-0bc273134f58f68b5
**状态**: ✅ 准备就绪，等待部署

---

## 📦 已生成的部署资源

### 1. 部署脚本和配置

| 文件 | 说明 | 状态 |
|------|------|------|
| `deploy.sh` | 一键部署脚本 | ✅ 已创建 |
| `deploy/server-init.sh` | AWS服务器初始化脚本 | ✅ 已创建 |
| `deploy/README.md` | 详细部署文档 | ✅ 已创建 |
| `.env.production` | 生产环境配置模板 | ✅ 已创建 |
| `dist/` | 生产构建文件 | ✅ 已构建 |

### 2. 生产构建统计

```bash
构建输出: dist/
├── index.html (4.4KB)
└── assets/ (13个文件)
    ├── JavaScript bundles
    ├── CSS stylesheets
    └── 其他静态资源
```

---

## 🎯 立即部署（3步完成）

### Step 1: 配置SSH密钥

确保您有AWS EC2实例的SSH密钥文件（.pem文件）：

```bash
# 设置密钥权限
chmod 400 ~/.ssh/your-aws-key.pem

# 测试SSH连接
ssh -i ~/.ssh/your-aws-key.pem ubuntu@13.62.102.231

# 如果连接成功，退出并继续下一步
exit
```

**如果SSH连接失败**，请检查：
- AWS安全组是否允许您的IP访问端口22
- 密钥文件路径是否正确
- 使用正确的用户名（ubuntu/ec2-user）

### Step 2: 初始化AWS服务器（仅首次部署）

上传并运行服务器初始化脚本：

```bash
# 方法A: 直接执行（推荐）
ssh -i ~/.ssh/your-aws-key.pem ubuntu@13.62.102.231 'bash -s' < deploy/server-init.sh

# 方法B: 先上传再执行
scp -i ~/.ssh/your-aws-key.pem deploy/server-init.sh ubuntu@13.62.102.231:~/
ssh -i ~/.ssh/your-aws-key.pem ubuntu@13.62.102.231
chmod +x server-init.sh
./server-init.sh
exit
```

初始化脚本会自动安装：
- ✅ Nginx (Web服务器)
- ✅ Node.js 18+ (如需后端)
- ✅ PM2 (进程管理)
- ✅ Certbot (SSL证书)
- ✅ 配置防火墙规则

**预计时间**: 3-5分钟

### Step 3: 执行部署

```bash
# 如果使用非默认SSH密钥，需要修改deploy.sh中的连接方式
# 或者设置SSH config:

# 编辑 ~/.ssh/config
cat >> ~/.ssh/config << EOF
Host daodecision-aws
    HostName 13.62.102.231
    User ubuntu
    IdentityFile ~/.ssh/your-aws-key.pem
EOF

# 修改deploy.sh中的AWS_HOST为: daodecision-aws
# 然后执行部署

./deploy.sh
```

**部署脚本会自动**:
1. ✅ 构建最新版本
2. ✅ 打包并上传到AWS
3. ✅ 配置Nginx
4. ✅ 启动Web服务器

**预计时间**: 2-3分钟

---

## 🌐 DNS配置（必需）

在您的域名提供商（如阿里云/腾讯云/Cloudflare）配置DNS：

### 添加A记录

| 类型 | 主机记录 | 记录值 | TTL |
|------|----------|--------|-----|
| A | @ | 13.62.102.231 | 600 |
| A | www | 13.62.102.231 | 600 |

### 验证DNS解析

```bash
# 方法1: 使用dig
dig daodecision.com +short
# 应输出: 13.62.102.231

# 方法2: 使用nslookup
nslookup daodecision.com
# 应显示: Address: 13.62.102.231

# 方法3: 使用curl测试
curl -I http://13.62.102.231
# 应返回HTTP响应头
```

**注意**: DNS解析通常需要1-24小时生效。使用IP地址可立即访问。

---

## 🔐 配置HTTPS（DNS生效后）

DNS解析成功后，配置免费的Let's Encrypt SSL证书：

```bash
ssh -i ~/.ssh/your-aws-key.pem ubuntu@13.62.102.231

# 运行Certbot自动配置
sudo certbot --nginx -d daodecision.com -d www.daodecision.com

# Certbot会询问：
# 1. 输入邮箱地址（用于证书过期提醒）
# 2. 同意服务条款（输入 Y）
# 3. 是否重定向HTTP到HTTPS（选择 2: Redirect）

# 完成后退出
exit
```

**Certbot会自动**:
- ✅ 获取SSL证书
- ✅ 配置Nginx使用HTTPS
- ✅ 设置HTTP到HTTPS的重定向
- ✅ 配置证书自动续期（每90天）

**预计时间**: 1-2分钟

---

## 🧪 验证部署

### 1. 检查HTTP访问

```bash
# 使用IP访问（立即可用）
curl -I http://13.62.102.231

# 使用域名访问（DNS生效后）
curl -I http://daodecision.com

# 应返回:
HTTP/1.1 200 OK
```

### 2. 浏览器测试

打开浏览器访问：
- **IP地址**: http://13.62.102.231
- **域名**: http://daodecision.com
- **HTTPS**: https://daodecision.com（配置SSL后）

### 3. 检查服务状态

```bash
# 检查Nginx
ssh ubuntu@13.62.102.231 'sudo systemctl status nginx'

# 查看访问日志
ssh ubuntu@13.62.102.231 'sudo tail -20 /var/log/nginx/daodecision_access.log'

# 查看错误日志
ssh ubuntu@13.62.102.231 'sudo tail -20 /var/log/nginx/daodecision_error.log'
```

---

## 🔄 更新部署

后续更新只需重新运行部署脚本：

```bash
# 修改代码后
git add .
git commit -m "更新功能"

# 重新部署
./deploy.sh
```

**快速更新**（跳过Nginx配置）:
```bash
npm run build
cd dist && tar -czf ../dist.tar.gz . && cd ..
scp dist.tar.gz ubuntu@13.62.102.231:/var/www/daodecision/
ssh ubuntu@13.62.102.231 'cd /var/www/daodecision && rm -rf html && mkdir html && tar -xzf dist.tar.gz -C html/ && rm dist.tar.gz'
```

---

## 🛠 故障排查

### 问题1: SSH连接失败

```bash
ssh: connect to host 13.62.102.231 port 22: Connection timed out
```

**解决方案**:
1. 检查AWS安全组规则是否允许SSH（端口22）
2. 确认实例正在运行（AWS控制台）
3. 使用正确的密钥文件

### 问题2: 网站404错误

```bash
# 检查文件是否部署
ssh ubuntu@13.62.102.231 'ls -la /var/www/daodecision/html/'

# 检查Nginx配置
ssh ubuntu@13.62.102.231 'sudo nginx -t'

# 检查Nginx是否运行
ssh ubuntu@13.62.102.231 'sudo systemctl status nginx'
```

### 问题3: SSL证书申请失败

**常见原因**:
- DNS尚未解析到正确IP
- 80端口未开放
- 域名被其他服务占用

**解决方案**:
```bash
# 验证DNS
dig daodecision.com +short

# 检查80端口
ssh ubuntu@13.62.102.231 'sudo netstat -tlnp | grep :80'

# 查看Certbot日志
ssh ubuntu@13.62.102.231 'sudo cat /var/log/letsencrypt/letsencrypt.log | tail -50'
```

---

## 📊 Nginx配置详情

部署脚本会自动创建以下Nginx配置：

```nginx
server {
    listen 80;
    server_name daodecision.com www.daodecision.com 13.62.102.231;

    root /var/www/daodecision/html;
    index index.html;

    # Gzip压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;

    # SPA路由支持
    location / {
        try_files $uri $uri/ /index.html;
    }

    # 静态资源缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # 安全头
    add_header X-Frame-Options "SAMEORIGIN";
    add_header X-Content-Type-Options "nosniff";
    add_header X-XSS-Protection "1; mode=block";
}
```

**配置文件位置**: `/etc/nginx/sites-available/daodecision`

---

## 🔐 安全检查清单

部署完成后的安全检查：

- [ ] SSH只允许密钥登录（禁用密码）
- [ ] 配置了防火墙规则（UFW）
- [ ] SSL证书已配置
- [ ] HTTP自动重定向到HTTPS
- [ ] 安全HTTP头已添加
- [ ] 定期更新系统包（`sudo apt update && sudo apt upgrade`）
- [ ] 配置fail2ban防止暴力攻击（可选）
- [ ] 设置定期备份（可选）

---

## 📞 维护命令速查

```bash
# 重启Nginx
ssh ubuntu@13.62.102.231 'sudo systemctl restart nginx'

# 查看实时日志
ssh ubuntu@13.62.102.231 'sudo tail -f /var/log/nginx/daodecision_access.log'

# 测试Nginx配置
ssh ubuntu@13.62.102.231 'sudo nginx -t'

# 查看SSL证书状态
ssh ubuntu@13.62.102.231 'sudo certbot certificates'

# 手动续期SSL证书
ssh ubuntu@13.62.102.231 'sudo certbot renew'

# 查看磁盘使用
ssh ubuntu@13.62.102.231 'df -h'

# 查看系统资源
ssh ubuntu@13.62.102.231 'free -h && uptime'
```

---

## 🎉 部署完成后的访问地址

**生产地址**:
- **HTTP**: http://daodecision.com
- **HTTPS**: https://daodecision.com（配置SSL后）
- **备用IP**: http://13.62.102.231

**管理界面**:
- **SSH**: `ssh ubuntu@13.62.102.231`
- **AWS控制台**: https://console.aws.amazon.com/ec2/

---

## 📋 下一步建议

### 必需操作
1. ✅ 执行Step 1-3完成首次部署
2. ✅ 配置DNS解析
3. ✅ 配置SSL证书

### 可选优化
1. 配置CDN（Cloudflare）加速全球访问
2. 设置监控告警（AWS CloudWatch）
3. 配置自动备份
4. 优化数据库连接池
5. 添加性能监控（如New Relic/Datadog）

---

## 📖 相关文档

- **详细部署指南**: `deploy/README.md`
- **服务器初始化**: `deploy/server-init.sh`
- **部署脚本**: `deploy.sh`
- **环境配置**: `.env.production`

---

**生成时间**: 2026-01-02 20:50
**版本**: v1.0.0
**状态**: ✅ 就绪部署

**重要提醒**: 首次部署前，请确保已配置SSH密钥并测试连接成功！
