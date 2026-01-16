# 🎯 弹性IP部署指南

**新弹性IP**: 16.16.155.232
**实例ID**: i-0bc273134f58f68b5
**域名**: daodecision.com
**您的公网IP**: 120.245.23.171

---

## ✅ 已更新配置

- ✅ `deploy.sh` - 已更新为新弹性IP (16.16.155.232)
- ✅ Nginx配置 - 已更新server_name
- ✅ 生产构建 - 就绪
- ✅ SSH密钥 - daodecision.pem

---

## 🚧 当前状态

**SSH连接测试**:
```bash
ssh -i daodecision.pem ubuntu@16.16.155.232
❌ Connection timed out
```

**原因**: 安全组规则仍需配置（弹性IP绑定后安全组规则保持不变，但需确认开放）

---

## 🎯 立即配置（2分钟）

### 步骤1: 配置安全组入站规则

1. 访问AWS控制台: https://console.aws.amazon.com/ec2/
2. 搜索实例ID: `i-0bc273134f58f68b5`
3. 点击实例进入详情页

#### 验证弹性IP绑定

在 **"网络"** 标签下，确认：
- **公有 IPv4 地址**: 16.16.155.232 ✅
- **弹性IP**: 16.16.155.232 ✅

#### 配置安全组

4. 点击 **"安全"** 标签
5. 点击安全组名称（如 sg-xxxxxxxxx）
6. 点击 **"入站规则"** → **"编辑入站规则"**
7. 确保以下规则存在（如不存在则添加）：

```
规则1: SSH
  类型: SSH
  协议: TCP
  端口范围: 22
  源: 120.245.23.171/32
  描述: 允许本地SSH访问

规则2: HTTP
  类型: HTTP
  协议: TCP
  端口范围: 80
  源: 0.0.0.0/0
  描述: 允许HTTP访问

规则3: HTTPS
  类型: HTTPS
  协议: TCP
  端口范围: 443
  源: 0.0.0.0/0
  描述: 允许HTTPS访问
```

8. 点击 **"保存规则"**

### 步骤2: 测试SSH连接

等待30秒后，运行：

```bash
ssh -i daodecision.pem ubuntu@16.16.155.232
```

**期望结果**: 看到Ubuntu欢迎信息

**如果仍然超时**:
- 再等待1分钟（安全组规则传播需要时间）
- 确认实例状态为"正在运行"
- 检查弹性IP是否正确绑定到实例

### 步骤3: 执行部署

SSH连接成功后，运行部署脚本：

```bash
cd /Users/heyiqing/LLM/daodecision
./deploy.sh
```

**部署脚本会自动**:
1. 构建生产版本
2. 测试SSH连接到 16.16.155.232
3. 初始化服务器（如需）
4. 上传并部署应用
5. 配置Nginx
6. 启动Web服务器

**预计耗时**: 3-5分钟

---

## 🌐 部署完成后

### 1. 立即访问（通过IP）

```bash
# 测试HTTP访问
curl -I http://16.16.155.232

# 浏览器访问
open http://16.16.155.232
```

### 2. 配置DNS（域名提供商）

**重要**: 将域名DNS的A记录更新为新的弹性IP

在您的域名提供商（阿里云/腾讯云/Cloudflare）中：

```
类型: A
主机记录: @
记录值: 16.16.155.232  ← 更新为新IP
TTL: 600

类型: A
主机记录: www
记录值: 16.16.155.232  ← 更新为新IP
TTL: 600
```

**验证DNS更新**:
```bash
dig daodecision.com +short
# 应返回: 16.16.155.232
```

**注意**: DNS更新通常需要1-24小时生效

### 3. 配置SSL证书（DNS生效后）

```bash
ssh -i daodecision.pem ubuntu@16.16.155.232
sudo certbot --nginx -d daodecision.com -d www.daodecision.com
```

Certbot会自动：
- 获取Let's Encrypt免费SSL证书
- 配置Nginx使用HTTPS
- 设置HTTP到HTTPS重定向
- 配置证书自动续期

---

## 🔧 维护命令

### 查看服务状态
```bash
ssh -i daodecision.pem ubuntu@16.16.155.232 'sudo systemctl status nginx'
```

### 查看访问日志
```bash
ssh -i daodecision.pem ubuntu@16.16.155.232 'sudo tail -f /var/log/nginx/daodecision_access.log'
```

### 查看错误日志
```bash
ssh -i daodecision.pem ubuntu@16.16.155.232 'sudo tail -f /var/log/nginx/daodecision_error.log'
```

### 重新部署（更新代码后）
```bash
./deploy.sh
```

---

## 📊 弹性IP优势

✅ **固定IP**: 即使实例重启，IP地址保持不变
✅ **快速切换**: 可以快速重新绑定到其他实例
✅ **DNS稳定**: 域名DNS配置无需频繁更改

---

## ⚠️ 重要提醒

### 弹性IP计费

AWS弹性IP在以下情况下**不收费**:
- ✅ 已绑定到正在运行的实例
- ✅ 实例只有一个弹性IP

AWS弹性IP在以下情况下**收费**:
- ❌ 未绑定到任何实例（按小时计费）
- ❌ 绑定到已停止的实例
- ❌ 实例有多个弹性IP（第二个起收费）

**建议**:
- 如不再使用，请在AWS控制台释放弹性IP
- 保持实例运行以避免额外费用

---

## 🔍 故障排查

### SSH连接超时

**检查清单**:
```bash
# 1. 确认弹性IP已绑定
aws ec2 describe-addresses --filters "Name=instance-id,Values=i-0bc273134f58f68b5"

# 2. 测试端口连通性
nc -vz 16.16.155.232 22

# 3. 查看实例状态
aws ec2 describe-instances --instance-ids i-0bc273134f58f68b5 \
  --query 'Reservations[0].Instances[0].State.Name'
```

### 网站无法访问

**检查步骤**:
1. 确认部署成功: `./deploy.sh` 无错误
2. 检查Nginx: `ssh -i daodecision.pem ubuntu@16.16.155.232 'sudo systemctl status nginx'`
3. 测试本地访问: `curl -I http://16.16.155.232`
4. 检查文件: `ssh -i daodecision.pem ubuntu@16.16.155.232 'ls -la /var/www/daodecision/html/'`

---

## 📞 快速链接

- **EC2实例**: https://console.aws.amazon.com/ec2/v2/home#Instances:instanceId=i-0bc273134f58f68b5
- **弹性IP管理**: https://console.aws.amazon.com/ec2/v2/home#Addresses:
- **安全组**: https://console.aws.amazon.com/ec2/v2/home#SecurityGroups:

---

## 📋 部署检查清单

- [ ] AWS安全组规则已配置（SSH/HTTP/HTTPS）
- [ ] SSH可以连接到 16.16.155.232
- [ ] 执行 `./deploy.sh` 部署成功
- [ ] 可以通过 http://16.16.155.232 访问网站
- [ ] DNS A记录已更新为 16.16.155.232
- [ ] DNS已生效（`dig daodecision.com` 返回正确IP）
- [ ] SSL证书已配置（HTTPS可访问）

---

**下一步**: 配置AWS安全组 → 测试SSH连接 → 运行 `./deploy.sh`

**预计总耗时**: 5-7分钟完成部署

**生成时间**: 2026-01-02
**状态**: ✅ 配置已更新，等待安全组配置
