#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试使用原始API Secret（不解码）进行讯飞认证
"""

import asyncio
import websockets
import json
import base64
import hashlib
import hmac
from datetime import datetime, timezone
from urllib.parse import urlencode

async def test_raw_api_secret():
    """测试使用原始API Secret连接"""
    # API配置
    app_id = '827cd024'
    api_key = '8dcdf80d9c4a26806e2bdef3e91b59e4'
    api_secret_raw = 'N2ZkNDM3ZWQ3OTgxOTk3YzM4MTdlN2Rj'  # 使用原始值，不解码
    
    print(f"🔑 测试原始API Secret: {api_secret_raw}")
    
    # 测试端点
    host = 'iat-api.xfyun.cn'
    uri = '/v2/iat'
    
    # 生成时间戳
    now = datetime.now(timezone.utc)
    date = now.strftime('%a, %d %b %Y %H:%M:%S GMT')
    
    # 创建签名
    signature_origin = f"host: {host}\ndate: {date}\nGET {uri} HTTP/1.1"
    print(f"📝 签名原文: {repr(signature_origin)}")
    
    # HMAC-SHA256签名
    signature_sha = hmac.new(
        api_secret_raw.encode('utf-8'),  # 直接使用原始值
        signature_origin.encode('utf-8'),
        digestmod=hashlib.sha256
    ).digest()
    
    signature_sha_base64 = base64.b64encode(signature_sha).decode(encoding='utf-8')
    print(f"🔐 签名结果: {signature_sha_base64}")
    
    # 构建authorization
    authorization_origin = f'api_key="{api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha_base64}"'
    authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')
    
    # 认证参数
    auth_params = {
        "authorization": authorization,
        "date": date,
        "host": host
    }
    
    # 完整URL
    auth_url = f"wss://{host}{uri}?" + urlencode(auth_params)
    print(f"🌐 认证URL: {auth_url[:100]}...")
    
    try:
        print(f"\n📡 尝试连接...")
        async with websockets.connect(auth_url, ping_interval=None, close_timeout=10) as websocket:
            print("✅ WebSocket连接建立成功!")
            
            # 发送测试消息
            test_data = {
                "common": {"app_id": app_id},
                "business": {
                    "language": "zh_cn",
                    "domain": "iat",
                    "accent": "mandarin"
                },
                "data": {
                    "status": 0,
                    "format": "audio/L16;rate=16000",
                    "encoding": "raw",
                    "audio": base64.b64encode(b'\x00' * 1024).decode()
                }
            }
            
            print(f"📤 发送测试数据...")
            await websocket.send(json.dumps(test_data))
            
            print(f"👂 等待服务器响应...")
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=10)
                response_data = json.loads(response)
                
                print(f"📥 服务器响应: {response_data}")
                
                if response_data.get('code') == 0:
                    print("🎉 API认证和通信成功!")
                    return True
                else:
                    print(f"❌ API响应错误: 错误码={response_data.get('code')}, 消息={response_data.get('message', '未知错误')}")
                    return False
            except asyncio.TimeoutError:
                print("⏰ 等待服务器响应超时")
                return False
            except json.JSONDecodeError as e:
                print(f"❌ JSON解析失败: {e}")
                return False
                
    except websockets.exceptions.ConnectionClosed as e:
        print(f"❌ WebSocket连接关闭: {e}")
        return False
    except websockets.exceptions.InvalidStatusCode as e:
        print(f"❌ HTTP状态错误: {e.status_code}")
        return False
    except Exception as e:
        print(f"❌ 连接失败: {type(e).__name__}: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_raw_api_secret())