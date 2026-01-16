#!/bin/bash

# DNS验证和SSL配置脚本
# 自动检查DNS是否生效，生效后提示配置SSL

echo "=== 天道决策 - DNS验证和SSL配置 ==="
echo ""

TARGET_IP="13.61.60.178"
DOMAIN="daodecision.com"
WWW_DOMAIN="www.daodecision.com"

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}目标配置:${NC}"
echo "  域名: $DOMAIN"
echo "  WWW域名: $WWW_DOMAIN"
echo "  目标IP: $TARGET_IP"
echo ""

# 1. 检查主域名DNS
echo -e "${BLUE}[1/4] 检查主域名DNS解析${NC}"
echo "-----------------------------------"
MAIN_IP=$(dig +short $DOMAIN | tail -1)

if [ -z "$MAIN_IP" ]; then
    echo -e "${RED}❌ 主域名未解析${NC}"
    echo "请在域名提供商添加A记录:"
    echo "  类型: A"
    echo "  主机: @"
    echo "  值: $TARGET_IP"
    MAIN_OK=0
else
    if [ "$MAIN_IP" = "$TARGET_IP" ]; then
        echo -e "${GREEN}✅ $DOMAIN → $MAIN_IP (正确)${NC}"
        MAIN_OK=1
    else
        echo -e "${RED}❌ $DOMAIN → $MAIN_IP (错误，应为 $TARGET_IP)${NC}"
        MAIN_OK=0
    fi
fi
echo ""

# 2. 检查WWW域名DNS
echo -e "${BLUE}[2/4] 检查WWW子域名DNS解析${NC}"
echo "-----------------------------------"
WWW_IP=$(dig +short $WWW_DOMAIN | tail -1)

if [ -z "$WWW_IP" ]; then
    echo -e "${RED}❌ WWW子域名未解析${NC}"
    echo "请在域名提供商添加A记录:"
    echo "  类型: A"
    echo "  主机: www"
    echo "  值: $TARGET_IP"
    WWW_OK=0
else
    if [ "$WWW_IP" = "$TARGET_IP" ]; then
        echo -e "${GREEN}✅ $WWW_DOMAIN → $WWW_IP (正确)${NC}"
        WWW_OK=1
    else
        echo -e "${RED}❌ $WWW_DOMAIN → $WWW_IP (错误，应为 $TARGET_IP)${NC}"
        WWW_OK=0
    fi
fi
echo ""

# 3. 测试HTTP访问
echo -e "${BLUE}[3/4] 测试HTTP访问${NC}"
echo "-----------------------------------"

if [ $MAIN_OK -eq 1 ]; then
    HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" --max-time 5 http://$DOMAIN 2>/dev/null)
    if [ "$HTTP_STATUS" = "200" ]; then
        echo -e "${GREEN}✅ http://$DOMAIN (HTTP $HTTP_STATUS)${NC}"
        HTTP_OK=1
    else
        echo -e "${YELLOW}⚠️  http://$DOMAIN (HTTP $HTTP_STATUS)${NC}"
        HTTP_OK=0
    fi
else
    echo -e "${YELLOW}⏸️  跳过 (DNS未解析)${NC}"
    HTTP_OK=0
fi
echo ""

# 4. 总结和建议
echo -e "${BLUE}[4/4] 配置状态总结${NC}"
echo "-----------------------------------"

if [ $MAIN_OK -eq 1 ] && [ $WWW_OK -eq 1 ]; then
    echo -e "${GREEN}🎉 DNS配置完成！${NC}"
    echo ""
    echo -e "${GREEN}✅ 主域名解析正确${NC}"
    echo -e "${GREEN}✅ WWW子域名解析正确${NC}"
    echo ""
    echo -e "${BLUE}📋 下一步: 配置SSL证书${NC}"
    echo "-----------------------------------"
    echo ""
    echo "运行以下命令配置HTTPS:"
    echo ""
    echo -e "${YELLOW}ssh -i ~/.ssh/heyiqing.pem ubuntu@$TARGET_IP \\${NC}"
    echo -e "${YELLOW}  'sudo certbot --nginx -d $DOMAIN -d $WWW_DOMAIN'${NC}"
    echo ""
    echo "或者复制执行:"
    echo ""
    cat > /tmp/setup_ssl.sh << 'EOF'
#!/bin/bash
ssh -i ~/.ssh/heyiqing.pem ubuntu@13.61.60.178 'sudo certbot --nginx -d daodecision.com -d www.daodecision.com'
EOF
    chmod +x /tmp/setup_ssl.sh
    echo -e "${GREEN}  /tmp/setup_ssl.sh${NC}"
    echo ""
    echo "Certbot将询问:"
    echo "  1. 邮箱地址 (用于证书过期提醒)"
    echo "  2. 同意服务条款: Y"
    echo "  3. 是否重定向HTTP到HTTPS: 2 (推荐)"
    echo ""
    echo "配置完成后，访问: https://$DOMAIN"

elif [ $MAIN_OK -eq 1 ] || [ $WWW_OK -eq 1 ]; then
    echo -e "${YELLOW}⚠️  DNS部分配置${NC}"
    echo ""
    if [ $MAIN_OK -eq 0 ]; then
        echo -e "${RED}❌ 主域名需要配置${NC}"
        echo "   添加A记录: @ → $TARGET_IP"
    fi
    if [ $WWW_OK -eq 0 ]; then
        echo -e "${RED}❌ WWW子域名需要配置${NC}"
        echo "   添加A记录: www → $TARGET_IP"
    fi
    echo ""
    echo "配置完成后，等待5-30分钟重新运行此脚本。"

else
    echo -e "${RED}❌ DNS未配置${NC}"
    echo ""
    echo "请在域名提供商添加以下A记录:"
    echo ""
    echo "  记录1:"
    echo "    类型: A"
    echo "    主机: @ (或留空)"
    echo "    值: $TARGET_IP"
    echo "    TTL: 600"
    echo ""
    echo "  记录2:"
    echo "    类型: A"
    echo "    主机: www"
    echo "    值: $TARGET_IP"
    echo "    TTL: 600"
    echo ""
    echo "配置后等待5-30分钟，然后重新运行此脚本："
    echo "  ./check_dns_and_setup_ssl.sh"
fi

echo ""
echo "=== 检查完成 ==="
echo ""

# 提供快速访问链接
if [ $MAIN_OK -eq 1 ] || [ $WWW_OK -eq 1 ]; then
    echo -e "${BLUE}🌐 当前可访问地址:${NC}"
    [ $MAIN_OK -eq 1 ] && echo "  http://$DOMAIN"
    [ $WWW_OK -eq 1 ] && echo "  http://$WWW_DOMAIN"
    echo "  http://$TARGET_IP (始终可用)"
fi
