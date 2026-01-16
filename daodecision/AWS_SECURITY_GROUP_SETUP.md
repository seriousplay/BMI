# 🔐 AWS安全组配置指南

**实例ID**: i-0bc273134f58f68b5
**公网IP**: 13.62.102.231
**您的公网IP**: 120.245.23.171

---

## ⚠️ 当前问题

SSH连接到AWS服务器超时，原因是**安全组未配置入站规则**。

---

## 🎯 解决方案（5分钟完成）

### 方法一：通过AWS控制台配置（推荐）

#### 步骤1: 登录AWS控制台

访问: https://console.aws.amazon.com/ec2/

#### 步骤2: 找到您的实例

1. 点击左侧菜单 **"实例"**
2. 在搜索框输入实例ID: `i-0bc273134f58f68b5`
3. 点击实例名称进入详情页

#### 步骤3: 检查实例状态

确认 **实例状态** 显示为：✅ **正在运行 (running)**

如果显示"已停止"：
1. 选中实例（勾选框）
2. 点击顶部 **"实例状态"** → **"启动实例"**
3. 等待1-2分钟直到状态变为"正在运行"

#### 步骤4: 配置安全组

1. 在实例详情页，点击 **"安全"** 标签页
2. 在 **"安全组"** 部分，点击安全组名称（如 `sg-xxxxxxxxx`）
3. 点击 **"入站规则"** 标签
4. 点击 **"编辑入站规则"** 按钮

#### 步骤5: 添加入站规则

点击 **"添加规则"**，依次添加以下三条规则：

##### 规则1: SSH（必需）
```
类型:        SSH
协议:        TCP
端口范围:    22
源:          自定义 → 120.245.23.171/32
描述:        允许本地SSH访问
```

##### 规则2: HTTP（必需）
```
类型:        HTTP
协议:        TCP
端口范围:    80
源:          任何位置-IPv4 → 0.0.0.0/0
描述:        允许HTTP访问
```

##### 规则3: HTTPS（必需）
```
类型:        HTTPS
协议:        TCP
端口范围:    443
源:          任何位置-IPv4 → 0.0.0.0/0
描述:        允许HTTPS访问
```

#### 步骤6: 保存规则

1. 检查三条规则已正确添加
2. 点击右下角 **"保存规则"** 按钮
3. 等待5-10秒规则生效

---

### 方法二：通过AWS CLI配置（高级用户）

如果您已安装并配置AWS CLI：

```bash
# 获取安全组ID
SECURITY_GROUP_ID=$(aws ec2 describe-instances \
  --instance-ids i-0bc273134f58f68b5 \
  --query 'Reservations[0].Instances[0].SecurityGroups[0].GroupId' \
  --output text)

echo "安全组ID: $SECURITY_GROUP_ID"

# 添加SSH规则
aws ec2 authorize-security-group-ingress \
  --group-id $SECURITY_GROUP_ID \
  --protocol tcp \
  --port 22 \
  --cidr 120.245.23.171/32

# 添加HTTP规则
aws ec2 authorize-security-group-ingress \
  --group-id $SECURITY_GROUP_ID \
  --protocol tcp \
  --port 80 \
  --cidr 0.0.0.0/0

# 添加HTTPS规则
aws ec2 authorize-security-group-ingress \
  --group-id $SECURITY_GROUP_ID \
  --protocol tcp \
  --port 443 \
  --cidr 0.0.0.0/0

echo "✅ 安全组规则配置完成"
```

---

## ✅ 验证配置

### 1. 测试SSH连接

等待30秒后，在本地运行：

```bash
ssh -i daodecision.pem ubuntu@13.62.102.231
```

**期望结果**: 看到Ubuntu欢迎信息，成功登录服务器

**如果仍然超时**:
- 再等待30秒（规则传播需要时间）
- 检查实例是否正在运行
- 确认安全组规则已保存

### 2. 测试端口连通性

```bash
# macOS/Linux
nc -vz 13.62.102.231 22

# 期望输出:
# Connection to 13.62.102.231 port 22 [tcp/ssh] succeeded!
```

---

## 🚀 配置完成后的下一步

### 立即执行部署

```bash
cd /Users/heyiqing/LLM/daodecision
./deploy.sh
```

部署脚本会自动：
1. ✅ 构建生产版本
2. ✅ 测试SSH连接（现在应该成功）
3. ✅ 初始化服务器（安装Nginx等）
4. ✅ 上传并部署应用
5. ✅ 配置Nginx虚拟主机
6. ✅ 启动Web服务器

**预计耗时**: 3-5分钟

### 访问您的网站

部署完成后，立即可以通过以下地址访问：

- **HTTP (IP)**: http://13.62.102.231
- **HTTP (域名)**: http://daodecision.com（DNS生效后）

---

## 📋 常见问题

### Q1: 规则添加后仍然无法连接？

**A**: 等待30-60秒让规则生效，然后重试。

### Q2: 我的公网IP会变化怎么办？

**A**: 如果IP变化，需要：
1. 获取新IP: `curl ifconfig.me`
2. 更新安全组规则中的SSH源地址
3. 或者使用 `0.0.0.0/0` 允许所有IP（不推荐，安全性低）

### Q3: 如何查看当前的入站规则？

**A**:
```bash
aws ec2 describe-security-groups \
  --group-ids $(aws ec2 describe-instances \
    --instance-ids i-0bc273134f58f68b5 \
    --query 'Reservations[0].Instances[0].SecurityGroups[0].GroupId' \
    --output text) \
  --query 'SecurityGroups[0].IpPermissions'
```

### Q4: 误删了规则怎么办？

**A**: 按照本文档重新添加即可，不会影响实例运行。

---

## 🔒 安全建议

1. **限制SSH访问**: 只允许您的IP访问（已配置为 120.245.23.171/32）
2. **定期更新**: 如果IP变化，及时更新安全组规则
3. **使用密钥认证**: 禁用SSH密码登录（AWS默认已禁用）
4. **配置SSL**: 部署完成后立即配置HTTPS证书

---

## 📞 快速链接

- **EC2实例**: https://console.aws.amazon.com/ec2/v2/home#Instances:instanceId=i-0bc273134f58f68b5
- **安全组**: https://console.aws.amazon.com/ec2/v2/home#SecurityGroups:
- **AWS文档**: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-security-groups.html

---

**配置完成后，请运行**: `./deploy.sh`

**预计总耗时**: 配置安全组(2分钟) + 部署应用(3-5分钟) = **5-7分钟完成上线**
