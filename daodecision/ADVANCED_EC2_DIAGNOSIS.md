# 🔬 EC2深度诊断 - 安全组相同但无法连接

**情况**: 两个实例安全配置完全相同，但实例2无法SSH连接

---

## 🎯 可能的原因（安全组已排除）

### 1️⃣ 状态检查失败 ⭐⭐⭐⭐⭐

**最可能的原因**

#### 检查方法

AWS控制台 → EC2 → 实例 → i-0bc273134f58f68b5

**查看"状态检查"列**:

| 状态 | 含义 | 解决方案 |
|------|------|----------|
| ✅ 2/2 检查已通过 | 正常 | 继续下一项检查 |
| ⚠️ 1/2 检查已通过 | 实例检查失败 | 实例内部问题 |
| ❌ 0/2 检查已通过 | 系统检查失败 | AWS基础设施问题 |
| 🔄 正在初始化 | 实例刚启动 | 等待5分钟 |

#### 详细检查步骤

1. 点击实例ID → **"状态检查"** 标签
2. 查看详细信息:
   - **系统状态检查**: 验证AWS基础设施
   - **实例状态检查**: 验证OS和网络配置

#### 常见状态检查失败原因

##### A. 实例检查失败
```
原因:
- SSH服务未启动
- 防火墙配置错误
- 内核崩溃
- 磁盘空间不足
- 网络配置错误

解决:
1. 使用EC2 Instance Connect或Systems Manager登录
2. 检查SSH服务: sudo systemctl status ssh
3. 检查防火墙: sudo ufw status
4. 检查磁盘: df -h
5. 查看系统日志: sudo tail -100 /var/log/syslog
```

##### B. 系统检查失败
```
原因:
- 物理主机问题
- 网络连接丢失
- 硬件问题

解决:
1. 停止实例
2. 启动实例（可能会迁移到新主机）
3. 如果持续失败，联系AWS支持
```

---

### 2️⃣ 子网路由表配置 ⭐⭐⭐⭐

#### 检查方法

**步骤**:
1. 记录两个实例的子网ID
   - 实例1: subnet-xxxxx
   - 实例2: subnet-yyyyy

2. VPC控制台 → **"路由表"**

3. 找到两个子网的路由表:
   ```bash
   # 在路由表列表中，查看"关联"列
   # 或使用"子网关联"标签页
   ```

4. **对比路由规则**

#### 期望配置

两个实例的路由表应该包含:

```
目标              | 目标            | 状态
10.0.0.0/16      | local          | active  ← VPC内部
0.0.0.0/0        | igw-xxxxx      | active  ← 互联网网关（必需）
```

#### 常见问题

**问题1**: 实例2的子网没有互联网网关路由
```
❌ 缺少: 0.0.0.0/0 → igw-xxxxx

解决:
1. 点击路由表ID
2. 路由 → 编辑路由 → 添加路由
3. 目标: 0.0.0.0/0
4. 目标: 选择互联网网关 igw-xxxxx
5. 保存更改
```

**问题2**: 实例2的子网使用了NAT网关
```
⚠️ 0.0.0.0/0 → nat-xxxxx (NAT网关)

说明: NAT网关只允许出站连接，不允许入站SSH
解决: 将路由改为互联网网关，或将实例移到公有子网
```

**问题3**: 实例2在私有子网
```
❌ 完全没有 0.0.0.0/0 路由

说明: 这是私有子网，无法从互联网访问
解决:
- 方案A: 使用堡垒机(Bastion)通过实例1跳转
- 方案B: 将实例移到公有子网
- 方案C: 使用AWS Systems Manager Session Manager
```

---

### 3️⃣ 网络ACL配置 ⭐⭐⭐

#### 检查方法

VPC控制台 → **"网络ACL"**

#### 对比两个子网的NACL

1. 找到与实例1子网关联的NACL
2. 找到与实例2子网关联的NACL
3. 对比入站和出站规则

#### 期望配置（默认NACL）

