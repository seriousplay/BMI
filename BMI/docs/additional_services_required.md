# 北冥智学项目 - 额外服务配置清单

## 🎯 概述

除了已配置的通义千问和DeepSeek API，北冥智学项目还需要以下额外的服务配置才能完整运行。

## 📋 必需的额外配置

### 1. 🗄️ 数据库服务
- **PostgreSQL数据库**
  - 生产环境: 需要购买云数据库服务（如阿里云RDS、腾讯云CDB）
  - 配置: 主从复制、自动备份、读写分离
  - 预算: ¥500-2000/月（根据规模）

- **Redis缓存服务**  
  - 生产环境: 需要购买Redis云服务
  - 用途: 会话缓存、推荐结果缓存、API限流
  - 预算: ¥200-800/月

### 2. 📧 邮件服务配置
```env
# 邮件发送服务 (用于用户注册验证、密码重置)
SMTP_HOST=smtp.gmail.com  # 或使用阿里云邮件、腾讯企业邮箱
SMTP_PORT=587
SMTP_USER=noreply@beiming.ai  # 需要申请企业邮箱
SMTP_PASSWORD=your-email-password
SMTP_FROM_NAME=北冥智学
```

**推荐服务商:**
- 阿里云邮件服务: ¥0.5/千封
- 腾讯云邮件服务: ¥0.4/千封  
- SendGrid: $14.95/月（5万封）

### 3. 🔐 第三方登录配置 (可选)
```env
# 微信登录
WECHAT_APP_ID=your-wechat-app-id
WECHAT_APP_SECRET=your-wechat-app-secret

# QQ登录  
QQ_APP_ID=your-qq-app-id
QQ_APP_KEY=your-qq-app-key

# 微博登录
WEIBO_APP_KEY=your-weibo-app-key
WEIBO_APP_SECRET=your-weibo-app-secret
```

**申请地址:**
- 微信开放平台: https://open.weixin.qq.com/
- QQ互联: https://connect.qq.com/
- 微博开发平台: https://open.weibo.com/

### 4. 💳 支付服务配置
```env
# 支付宝支付
ALIPAY_APP_ID=your-alipay-app-id
ALIPAY_PRIVATE_KEY=your-alipay-private-key
ALIPAY_PUBLIC_KEY=alipay-public-key

# 微信支付
WECHAT_PAY_MCHID=your-merchant-id
WECHAT_PAY_PRIVATE_KEY=your-wechat-pay-private-key
WECHAT_PAY_CERTIFICATE=your-wechat-pay-certificate
```

### 5. 🌐 CDN和对象存储
```env
# 阿里云OSS (存储用户上传的文件、学习资料)
OSS_ACCESS_KEY_ID=your-oss-access-key
OSS_ACCESS_KEY_SECRET=your-oss-secret-key
OSS_BUCKET_NAME=beiming-storage
OSS_ENDPOINT=https://oss-cn-hangzhou.aliyuncs.com

# CDN加速 (加速静态资源访问)
CDN_DOMAIN=cdn.beiming.ai
```

**预算:** ¥100-500/月（根据使用量）

### 6. 📊 监控和日志服务
```env
# 应用性能监控 (APM)
SENTRY_DSN=your-sentry-dsn  # 错误监控
NEW_RELIC_LICENSE_KEY=your-newrelic-key  # 性能监控

# 日志服务
LOG_SERVICE_ENDPOINT=your-log-service-endpoint
LOG_SERVICE_PROJECT=beiming-logs
LOG_SERVICE_ACCESS_KEY=your-log-access-key
```

### 7. 🔍 搜索服务 (可选)
```env
# Elasticsearch (用于课程内容搜索)
ELASTICSEARCH_URL=https://your-elasticsearch-cluster.com
ELASTICSEARCH_USERNAME=elastic
ELASTICSEARCH_PASSWORD=your-es-password

# 或者使用阿里云OpenSearch
OPENSEARCH_ENDPOINT=your-opensearch-endpoint
OPENSEARCH_ACCESS_KEY=your-opensearch-key
```

### 8. 📱 推送服务
```env
# 极光推送 (消息推送)
JPUSH_APP_KEY=your-jpush-app-key
JPUSH_MASTER_SECRET=your-jpush-secret

# 或者使用阿里云推送
ALIYUN_PUSH_ACCESS_KEY=your-aliyun-push-key
ALIYUN_PUSH_SECRET_KEY=your-aliyun-push-secret
```

### 9. 🎬 音视频处理 (如果需要)
```env
# 阿里云视频点播服务
VIDEO_ACCESS_KEY_ID=your-video-access-key
VIDEO_ACCESS_KEY_SECRET=your-video-secret-key
VIDEO_REGION_ID=cn-shanghai
```

### 10. 🔒 SSL证书和域名
- **域名:** beiming.ai (主域名)
- **子域名:** api.beiming.ai, admin.beiming.ai
- **SSL证书:** Let's Encrypt免费证书或购买商业证书
- **预算:** 域名¥100/年，SSL证书¥500-2000/年

## 🚀 部署基础设施

### 云服务器配置
```bash
# 生产环境推荐配置
CPU: 4核
内存: 8GB
硬盘: 100GB SSD
带宽: 5Mbps
地区: 华东(上海)

# 预算: ¥300-800/月
```

### 负载均衡和高可用
- **负载均衡器 (ALB/CLB):** ¥50-200/月
- **CDN服务:** ¥100-500/月
- **备份存储:** ¥50-200/月

## 📝 申请优先级

### 高优先级 (立即需要)
1. ✅ 通义千问API (已配置)
2. ✅ DeepSeek API (已配置) 
3. 🔄 PostgreSQL云数据库
4. 🔄 Redis云缓存
5. 🔄 企业邮箱服务
6. 🔄 域名和SSL证书

### 中优先级 (MVP后期)
1. 对象存储OSS
2. 监控服务
3. 第三方登录
4. 推送服务

### 低优先级 (功能扩展时)
1. 支付服务
2. 搜索服务
3. 音视频处理
4. 高级监控

## 💰 预算估算

### MVP阶段月度费用
- 云服务器: ¥500
- 数据库+缓存: ¥800
- 对象存储+CDN: ¥300
- 邮件服务: ¥100
- 监控服务: ¥200
- **总计: ¥1,900/月**

### 年度一次性费用
- 域名: ¥100
- SSL证书: ¥500
- **总计: ¥600/年**

## 🔧 快速配置脚本

我将创建自动化脚本帮助配置这些服务，请告诉我您希望优先配置哪些服务。

## 📞 技术支持

如需协助申请和配置这些服务，可以联系：
- 阿里云技术支持
- 腾讯云技术支持  
- 或项目技术团队

---

*该文档会根据项目需求持续更新*