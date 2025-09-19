#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
讯飞标准语音听写API服务
基于讯飞WebSocket IAT API实现真实的语音识别功能
官方文档: https://www.xfyun.cn/doc/asr/voicedictation/API.html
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
from datetime import datetime, timezone
from urllib.parse import urlencode
from typing import Optional, Dict, Any

# 设置日志
logger = logging.getLogger(__name__)

class XunfeiIATService:
    """讯飞标准语音听写服务"""
    
    def __init__(self):
        # 使用新申请的语音听写API密钥
        self.app_id = os.getenv('XUNFEI_IAT_APPID', '827cd024')
        # 使用原始API Secret（测试表明不需要Base64解码）
        self.api_secret = os.getenv('XUNFEI_IAT_API_SECRET', 'N2ZkNDM3ZWQ3OTgxOTk3YzM4MTdlN2Rj')
        logger.info(f"🔑 使用原始API Secret: {self.api_secret[:10]}...")
        self.api_key = os.getenv('XUNFEI_IAT_API_KEY', '8dcdf80d9c4a26806e2bdef3e91b59e4')
        
        # API配置 - 标准语音听写接口（尝试备选地址）
        self.host = 'ws-api.xfyun.cn'  # 使用中英文识别地址
        self.uri = '/v2/iat'
        self.url = f'wss://{self.host}{self.uri}'
        
        # 状态变量
        self.websocket = None
        self.result_text = ""
        self.is_connected = False
        
    def create_auth_url(self) -> str:
        """创建HMAC-SHA256认证URL（标准语音听写格式）"""
        # 生成RFC1123格式的时间戳 (必须使用GMT时区)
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
    
    async def recognize_audio(self, audio_data: bytes, language: str = "cn") -> Dict[str, Any]:
        """标准语音听写识别"""
        try:
            logger.info(f"🎤 开始讯飞语音听写，音频大小: {len(audio_data)} bytes，语言: {language}")
            
            # 检查API配置
            if not all([self.app_id, self.api_key, self.api_secret]):
                error_msg = "❌ 讯飞语音听写API配置不完整，请检查APPID、API_KEY、API_SECRET"
                logger.error(error_msg)
                return {
                    "success": False,
                    "error": error_msg,
                    "provider": "xunfei-iat"
                }
            
            # 创建认证URL
            auth_url = self.create_auth_url()
            logger.info(f"🔗 连接讯飞语音听写服务: {self.host}")
            
            try:
                # 连接WebSocket
                async with websockets.connect(
                    auth_url,
                    ping_interval=None,
                    close_timeout=15
                ) as websocket:
                    self.websocket = websocket
                    self.is_connected = True
                    self.result_text = ""
                    
                    logger.info("✅ 语音听写WebSocket连接建立成功")
                    
                    # 发送音频识别请求
                    await self._send_recognition_request(websocket, audio_data, language)
                    
                    # 接收识别结果
                    await self._receive_recognition_results(websocket)
                    
                    # 返回识别结果
                    return {
                        "success": True,
                        "text": self.result_text.strip(),
                        "confidence": 0.95,
                        "language": language,
                        "provider": "xunfei-iat"
                    }
                    
            except websockets.exceptions.ConnectionClosed as e:
                error_msg = f"❌ 语音听写WebSocket连接关闭: {e}"
                logger.error(error_msg)
                return {
                    "success": False,
                    "error": error_msg,
                    "provider": "xunfei-iat"
                }
                
            except Exception as e:
                error_msg = f"❌ 讯飞语音听写连接失败: {e}"
                logger.error(error_msg)
                return {
                    "success": False,
                    "error": error_msg,
                    "provider": "xunfei-iat"
                }
                
        except Exception as e:
            error_msg = f"❌ 讯飞语音听写失败: {e}"
            logger.error(error_msg)
            return {
                "success": False,
                "error": error_msg,
                "provider": "xunfei-iat"
            }
    
    async def _send_recognition_request(self, websocket, audio_data: bytes, language: str):
        """发送语音听写请求"""
        # 转换音频到PCM格式
        pcm_data = self._convert_to_pcm(audio_data)
        
        # 分帧发送音频数据 (推荐1280字节每帧，40ms间隔)
        frame_size = 1280
        total_frames = (len(pcm_data) + frame_size - 1) // frame_size
        
        logger.info(f"📤 开始发送音频数据，总帧数: {total_frames}")
        
        for i in range(total_frames):
            frame_start = i * frame_size
            frame_end = min(frame_start + frame_size, len(pcm_data))
            frame_data = pcm_data[frame_start:frame_end]
            
            is_first_frame = (i == 0)
            is_last_frame = (i == total_frames - 1)
            
            # 构建请求数据（标准语音听写格式）
            request_data = {
                "common": {
                    "app_id": self.app_id
                },
                "business": {
                    "language": "zh_cn" if language == "cn" else "en_us",  # 语言设置
                    "domain": "iat",       # 应用领域
                    "accent": "mandarin",  # 方言
                    "vinfo": 1,            # 附加信息
                    "vad_eos": 10000       # 语音终点检测
                },
                "data": {
                    "status": 0 if is_first_frame else (2 if is_last_frame else 1),
                    "format": "audio/L16;rate=16000",
                    "encoding": "raw",
                    "audio": base64.b64encode(frame_data).decode()
                }
            }
            
            # 发送请求
            await websocket.send(json.dumps(request_data))
            logger.debug(f"📤 发送第{i+1}/{total_frames}帧，大小: {len(frame_data)} bytes")
            
            # 控制发送速度：每40ms发送一次
            if not is_last_frame:
                await asyncio.sleep(0.04)  # 40ms间隔
        
        logger.info("✅ 音频数据发送完成")
    
    async def _receive_recognition_results(self, websocket):
        """接收语音听写结果"""
        logger.info("👂 开始接收识别结果...")
        
        try:
            timeout_count = 0
            max_timeout = 30  # 最大等待30秒
            
            while timeout_count < max_timeout:
                try:
                    # 等待服务器响应
                    message = await asyncio.wait_for(websocket.recv(), timeout=2.0)
                    
                    if not message:
                        logger.debug("📭 收到空消息，继续等待...")
                        timeout_count += 1
                        continue
                    
                    try:
                        response = json.loads(message)
                    except json.JSONDecodeError as e:
                        logger.warning(f"⚠️ JSON解析失败: {e}, 原始消息: {message[:100]}")
                        continue
                    
                    logger.info(f"📥 收到语音听写响应: {response}")
                    
                    # 重置超时计数
                    timeout_count = 0
                    
                    # 处理响应（标准语音听写API格式）
                    code = response.get("code", -1)
                    
                    if code == 0:
                        # 解析识别结果
                        if "data" in response:
                            data = response["data"]
                            result = data.get("result", {})
                            
                            if "ws" in result:
                                # 直接从结果中提取文本
                                for ws in result["ws"]:
                                    for cw in ws.get("cw", []):
                                        word = cw.get("w", "")
                                        if word:
                                            self.result_text += word
                                            logger.info(f"📝 识别到文字: {word}")
                        
                        # 检查是否完成（根据标准语音听写API格式）
                        if "data" in response and response["data"].get("status") == 2:
                            logger.info(f"🎉 语音听写完成，最终结果: {self.result_text}")
                            break
                    else:
                        error_msg = response.get("message", f"错误代码: {code}")
                        logger.error(f"❌ 语音听写API错误: {error_msg}")
                        break
                        
                except asyncio.TimeoutError:
                    timeout_count += 1
                    logger.debug(f"等待识别结果超时 {timeout_count}/{max_timeout}")
                    continue
                    
        except Exception as e:
            logger.error(f"❌ 接收识别结果失败: {e}")
    
    def _convert_to_pcm(self, audio_data: bytes) -> bytes:
        """将音频转换为16kHz单声道16位PCM格式"""
        try:
            # 检查是否为WAV格式
            if audio_data.startswith(b'RIFF'):
                # 跳过WAV文件头，提取PCM数据
                # WAV格式：前44字节是头部，后面是PCM数据
                if len(audio_data) > 44:
                    logger.info("🎵 检测到WAV格式，提取PCM数据")
                    return audio_data[44:]
            
            # 检查是否为WebM格式
            if audio_data.startswith(b'\x1a\x45\xdf\xa3'):
                logger.info("🎵 检测到WebM格式，进行转换")
                return self._webm_to_pcm_pure_python(audio_data)
            
            # 其他情况，假设已经是PCM数据
            logger.info("🎵 假设为PCM格式，直接使用")
            return audio_data
            
        except Exception as e:
            logger.warning(f"⚠️ 音频转换失败: {e}")
            return audio_data
    
    @staticmethod
    def _webm_to_pcm_pure_python(webm_data: bytes) -> bytes:
        """使用纯Python+pydub将WebM转换为PCM（无需FFmpeg）"""
        try:
            from pydub import AudioSegment
            import io
            
            logger.info("🎵 使用pydub进行纯Python WebM音频处理")
            
            # 从字节数据创建AudioSegment
            try:
                # 尝试作为WebM处理
                audio = AudioSegment.from_file(io.BytesIO(webm_data), format="webm")
            except Exception:
                # 如果WebM失败，尝试其他格式
                try:
                    audio = AudioSegment.from_file(io.BytesIO(webm_data))
                except Exception:
                    logger.warning("⚠️ pydub无法识别音频格式")
                    return webm_data
            
            # 转换为16kHz单声道16位PCM
            audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)
            
            # 导出为原始PCM数据
            pcm_data = audio.raw_data
            
            logger.info(f"✅ 纯Python转换成功，PCM大小: {len(pcm_data)} bytes")
            return pcm_data
            
        except ImportError:
            logger.error("❌ 缺少pydub库，无法进行音频转换")
            return webm_data
        except Exception as e:
            logger.error(f"❌ 音频转换失败: {e}")
            return webm_data
    

# 全局服务实例
iat_service = XunfeiIATService()

if __name__ == "__main__":
    # 测试配置
    service = XunfeiIATService()
    print(f"🎤 讯飞语音听写服务配置")
    print(f"APPID: {service.app_id}")
    print(f"API Key: {service.api_key[:10]}...")
    print(f"API Secret: {service.api_secret[:10]}...")
    print(f"认证URL示例: {service.create_auth_url()[:80]}...")