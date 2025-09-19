#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
讯飞语音服务配置文件
支持STT（语音识别）和TTS（语音合成）两个独立API
"""

import os
import hashlib
import base64
import hmac
import json
import time
from urllib.parse import urlencode
from datetime import datetime

class XunfeiSpeechConfig:
    """讯飞语音服务配置类"""
    
    def __init__(self):
        # STT API配置 (语音听写)
        self.STT_APP_ID = os.getenv('XUNFEI_STT_APP_ID', '')
        self.STT_API_SECRET = os.getenv('XUNFEI_STT_API_SECRET', '')  
        self.STT_API_KEY = os.getenv('XUNFEI_STT_API_KEY', '')
        self.STT_HOST = 'iat-api.xfyun.cn'
        self.STT_URI = '/v2/iat'
        self.STT_URL = f'wss://{self.STT_HOST}{self.STT_URI}'
        
        # TTS API配置 (语音合成)
        self.TTS_APP_ID = os.getenv('XUNFEI_TTS_APP_ID', '')
        self.TTS_API_SECRET = os.getenv('XUNFEI_TTS_API_SECRET', '')
        self.TTS_API_KEY = os.getenv('XUNFEI_TTS_API_KEY', '')
        self.TTS_HOST = 'tts-api.xfyun.cn'
        self.TTS_URI = '/v2/tts'
        self.TTS_URL = f'wss://{self.TTS_HOST}{self.TTS_URI}'
        
    def create_stt_auth_url(self):
        """创建STT WebSocket认证URL"""
        return self._create_auth_url(
            self.STT_HOST, 
            self.STT_URI, 
            self.STT_API_KEY, 
            self.STT_API_SECRET
        )
        
    def create_tts_auth_url(self):
        """创建TTS WebSocket认证URL"""
        return self._create_auth_url(
            self.TTS_HOST,
            self.TTS_URI, 
            self.TTS_API_KEY,
            self.TTS_API_SECRET
        )
        
    def _create_auth_url(self, host, uri, api_key, api_secret):
        """创建WebSocket认证URL的通用方法"""
        # 生成RFC1123格式的时间戳
        now = datetime.now()
        date = now.strftime('%a, %d %b %Y %H:%M:%S GMT')
        
        # 拼接字符串
        signature_origin = f"host: {host}\ndate: {date}\nGET {uri} HTTP/1.1"
        
        # 进行hmac-sha256加密
        signature_sha = hmac.new(
            api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        
        signature_sha_base64 = base64.b64encode(signature_sha).decode(encoding='utf-8')
        
        # 构建authorization
        authorization_origin = f'api_key="{api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha_base64}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')
        
        # 将请求的鉴权参数组合为字典
        auth_params = {
            "authorization": authorization,
            "date": date,
            "host": host
        }
        
        # 拼接鉴权参数，生成url
        url = f"wss://{host}{uri}?" + urlencode(auth_params)
        return url

    def get_stt_params(self):
        """获取STT参数配置"""
        return {
            "common": {
                "app_id": self.STT_APP_ID
            },
            "business": {
                "language": "zh_cn",  # 中文普通话
                "domain": "iat",      # 通用场景
                "accent": "mandarin", # 普通话口音
                "vinfo": 1,          # 中间结果
                "vad_eos": 10000     # 10秒静音检测
            },
            "data": {
                "status": 0,         # 数据状态：0开始 1继续 2结束
                "format": "audio/L16;rate=16000",  # 16k采样率
                "encoding": "raw"    # 原始PCM数据
            }
        }
        
    def get_tts_params(self, text, voice_name="xiaoyan", speed=50, volume=50, pitch=50):
        """获取TTS参数配置"""
        return {
            "common": {
                "app_id": self.TTS_APP_ID
            },
            "business": {
                "aue": "raw",        # 音频编码格式：raw/lame
                "auf": "audio/L16;rate=16000",  # 音频采样率
                "vcn": voice_name,   # 音色：xiaoyan小燕等
                "speed": speed,      # 语速：0-100
                "volume": volume,    # 音量：0-100
                "pitch": pitch,      # 音调：0-100
                "engine_type": "intp65",  # 引擎类型
                "text_type": "text"  # 文本类型
            },
            "data": {
                "status": 2,         # 文本状态：2表示一次性传输
                "text": base64.b64encode(text.encode('utf-8')).decode()
            }
        }

# 全局配置实例
xunfei_config = XunfeiSpeechConfig()

# 环境变量模板（用于.env文件）
ENV_TEMPLATE = """
# 讯飞语音识别 (STT) API配置
XUNFEI_STT_APP_ID=your_stt_app_id_here
XUNFEI_STT_API_KEY=your_stt_api_key_here  
XUNFEI_STT_API_SECRET=your_stt_api_secret_here

# 讯飞语音合成 (TTS) API配置
XUNFEI_TTS_APP_ID=your_tts_app_id_here
XUNFEI_TTS_API_KEY=your_tts_api_key_here
XUNFEI_TTS_API_SECRET=your_tts_api_secret_here
"""

if __name__ == "__main__":
    print("🎤 讯飞语音API配置说明")
    print("=" * 50)
    print("请在 .env 文件中添加以下配置:")
    print(ENV_TEMPLATE)
    print("\n📝 获取API密钥的步骤:")
    print("1. 访问讯飞开放平台: https://www.xfyun.cn/")
    print("2. 注册/登录账号")
    print("3. 创建语音识别应用，获取STT相关密钥")
    print("4. 创建语音合成应用，获取TTS相关密钥") 
    print("5. 将密钥添加到环境变量中")