**入站规则**:
```
规则号 | 类型      | 协议 | 端口范围  | 源          | 允许/拒绝
100   | 所有流量   | 全部 | 全部      | 0.0.0.0/0   | 允许
*     | 所有流量   | 全部 | 全部      | 0.0.0.0/0   | 拒绝
```

**出站规则**:
```
规则号 | 类型      | 协议 | 端口范围  | 目标        | 允许/拒绝
100   | 所有流量   | 全部 | 全部      | 0.0.0.0/0   | 允许
*     | 所有流量   | 全部 | 全部      | 0.0.0.0/0   | 拒绝
```

#### 常见问题

**自定义NACL阻止SSH**:
```
❌ 入站规则缺少端口22的允许规则
❌ 出站规则缺少临时端口(1024-65535)的允许规则

解决:
1. 编辑入站规则
2. 添加规则:
   规则号: 90
   类型: SSH (22)
   协议: TCP (6)
   端口范围: 22
   源: 0.0.0.0/0
   允许/拒绝: 允许

3. 编辑出站规则
4. 添加规则:
   规则号: 90
   类型: 自定义TCP
   协议: TCP (6)
   端口范围: 1024-65535
   目标: 0.0.0.0/0
   允许/拒绝: 允许
```

---

### 4️⃣ 弹性IP绑定问题 ⭐⭐⭐

#### 检查方法

EC2控制台 → **"弹性IP"** → 地址

#### 验证绑定

查找 16.16.155.232，检查:

| 检查项 | 正确状态 | 错误状态 |
|--------|----------|----------|
| 关联的实例ID | i-0bc273134f58f68b5 | 无关联或其他实例 |
| 私有IP地址 | 与实例私有IP一致 | 不一致 |
| 网络接口ID | 与实例主网络接口一致 | 不一致 |

#### 常见问题

**弹性IP未正确绑定**:
```
❌ 弹性IP显示"未关联"

解决:
1. 选中弹性IP: 16.16.155.232
2. 操作 → 关联弹性IP地址
3. 实例: 选择 i-0bc273134f58f68b5
4. 私有IP地址: 选择实例的主私有IP
5. 关联
```

**弹性IP绑定到错误的网络接口**:
```
❌ 绑定到次要网络接口

解决:
1. 取消关联当前绑定
2. 重新关联到主网络接口（eth0）
```

---

### 5️⃣ 实例级别的网络配置 ⭐⭐

#### 使用替代方式登录

由于SSH不可用，使用以下方法登录实例2：

##### 方法A: EC2 Instance Connect（推荐）

**前提**: AMI支持EC2 Instance Connect（Ubuntu 20.04+）

1. AWS控制台 → EC2 → 实例 → i-0bc273134f58f68b5
2. 点击 **"连接"** 按钮
3. 选择 **"EC2 Instance Connect"** 标签
4. 用户名: `ubuntu`
5. 点击 **"连接"**

**如果连接成功**，运行以下诊断命令:

```bash
# 检查SSH服务
sudo systemctl status ssh
sudo systemctl status sshd

# 检查SSH配置
sudo cat /etc/ssh/sshd_config | grep -E "^Port|^PermitRootLogin|^PubkeyAuthentication|^PasswordAuthentication"

# 检查防火墙
sudo ufw status verbose
sudo iptables -L -n -v

# 检查网络接口
ip addr show
ip route show

# 检查监听端口
sudo netstat -tlnp | grep :22
sudo ss -tlnp | grep :22

# 检查系统日志
sudo tail -50 /var/log/auth.log
sudo tail -50 /var/log/syslog | grep ssh
```

##### 方法B: AWS Systems Manager Session Manager

**前提**: 实例有IAM角色且安装了SSM Agent

1. AWS控制台 → Systems Manager → Session Manager
2. 点击 **"开始会话"**
3. 选择实例 i-0bc273134f58f68b5
4. 点击 **"开始会话"**

**如果连接成功**，运行上述诊断命令。

##### 方法C: 通过实例1跳转（Bastion）

**如果实例1和实例2在同一VPC**:

