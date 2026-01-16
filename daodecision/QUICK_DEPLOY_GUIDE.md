# ⚡ 天道决策 - 快速部署指南

**30秒开始部署** | 目标: AWS 13.62.102.231 | 域名: daodecision.com

---

## 🚀 三步部署

### 1️⃣ 配置SSH（1分钟）

```bash
# 设置密钥权限
chmod 400 ~/.ssh/your-aws-key.pem

# 添加到SSH配置（可选，方便后续使用）
cat >> ~/.ssh/config << 'SSH'
Host aws-dao
    HostName 13.62.102.231
    User ubuntu
    IdentityFile ~/.ssh/your-aws-key.pem
SSH

# 测试连接
ssh aws-dao  # 或 ssh -i ~/.ssh/your-aws-key.pem ubuntu@13.62.102.231
```

### 2️⃣ 初始化服务器（3-5分钟，仅首次）

```bash
# 一键初始化
ssh aws-dao 'bash -s' < deploy/server-init.sh

# 或者登录后执行
ssh aws-dao
sudo apt update && sudo apt install -y nginx certbot python3-certbot-nginx
sudo ufw allow 22/tcp && sudo ufw allow 80/tcp && sudo ufw allow 443/tcp
sudo ufw --force enable
exit
```

### 3️⃣ 部署应用（2-3分钟）

```bash
# 一键部署
./deploy.sh

# 或手动部署
npm run build
cd dist && tar -czf ../dist.tar.gz . && cd ..
scp dist.tar.gz aws-dao:/var/www/daodecision/
ssh aws-dao 'cd /var/www/daodecision && sudo rm -rf html && sudo mkdir html && sudo tar -xzf dist.tar.gz -C html/ && sudo chown -R www-data:www-data html/'
```

---

## 🌐 配置DNS（DNS提供商操作）

| 记录类型 | 主机记录 | 记录值 | TTL |
|---------|---------|--------|-----|
| A | @ | 13.62.102.231 | 600 |
| A | www | 13.62.102.231 | 600 |

验证：`dig daodecision.com +short` 应返回 `13.62.102.231`

---

## 🔒 配置SSL（DNS生效后，2分钟）

```bash
ssh aws-dao
sudo certbot --nginx -d daodecision.com -d www.daodecision.com
# 输入邮箱 → 同意条款(Y) → 选择重定向(2)
```

---

## ✅ 验证部署

```bash
# 1. 检查Nginx状态
ssh aws-dao 'sudo systemctl status nginx'

# 2. 访问网站
curl -I http://13.62.102.231  # 使用IP（立即可用）
curl -I http://daodecision.com  # 使用域名（DNS生效后）

# 3. 查看日志
ssh aws-dao 'sudo tail -20 /var/log/nginx/daodecision_access.log'
```

---

## 🔄 更新部署（每次更新）

```bash
# 简单方式
./deploy.sh

# 极速更新（跳过配置）
npm run build && \
cd dist && tar -czf ../dist.tar.gz . && cd .. && \
scp dist.tar.gz aws-dao:/var/www/daodecision/ && \
ssh aws-dao 'cd /var/www/daodecision && rm -rf html && mkdir html && tar -xzf dist.tar.gz -C html/ && rm dist.tar.gz'
```

---

## 🆘 常见问题

### SSH连接失败
```bash
# 检查密钥权限
ls -l ~/.ssh/your-aws-key.pem  # 应显示 -r--------

# 检查AWS安全组
# AWS控制台 → EC2 → 安全组 → 入站规则
# 必须有: SSH (22) 允许您的IP
```

### 网站无法访问
```bash
# 1. 检查Nginx
ssh aws-dao 'sudo nginx -t && sudo systemctl restart nginx'

# 2. 检查文件
ssh aws-dao 'ls -la /var/www/daodecision/html/index.html'

# 3. 检查端口
ssh aws-dao 'sudo netstat -tlnp | grep :80'
```

### SSL证书失败
```bash
# DNS必须先解析成功
dig daodecision.com +short  # 必须返回 13.62.102.231

# 查看详细错误
ssh aws-dao 'sudo tail -50 /var/log/letsencrypt/letsencrypt.log'
```

---

## 📞 帮助资源

- **详细指南**: `DEPLOYMENT_READY.md`
- **维护手册**: `deploy/README.md`  
- **部署脚本**: `deploy.sh`
- **服务器初始化**: `deploy/server-init.sh`

---

## 🎯 部署检查清单

- [ ] SSH密钥配置完成
- [ ] 服务器已初始化（Nginx已安装）
- [ ] 应用已部署（可通过IP访问）
- [ ] DNS已配置（域名解析正确）
- [ ] SSL证书已安装（HTTPS可访问）
- [ ] 测试所有功能正常

---

**最后更新**: 2026-01-02 | **服务器**: 13.62.102.231 | **状态**: ✅ 就绪
