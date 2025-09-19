#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试标准在线语音合成API
"""

import asyncio
import websockets
import json
import base64
import hashlib
import hmac
from datetime import datetime, timezone
from urllib.parse import urlencode

async def test_standard_tts():
    """测试标准在线语音合成API"""
    # API配置
    app_id = '827cd024'
    api_key = '8dcdf80d9c4a26806e2bdef3e91b59e4'
    api_secret = 'N2ZkNDM3ZWQ3OTgxOTk3YzM4MTdlN2Rj'  # 使用原始值
    
    host = 'tts-api.xfyun.cn'
    uri = '/v2/tts'
    
    print(f"🔊 测试标准在线语音合成")
    print(f"   端点: {host}{uri}")
    print(f"   音色: 讯飞小露 (x2_xiaolu)")
    
    # 生成时间戳
    now = datetime.now(timezone.utc)
    date = now.strftime('%a, %d %b %Y %H:%M:%S GMT')
    
    # 创建签名
    signature_origin = f"host: {host}\ndate: {date}\nGET {uri} HTTP/1.1"
    print(f"📝 签名原文: {repr(signature_origin)}")
    
    # HMAC-SHA256签名
    signature_sha = hmac.new(
        api_secret.encode('utf-8'),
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
            print("✅ TTS WebSocket连接建立成功!")
            
            # 发送TTS合成请求
            test_text = "你好，我是讯飞小露，很高兴为您服务。"
            request_data = {
                "common": {
                    "app_id": app_id
                },
                "business": {
                    "aue": "raw",           # 音频编码格式
                    "auf": "audio/L16;rate=16000",  # 音频文件格式
                    "vcn": "x2_xiaolu",     # 讯飞小露音色
                    "speed": 50,            # 语速 (0-100)
                    "volume": 50,           # 音量 (0-100)
                    "pitch": 50,            # 音调 (0-100)
                    "bgs": 0,               # 背景音
                    "tte": "UTF8"           # 文本编码格式
                },
                "data": {
                    "status": 2,            # 数据状态 (2表示一次性传输)
                    "text": base64.b64encode(test_text.encode('utf-8')).decode()
                }
            }
            
            print(f"📤 发送TTS合成请求...")
            print(f"   文本: {test_text}")
            await websocket.send(json.dumps(request_data))
            
            print(f"👂 等待TTS响应...")
            audio_data = bytearray()
            
            try:
                while True:
                    response = await asyncio.wait_for(websocket.recv(), timeout=10)
                    response_data = json.loads(response)
                    
                    print(f"📥 收到TTS响应: {response_data}")
                    
                    code = response_data.get("code", -1)
                    if code == 0:
                        # 获取音频数据
                        data = response_data.get("data", {})
                        audio_b64 = data.get("audio")
                        status = data.get("status", 0)
                        
                        if audio_b64:
                            audio_chunk = base64.b64decode(audio_b64)
                            audio_data.extend(audio_chunk)
                            print(f"📥 接收音频块，大小: {len(audio_chunk)} bytes")
                        
                        if status == 2:
                            print(f"🎉 TTS合成完成，总音频大小: {len(audio_data)} bytes")
                            break
                    else:
                        error_msg = response_data.get("message", f"错误代码: {code}")
                        print(f"❌ TTS合成错误: {error_msg}")
                        break
                        
            except asyncio.TimeoutError:
                print("⏰ 等待TTS响应超时")
                return False
                
            if len(audio_data) > 0:
                print("🎉 TTS测试成功!")
                return True
            else:
                print("❌ 未获取到音频数据")
                return False
                
    except Exception as e:
        print(f"❌ TTS连接失败: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_standard_tts())
    print(f"\n📊 测试结果: {'✅ 成功' if success else '❌ 失败'}")