```bash
# 在本地
# 1. 将实例2的密钥复制到实例1
scp -i 实例1密钥.pem /Users/heyiqing/LLM/daodecision/daodecision.pem ubuntu@实例1IP:~/

# 2. SSH到实例1
ssh -i 实例1密钥.pem ubuntu@实例1IP

# 3. 从实例1 SSH到实例2（使用私有IP）
chmod 400 ~/daodecision.pem
ssh -i ~/daodecision.pem ubuntu@实例2私有IP
```

---

### 6️⃣ 源IP被阻止 ⭐⭐

#### 检查您的公网IP

```bash
curl ifconfig.me
# 当前显示: 120.245.23.171
```

#### 可能的问题

**您的IP地址变化了**:
```
原因: ISP动态分配IP，重启路由器后IP变化

解决:
1. 获取当前IP: curl ifconfig.me
2. 更新安全组规则，将源改为新IP
3. 或临时使用 0.0.0.0/0（不安全）
```

**多层NAT**:
```
原因: 您在公司/学校网络，实际出口IP与ifconfig.me不同

解决:
1. 在安全组源中添加您的整个IP段
2. 或使用VPN连接
3. 或临时使用 0.0.0.0/0
```

---

### 7️⃣ SSH密钥对问题 ⭐

#### 验证密钥匹配

**检查实例使用的密钥对名称**:
```
EC2 → 实例 → i-0bc273134f58f68b5 → 详细信息 → 密钥对名称
```

**确认本地密钥文件**:
```bash
ls -la /Users/heyiqing/LLM/daodecision/daodecision.pem
# 权限应该是: -r--------
```

#### 常见问题

**密钥对不匹配**:
```
❌ 实例创建时使用的密钥对与本地密钥文件不对应

解决:
- 方案A: 找到正确的密钥文件
- 方案B: 通过Instance Connect登录，添加新的公钥到 ~/.ssh/authorized_keys
- 方案C: 创建AMI，用正确的密钥对启动新实例
```

**密钥权限错误**（不太可能，因为会有明确错误提示）:
```bash
chmod 400 /Users/heyiqing/LLM/daodecision/daodecision.pem
```

---

### 8️⃣ 用户名错误 ⭐

#### 不同AMI的默认用户名

| AMI类型 | 用户名 |
|---------|--------|
| Ubuntu | ubuntu |
| Amazon Linux 2 | ec2-user |
| Amazon Linux 2023 | ec2-user |
| CentOS | centos |
| Debian | admin |
| RHEL | ec2-user |
| SUSE | ec2-user |

#### 测试不同用户名

```bash
# Ubuntu（最常见）
ssh -i daodecision.pem ubuntu@16.16.155.232

# Amazon Linux
ssh -i daodecision.pem ec2-user@16.16.155.232

# CentOS
ssh -i daodecision.pem centos@16.16.155.232

# Debian
ssh -i daodecision.pem admin@16.16.155.232
```

---

### 9️⃣ MTU/网络性能问题 ⭐

#### 症状

```
- 连接建立非常慢
- 连接超时
- 部分数据包丢失
```

#### 测试网络连通性

```bash
# 测试ICMP（如果安全组允许）
ping -c 4 16.16.155.232

# 测试TCP连接
telnet 16.16.155.232 22

# 使用nc
nc -vz 16.16.155.232 22

# 详细连接测试
ssh -vvv -i daodecision.pem ubuntu@16.16.155.232
```

#### 查看详细SSH调试输出

最后一个命令会显示详细的连接过程，关注:
```
debug1: Connecting to 16.16.155.232 [16.16.155.232] port 22.
debug1: Connection established.
debug1: key_load_public: No such file or directory
debug1: identity file ... type -1
debug1: Remote protocol version 2.0, remote software version OpenSSH_...
```

**如果卡在某一步**，说明那一步有问题。

---

## 🔧 综合诊断脚本

创建并运行以下脚本:

