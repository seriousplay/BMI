#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
讯飞API认证调试工具
用于逐步调试讯飞语音听写和TTS API的认证问题
"""

import asyncio
import base64
import hashlib
import hmac
import json
import time
import websockets
from datetime import datetime, timezone
from urllib.parse import urlencode


class XunfeiAuthDebugger:
    """讯飞API认证调试器"""
    
    def __init__(self):
        # 使用新申请的API凭证
        self.app_id = '827cd024'
        self.api_secret_raw = 'N2ZkNDM3ZWQ3OTgxOTk3YzM4MTdlN2Rj'
        # 测试两种API Secret格式
        self.api_secret_decoded = None
        self.api_secret_raw_value = self.api_secret_raw
        
        try:
            self.api_secret_decoded = base64.b64decode(self.api_secret_raw).decode('utf-8')
            print(f"🔑 API Secret解码后: {self.api_secret_decoded}")
        except:
            print(f"❌ API Secret解码失败")
            
        print(f"🔑 API Secret原始值: {self.api_secret_raw}")
        
        # 先尝试解码后的值
        self.api_secret = self.api_secret_decoded if self.api_secret_decoded else self.api_secret_raw
        self.api_key = '8dcdf80d9c4a26806e2bdef3e91b59e4'
        
        print(f"🔑 调试配置:")
        print(f"   APPID: {self.app_id}")
        print(f"   API Key: {self.api_key}")
        print(f"   API Secret: {self.api_secret}")
        
    def create_iat_auth_url(self, host='iat-api.xfyun.cn', uri='/v2/iat'):
        """创建语音听写认证URL"""
        print(f"\n🔐 创建语音听写认证URL:")
        print(f"   主机: {host}")
        print(f"   路径: {uri}")
        
        # 生成RFC1123格式的时间戳
        now = datetime.now(timezone.utc)
        date = now.strftime('%a, %d %b %Y %H:%M:%S GMT')
        print(f"   时间: {date}")
        
        # 拼接字符串
        signature_origin = f"host: {host}\ndate: {date}\nGET {uri} HTTP/1.1"
        print(f"   签名原文: {repr(signature_origin)}")
        
        # 进行hmac-sha256加密
        signature_sha = hmac.new(
            self.api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        
        signature_sha_base64 = base64.b64encode(signature_sha).decode(encoding='utf-8')
        print(f"   签名结果: {signature_sha_base64}")
        
        # 构建authorization
        authorization_origin = f'api_key="{self.api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha_base64}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')
        print(f"   认证头: {authorization}")
        
        # 将请求的鉴权参数组合为字典
        auth_params = {
            "authorization": authorization,
            "date": date,
            "host": host
        }
        
        # 拼接鉴权参数，生成url
        auth_url = f"wss://{host}{uri}?" + urlencode(auth_params)
        print(f"   认证URL: {auth_url}")
        return auth_url
    
    def create_tts_auth_url(self, host='cbm01.cn-huabei-1.xf-yun.com', uri='/v2/tts'):
        """创建TTS认证URL"""
        print(f"\n🔐 创建TTS认证URL:")
        print(f"   主机: {host}")
        print(f"   路径: {uri}")
        
        # 生成RFC1123格式的时间戳
        now = datetime.now(timezone.utc)
        date = now.strftime('%a, %d %b %Y %H:%M:%S GMT')
        print(f"   时间: {date}")
        
        # 拼接字符串
        signature_origin = f"host: {host}\ndate: {date}\nGET {uri} HTTP/1.1"
        print(f"   签名原文: {repr(signature_origin)}")
        
        # 进行hmac-sha256加密
        signature_sha = hmac.new(
            self.api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        
        signature_sha_base64 = base64.b64encode(signature_sha).decode(encoding='utf-8')
        print(f"   签名结果: {signature_sha_base64}")
        
        # 构建authorization
        authorization_origin = f'api_key="{self.api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha_base64}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')
        print(f"   认证头: {authorization}")
        
        # 将请求的鉴权参数组合为字典
        auth_params = {
            "authorization": authorization,
            "date": date,
            "host": host
        }
        
        # 拼接鉴权参数，生成url
        auth_url = f"wss://{host}{uri}?" + urlencode(auth_params)
        print(f"   认证URL: {auth_url}")
        return auth_url
        
    async def test_iat_connection(self):
        """测试语音听写WebSocket连接"""
        print(f"\n🎤 测试语音听写连接...")
        
        # 测试多个端点
        endpoints = [
            ('iat-api.xfyun.cn', '/v2/iat'),
            ('ws-api.xfyun.cn', '/v2/iat'),
        ]
        
        for host, uri in endpoints:
            try:
                print(f"\n📡 尝试连接: {host}{uri}")
                auth_url = self.create_iat_auth_url(host, uri)
                
                # 尝试连接
                async with websockets.connect(
                    auth_url,
                    ping_interval=None,
                    close_timeout=5
                ) as websocket:
                    print(f"✅ {host} 连接成功!")
                    
                    # 发送测试消息
                    test_data = {
                        "common": {"app_id": self.app_id},
                        "business": {
                            "language": "zh_cn",
                            "domain": "iat",
                            "accent": "mandarin"
                        },
                        "data": {
                            "status": 0,
                            "format": "audio/L16;rate=16000",
                            "encoding": "raw",
                            "audio": base64.b64encode(b'\x00' * 1024).decode()  # 测试音频数据
                        }
                    }
                    
                    await websocket.send(json.dumps(test_data))
                    
                    # 等待响应
                    response = await asyncio.wait_for(websocket.recv(), timeout=5)
                    response_data = json.loads(response)
                    print(f"📥 服务器响应: {response_data}")
                    
                    if response_data.get('code') == 0:
                        print(f"🎉 {host} 认证成功!")
                        return True
                    else:
                        print(f"❌ {host} 认证失败: {response_data}")
                        
            except websockets.exceptions.InvalidStatusCode as e:
                print(f"❌ {host} HTTP状态错误: {e.status_code}")
                if e.status_code == 401:
                    print("   认证失败，可能是API密钥问题")
                elif e.status_code == 403:
                    print("   权限不足，可能是账户问题")
            except Exception as e:
                print(f"❌ {host} 连接失败: {e}")
        
        return False
    
    async def test_tts_connection(self):
        """测试TTS WebSocket连接"""
        print(f"\n🔊 测试TTS连接...")
        
        # 测试多个端点，包括专用超拟人TTS端点
        endpoints = [
            ('cbm01.cn-huabei-1.xf-yun.com', '/v1/private/mcd9m97e6'),  # 专用超拟人端点
            ('cbm01.cn-huabei-1.xf-yun.com', '/v2/tts'),  # 标准TTS端点
            ('tts-api.xfyun.cn', '/v2/tts'),
        ]
        
        for host, uri in endpoints:
            try:
                print(f"\n📡 尝试连接: {host}{uri}")
                auth_url = self.create_tts_auth_url(host, uri)
                
                # 尝试连接
                async with websockets.connect(
                    auth_url,
                    ping_interval=None,
                    close_timeout=5
                ) as websocket:
                    print(f"✅ {host} 连接成功!")
                    
                    # 发送测试消息
                    test_data = {
                        "common": {"app_id": self.app_id},
                        "business": {
                            "aue": "raw",
                            "auf": "audio/L16;rate=16000",
                            "vcn": "x5_lingxiaowan_boy_flow",
                            "tte": "UTF8"
                        },
                        "data": {
                            "status": 2,
                            "text": base64.b64encode("测试".encode('utf-8')).decode()
                        }
                    }
                    
                    await websocket.send(json.dumps(test_data))
                    
                    # 等待响应
                    response = await asyncio.wait_for(websocket.recv(), timeout=5)
                    response_data = json.loads(response)
                    print(f"📥 服务器响应: {response_data}")
                    
                    if response_data.get('code') == 0:
                        print(f"🎉 {host} 认证成功!")
                        return True
                    else:
                        print(f"❌ {host} 认证失败: {response_data}")
                        
            except websockets.exceptions.InvalidStatusCode as e:
                print(f"❌ {host} HTTP状态错误: {e.status_code}")
                if e.status_code == 401:
                    print("   认证失败，可能是API密钥问题")
                elif e.status_code == 403:
                    print("   权限不足，可能是账户问题")
            except Exception as e:
                print(f"❌ {host} 连接失败: {e}")
        
        return False


async def main():
    """主调试函数"""
    print("🔧 讯飞API认证调试器")
    print("=" * 50)
    
    debugger = XunfeiAuthDebugger()
    
    print("\n🎯 开始调试...")
    
    # 测试语音听写
    iat_success = await debugger.test_iat_connection()
    
    # 测试TTS
    tts_success = await debugger.test_tts_connection()
    
    print(f"\n📊 调试结果:")
    print(f"   语音听写: {'✅ 成功' if iat_success else '❌ 失败'}")
    print(f"   TTS合成: {'✅ 成功' if tts_success else '❌ 失败'}")
    
    if not iat_success and not tts_success:
        print(f"\n💡 建议:")
        print(f"   1. 检查API密钥是否正确")
        print(f"   2. 确认账户是否有足够余额")
        print(f"   3. 验证服务是否已开通")
        print(f"   4. 检查API密钥权限设置")


if __name__ == "__main__":
    asyncio.run(main())