# SSH 连接故障排查指南

## ❌ 遇到的问题

```
ubuntu@13.62.102.231: Permission denied (publickey)
```

## 🔍 问题原因

SSH公钥认证失败，可能的原因：
1. 本地SSH密钥未正确配置
2. AWS服务器的 `~/.ssh/authorized_keys` 中没有正确的公钥
3. 用户名可能不正确
4. AWS安全组未开放22端口

## ✅ 解决方案

### 方案一：检查本地SSH密钥

#### 1. 检查是否有SSH密钥
```bash
ls -la ~/.ssh/
```

#### 2. 如果没有密钥，生成新的
```bash
ssh-keygen -t ed25519 -C "your_email@example.com"
# 或者使用 RSA（更兼容）
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"
```

#### 3. 查看公钥内容
```bash
cat ~/.ssh/id_ed25519.pub
# 或
cat ~/.ssh/id_rsa.pub
```

#### 4. 复制公钥内容（从 `ssh-` 开始到结尾）

---

### 方案二：使用AWS EC2密钥对

#### 1. 在AWS控制台创建/获取密钥对
1. 登录AWS控制台
2. 进入 EC2 -> 密钥对（Key Pairs）
3. 创建新密钥对或使用现有密钥对
4. 下载 `.pem` 文件（例如：my-key-pair.pem）

#### 2. 修改密钥文件权限
```bash
chmod 400 /path/to/your-key-pair.pem
```

#### 3. 使用密钥对连接
```bash
ssh -i /path/to/your-key-pair.pem ubuntu@13.62.102.231
```

#### 4. 使用SCP上传文件
```bash
scp -i /path/to/your-key-pair.pem -r dist ubuntu@13.62.102.231:/home/ubuntu/
```

---

### 方案三：检查AWS安全组配置

#### 1. 在AWS控制台检查安全组
1. 进入 EC2 -> 安全组
2. 找到实例 `i-0bc273134f58f68b5` 的安全组
3. 检查入站规则

#### 2. 确保开放22端口
- 类型：SSH
- 协议：TCP
- 端口：22
- 源：0.0.0.0/0（或您的IP地址）

---

### 方案四：确认正确的用户名

AWS AMI 的默认用户名：
- **Ubuntu/Debian**：`ubuntu`
- **Amazon Linux 2/2023**：`ec2-user`
- **CentOS/RHEL**：`centos` 或 `ec2-user`
- **Fedora**：`fedora` 或 `ec2-user`

尝试不同的用户名：
```bash
ssh -i /path/to/your-key-pair.pem ec2-user@13.62.102.231
ssh -i /path/to/your-key-pair.pem ubuntu@13.62.102.231
ssh -i /path/to/your-key-pair.pem centos@13.62.102.231
```

---

### 方案五：使用EC2 Instance Connect（AWS网页终端）

#### 1. 在AWS控制台打开网页终端
1. 进入 EC2 -> 实例
2. 选择实例 `i-0bc273134f58f68b5`
3. 点击 "连接" (Connect)
4. 选择 "EC2 Instance Connect"
5. 点击 "连接"

#### 2. 在网页终端中添加SSH公钥
```bash
# 1. 编辑 authorized_keys 文件
nano ~/.ssh/authorized_keys

# 2. 粘贴您的公钥内容（从本地复制）
# ssh-ed25519 AAAA... your_email@example.com

# 3. 保存并退出 (Ctrl+X, Y, Enter)

# 4. 设置正确的权限
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys

# 5. 确保文件所有者正确
chown -R ubuntu:ubuntu ~/.ssh
```

---

## 🔧 调试SSH连接

### 详细模式连接
```bash
ssh -v -i /path/to/your-key-pair.pem ubuntu@13.62.102.231
```

查看输出中的关键信息：
- `debug1: Offering public key` - 是否尝试了正确的密钥
- `debug1: Authentications that can continue` - 服务器接受哪些认证方式
- `debug1: Next authentication method` - 为什么被拒绝

### 检查密钥格式
确保公钥是单行格式：
```
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIBgq/examplekey your_email@example.com
```

不是多行格式：
```
-----BEGIN PUBLIC KEY-----
AAAAC3NzaC1lZDI1NTE5AAAAIBgq/examplekey
-----END PUBLIC KEY-----
```

---

## 📝 替代部署方案

如果SSH仍然无法连接，可以使用以下方法：

### 方法一：使用AWS S3中转
```bash
# 1. 本地打包
cd dist
tar -czf ../dist.tar.gz .
cd ..

# 2. 上传到S3（需要配置AWS CLI）
aws s3 cp dist.tar.gz s3://your-bucket/dist.tar.gz

# 3. 在服务器上下载
ssh -i your-key.pem ubuntu@13.62.102.231
aws s3 cp s3://your-bucket/dist.tar.gz ~/
tar -xzf dist.tar.gz -C ~/daodecision
```

### 方法二：使用Git部署
```bash
# 1. 推送到GitHub
git add .
git commit -m "Deploy"
git push origin main

# 2. 在服务器上拉取
ssh -i your-key.pem ubuntu@13.62.102.231
cd ~
git clone https://github.com/seriousplay/BMI.git daodecision
cd daodecision
npm install
npm run build
pm2 start ecosystem.config.js
```

### 方法三：创建GitHub Actions自动部署
创建 `.github/workflows/deploy.yml`：

```yaml
name: Deploy to AWS

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Build
        run: |
          npm install
          npm run build
          
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v1
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ap-southeast-1
          
      - name: Upload to S3
        run: |
          aws s3 sync dist/ s3://your-bucket/
          
      - name: Deploy to EC2
        run: |
          # 通过AWS Systems Manager执行命令
          aws ssm send-command \
            --instance-ids "i-0bc273134f58f68b5" \
            --document-name "AWS-RunShellScript" \
            --parameters 'commands=["cd ~/daodecision && aws s3 sync s3://your-bucket/ dist/ && pm2 restart daodecision"]'
```

---

## 📞 获取帮助

如果以上方案都无法解决问题：

1. **检查AWS文档**：
   - https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-key-pairs.html

2. **联系AWS支持**：
   - 通过AWS控制台提交支持案例

3. **检查实例状态**：
   - 确保实例状态为 "running"
   - 检查实例的公共DNS名称是否正确

---

## ✨ 快速检查清单

- [ ] 确认实例正在运行
- [ ] 确认安全组开放22端口
- [ ] 确认使用正确的用户名（ubuntu/ec2-user等）
- [ ] 确认使用正确的.pem文件
- [ ] 确认.pem文件权限为400
- [ ] 尝试使用EC2 Instance Connect网页终端
- [ ] 尝试不同的SSH连接方式

---

**最简单的解决方案**：使用AWS控制台的EC2 Instance Connect网页终端，直接在浏览器中操作服务器！🎉