```bash
#!/bin/bash

cat > /tmp/deep_diagnosis.sh << 'SCRIPT'
#!/bin/bash

echo "=== EC2深度诊断 ==="
echo "实例2: i-0bc273134f58f68b5"
echo "弹性IP: 16.16.155.232"
echo ""

# 1. 检查本地网络
echo "1️⃣  本地网络检查"
echo "-----------------------------------"
MY_IP=$(curl -s --max-time 5 ifconfig.me)
echo "您的公网IP: $MY_IP"
echo ""

# 2. 测试ICMP（可能被阻止）
echo "2️⃣  ICMP测试（可能超时）"
echo "-----------------------------------"
ping -c 2 -W 3 16.16.155.232 2>&1 | head -10
echo ""

# 3. 测试TCP 22端口
echo "3️⃣  TCP端口22测试"
echo "-----------------------------------"
nc -vz -w 5 16.16.155.232 22 2>&1 || echo "端口22不可达"
echo ""

# 4. 尝试不同用户名
echo "4️⃣  尝试不同SSH用户名"
echo "-----------------------------------"

for USER in ubuntu ec2-user centos admin; do
    echo "尝试用户: $USER"
    timeout 5 ssh -i /Users/heyiqing/LLM/daodecision/daodecision.pem \
        -o ConnectTimeout=5 \
        -o StrictHostKeyChecking=no \
        -o BatchMode=yes \
        $USER@16.16.155.232 "echo OK" 2>&1 | grep -E "OK|Permission denied|Connection|timeout"
    echo ""
done

# 5. 详细SSH调试（ubuntu用户）
echo "5️⃣  SSH详细调试输出（前20行）"
echo "-----------------------------------"
timeout 10 ssh -vvv -i /Users/heyiqing/LLM/daodecision/daodecision.pem \
    -o ConnectTimeout=10 \
    -o StrictHostKeyChecking=no \
    ubuntu@16.16.155.232 2>&1 | head -20
echo ""

echo "=== 诊断完成 ==="
echo ""
echo "📌 下一步建议:"
echo "1. 如果TCP端口22不可达 → 检查安全组/NACL/路由表"
echo "2. 如果端口可达但SSH失败 → 使用EC2 Instance Connect登录检查"
echo "3. 如果所有用户都失败 → 检查实例状态检查"
echo "4. 查看详细SSH调试输出中的错误信息"
SCRIPT

chmod +x /tmp/deep_diagnosis.sh
/tmp/deep_diagnosis.sh
```

---

## 🎯 最可能的原因（安全组已排除）

### 按概率排序:

1. **实例状态检查失败** (40%)
   - SSH服务未启动
   - 系统配置问题
   - 检查: 实例详情 → 状态检查

2. **子网路由表缺少IGW** (30%)
   - 实例2在私有子网
   - 或路由表配置错误
   - 检查: VPC → 路由表

3. **网络ACL阻止** (15%)
   - 自定义NACL限制SSH
   - 检查: VPC → 网络ACL

4. **弹性IP绑定问题** (10%)
   - 未正确绑定到实例
   - 检查: EC2 → 弹性IP

5. **其他** (5%)
   - 密钥对、用户名、MTU等

---

## ✅ 行动计划

### 第1步: 检查状态检查

EC2 → i-0bc273134f58f68b5 → 状态检查

- **如果失败**: 使用Instance Connect登录诊断
- **如果通过**: 继续下一步

### 第2步: 对比路由表

VPC → 路由表 → 查看两个实例子网的路由

- **如果缺少IGW**: 添加 `0.0.0.0/0 → igw-xxxxx`
- **如果有NAT**: 改为IGW或移到公有子网

### 第3步: 检查NACL

VPC → 网络ACL → 对比两个子网

- **如果阻止SSH**: 添加允许规则

### 第4步: 使用Instance Connect

EC2 → 连接 → EC2 Instance Connect

- 登录后运行诊断命令
- 检查SSH服务和配置

### 第5步: 运行综合诊断脚本

```bash
bash /tmp/deep_diagnosis.sh
```

查看输出，根据结果采取行动

---

**生成时间**: 2026-01-02
**下一步**: 按照行动计划逐步排查
