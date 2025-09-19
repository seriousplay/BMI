#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
讯飞超拟人合成API服务
基于讯飞WebSocket TTS API实现真实的语音合成功能
"""

import asyncio
import websockets
import json
import base64
import hashlib
import hmac
import logging
import time
import os
from datetime import datetime
from urllib.parse import urlencode
from typing import Optional, Dict, Any

# 设置日志
logger = logging.getLogger(__name__)

class XunfeiTTSService:
    """讯飞超拟人合成服务"""
    
    def __init__(self):
        # 使用新申请的超拟人TTS密钥
        self.app_id = os.getenv('XUNFEI_TTS_APPID', '827cd024')
        # 使用原始API Secret（测试表明不需要Base64解码）
        self.api_secret = os.getenv('XUNFEI_TTS_API_SECRET', 'N2ZkNDM3ZWQ3OTgxOTk3YzM4MTdlN2Rj')
        logger.info(f"🔑 TTS使用原始API Secret: {self.api_secret[:10]}...")
        self.api_key = os.getenv('XUNFEI_TTS_API_KEY', '8dcdf80d9c4a26806e2bdef3e91b59e4')
        
        # API配置 - 使用标准在线语音合成API
        self.host = 'tts-api.xfyun.cn'
        self.uri = '/v2/tts'
        self.url = f'wss://{self.host}{self.uri}'
        
        # 状态变量
        self.websocket = None
        self.audio_data = bytearray()
        self.is_connected = False
        
    def create_auth_url(self) -> str:
        """创建认证URL"""
        # 生成RFC1123格式的时间戳 (必须使用GMT时区)
        from datetime import timezone
        now = datetime.now(timezone.utc)
        date = now.strftime('%a, %d %b %Y %H:%M:%S GMT')
        
        # 拼接字符串
        signature_origin = f"host: {self.host}\ndate: {date}\nGET {self.uri} HTTP/1.1"
        
        # 进行hmac-sha256加密
        signature_sha = hmac.new(
            self.api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        
        signature_sha_base64 = base64.b64encode(signature_sha).decode(encoding='utf-8')
        
        # 构建authorization
        authorization_origin = f'api_key="{self.api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha_base64}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')
        
        # 将请求的鉴权参数组合为字典
        auth_params = {
            "authorization": authorization,
            "date": date,
            "host": self.host
        }
        
        # 拼接鉴权参数，生成url
        auth_url = f"wss://{self.host}{self.uri}?" + urlencode(auth_params)
        return auth_url
    
    async def synthesize_text(self, text: str, voice_name: str = "x2_xiaolu") -> Dict[str, Any]:
        """合成文本为语音"""
        try:
            logger.info(f"🔊 开始讯飞超拟人合成，文本: {text[:50]}...")
            
            # 检查API配置
            if not all([self.app_id, self.api_key, self.api_secret]):
                logger.error("❌ 讯飞TTS API配置不完整")
                return {
                    "success": False,
                    "error": "TTS API配置不完整，缺少必要的认证信息",
                    "error_type": "configuration_error"
                }
            
            # 创建认证URL
            auth_url = self.create_auth_url()
            logger.info(f"🔗 连接讯飞超拟人合成服务: {self.host}")
            
            try:
                # 连接WebSocket
                async with websockets.connect(
                    auth_url,
                    ping_interval=None,
                    close_timeout=15
                ) as websocket:
                    self.websocket = websocket
                    self.is_connected = True
                    self.audio_data = bytearray()
                    
                    logger.info("✅ TTS WebSocket连接建立成功")
                    
                    # 发送合成请求
                    await self._send_tts_request(websocket, text, voice_name)
                    
                    # 接收合成结果
                    await self._receive_tts_results(websocket)
                    
                    # 检查是否成功获取到音频数据
                    if len(self.audio_data) == 0:
                        logger.error("❌ TTS API未返回有效音频数据")
                        return {
                            "success": False,
                            "error": "TTS合成失败，未获取到音频数据",
                            "error_type": "synthesis_error"
                        }
                    
                    # 转换为WAV格式
                    wav_data = self._pcm_to_wav(self.audio_data)
                    audio_base64 = base64.b64encode(wav_data).decode()
                    
                    return {
                        "success": True,
                        "audio_base64": audio_base64,
                        "audio_url": f"data:audio/wav;base64,{audio_base64}",
                        "format": "wav",
                        "duration": len(self.audio_data) / (16000 * 2),  # 16kHz, 16bit
                        "provider": "xunfei-supertts"
                    }
                    
            except websockets.exceptions.ConnectionClosed as e:
                logger.error(f"❌ TTS WebSocket连接关闭: {e}")
                return {
                    "success": False,
                    "error": f"WebSocket连接关闭: {str(e)}",
                    "error_type": "connection_error"
                }
                
            except Exception as e:
                logger.error(f"❌ 讯飞TTS连接失败: {e}")
                return {
                    "success": False,
                    "error": f"TTS连接失败: {str(e)}",
                    "error_type": "connection_error"
                }
                
        except Exception as e:
            logger.error(f"❌ 讯飞TTS合成失败: {e}")
            return {
                "success": False,
                "error": f"TTS合成失败: {str(e)}",
                "error_type": "synthesis_error"
            }
    
    async def _send_tts_request(self, websocket, text: str, voice_name: str):
        """发送TTS合成请求"""
        # 根据讯飞标准在线语音合成API格式构建请求
        request_data = {
            "common": {
                "app_id": self.app_id
            },
            "business": {
                "aue": "raw",           # 音频编码格式
                "auf": "audio/L16;rate=16000",  # 音频文件格式
                "vcn": "x4_yezi",       # 讯飞叶子音色（特色发音人）
                "speed": 45,            # 语速稍慢 (0-100，默认50)
                "volume": 70,           # 音量提高 (0-100)
                "pitch": 55,            # 音调稍高一点 (0-100)
                "bgs": 0,               # 背景音
                "tte": "UTF8",          # 文本编码格式
                "rdn": "2"              # 数字读法：2-数字
            },
            "data": {
                "status": 2,            # 数据状态 (2表示一次性传输)
                "text": base64.b64encode(text.encode('utf-8')).decode()
            }
        }
        
        # 发送请求
        await websocket.send(json.dumps(request_data))
        logger.info(f"📤 TTS请求发送完成，音色: {voice_name}")
    
    async def _receive_tts_results(self, websocket):
        """接收TTS合成结果"""
        logger.info("👂 开始接收TTS合成结果...")
        
        try:
            timeout_count = 0
            max_timeout = 15  # 最大等待15秒
            
            while timeout_count < max_timeout:
                try:
                    # 等待服务器响应
                    message = await asyncio.wait_for(websocket.recv(), timeout=1.0)
                    response = json.loads(message)
                    
                    # 处理响应 (适配标准在线语音合成API格式)
                    code = response.get("code", -1)
                    
                    if code == 0:
                        # 获取音频数据
                        data = response.get("data", {})
                        audio_b64 = data.get("audio")
                        status = data.get("status", 0)
                        
                        if audio_b64:
                            audio_chunk = base64.b64decode(audio_b64)
                            self.audio_data.extend(audio_chunk)
                            logger.debug(f"📥 接收音频块，大小: {len(audio_chunk)} bytes")
                        
                        # 检查是否完成 (status: 2表示合成完成)
                        if status == 2:
                            logger.info(f"🎉 TTS合成完成，总音频大小: {len(self.audio_data)} bytes")
                            break
                    else:
                        error_msg = response.get("message", f"错误代码: {code}")
                        logger.error(f"❌ TTS合成错误: {error_msg}")
                        logger.debug(f"完整响应: {response}")
                        break
                        
                    timeout_count = 0  # 重置超时计数
                    
                except asyncio.TimeoutError:
                    timeout_count += 1
                    logger.debug(f"等待TTS响应超时 {timeout_count}/{max_timeout}")
                    continue
                    
        except Exception as e:
            logger.error(f"❌ 接收TTS结果失败: {e}")
    
    def _pcm_to_wav(self, pcm_data: bytearray) -> bytes:
        """将PCM数据转换为WAV格式"""
        import struct
        
        # WAV文件头
        wav_header = bytearray()
        wav_header.extend(b'RIFF')
        wav_header.extend(struct.pack('<L', len(pcm_data) + 36))  # 文件大小
        wav_header.extend(b'WAVE')
        wav_header.extend(b'fmt ')
        wav_header.extend(struct.pack('<L', 16))  # fmt块大小
        wav_header.extend(struct.pack('<H', 1))   # 音频格式(PCM)
        wav_header.extend(struct.pack('<H', 1))   # 声道数
        wav_header.extend(struct.pack('<L', 16000))  # 采样率
        wav_header.extend(struct.pack('<L', 32000))  # 字节率
        wav_header.extend(struct.pack('<H', 2))   # 块对齐
        wav_header.extend(struct.pack('<H', 16))  # 位深度
        wav_header.extend(b'data')
        wav_header.extend(struct.pack('<L', len(pcm_data)))  # 数据大小
        
        return bytes(wav_header) + bytes(pcm_data)
    

# 全局服务实例
tts_service = XunfeiTTSService()

if __name__ == "__main__":
    # 测试配置
    service = XunfeiTTSService()
    print(f"🔊 讯飞超拟人合成服务配置")
    print(f"APPID: {service.app_id}")
    print(f"API Key: {service.api_key[:10]}...")
    print(f"API Secret: {service.api_secret[:10]}...")
    print(f"认证URL示例: {service.create_auth_url()[:80]}...")