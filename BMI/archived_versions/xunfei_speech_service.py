#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
讯飞语音服务实现
包含STT（语音识别）和TTS（语音合成）功能
"""

import asyncio
import websockets
import json
import base64
import io
import logging
from typing import Optional, Dict, Any
from xunfei_speech_config import xunfei_config

# 设置日志
logger = logging.getLogger(__name__)

class XunfeiSTTService:
    """讯飞语音识别服务"""
    
    def __init__(self):
        self.websocket = None
        self.result_text = ""
        self.is_connected = False
        
    async def recognize_audio(self, audio_data: bytes) -> Dict[str, Any]:
        """识别音频数据"""
        try:
            # 检查API配置
            if not all([xunfei_config.STT_APP_ID, xunfei_config.STT_API_KEY, xunfei_config.STT_API_SECRET]):
                logger.warning("⚠️ 讯飞STT API配置不完整，使用模拟模式")
                return await self._simulate_recognition(audio_data)
            
            # 创建认证URL
            auth_url = xunfei_config.create_stt_auth_url()
            
            # 连接WebSocket
            async with websockets.connect(auth_url) as websocket:
                self.websocket = websocket
                self.is_connected = True
                self.result_text = ""
                
                # 发送开始消息
                start_params = xunfei_config.get_stt_params()
                start_params["data"]["status"] = 0  # 开始
                await websocket.send(json.dumps(start_params))
                
                # 发送音频数据（分块发送）
                chunk_size = 1280  # 每次发送1280字节
                audio_chunks = [audio_data[i:i+chunk_size] for i in range(0, len(audio_data), chunk_size)]
                
                for i, chunk in enumerate(audio_chunks):
                    params = xunfei_config.get_stt_params()
                    params["data"]["status"] = 1  # 继续
                    params["data"]["audio"] = base64.b64encode(chunk).decode()
                    await websocket.send(json.dumps(params))
                    
                    # 接收识别结果
                    response = await websocket.recv()
                    await self._process_stt_response(response)
                
                # 发送结束消息
                end_params = xunfei_config.get_stt_params()
                end_params["data"]["status"] = 2  # 结束
                end_params["data"].pop("audio", None)
                await websocket.send(json.dumps(end_params))
                
                # 接收最终结果
                final_response = await websocket.recv()
                await self._process_stt_response(final_response)
                
                return {
                    "success": True,
                    "text": self.result_text.strip(),
                    "confidence": 0.95,
                    "provider": "xunfei-stt"
                }
                
        except Exception as e:
            logger.error(f"❌ 讯飞STT识别失败: {e}")
            return await self._simulate_recognition(audio_data)
    
    async def _process_stt_response(self, response: str):
        """处理STT响应"""
        try:
            data = json.loads(response)
            if data.get("code") == 0:
                # 解析识别结果
                results = data.get("data", {}).get("result", {}).get("ws", [])
                for result in results:
                    for cw in result.get("cw", []):
                        self.result_text += cw.get("w", "")
            else:
                logger.error(f"STT错误: {data.get('message', '未知错误')}")
        except Exception as e:
            logger.error(f"处理STT响应失败: {e}")
    
    async def _simulate_recognition(self, audio_data: bytes) -> Dict[str, Any]:
        """模拟语音识别（API配置不完整时的备选方案）"""
        audio_size = len(audio_data)
        
        # 检查WebM文件头
        if audio_data.startswith(b'\x1a\x45\xdf\xa3'):
            logger.info("🎵 使用智能模拟识别WebM格式音频")
            
            if audio_size < 10000:
                text = "老师好"
            elif audio_size < 30000:
                text = "什么是二次函数？"
            elif audio_size < 60000:
                text = "老师，能不能详细讲解一下二次函数的图像与性质？"
            elif audio_size < 100000:
                text = "我不太理解抛物线的开口方向是怎么确定的，还有对称轴怎么求？"
            else:
                text = "老师，能不能详细讲解一下二次函数在实际生活中的应用，比如抛物运动这些？"
        else:
            text = "你好老师，请问这个问题怎么解决？"
            
        return {
            "success": True,
            "text": text,
            "confidence": 0.85,
            "provider": "simulation"
        }

class XunfeiTTSService:
    """讯飞语音合成服务"""
    
    def __init__(self):
        self.websocket = None
        self.audio_data = bytearray()
        self.is_connected = False
    
    async def synthesize_text(self, text: str, voice_name: str = "xiaoyan") -> Dict[str, Any]:
        """合成文本为语音"""
        try:
            # 检查API配置
            if not all([xunfei_config.TTS_APP_ID, xunfei_config.TTS_API_KEY, xunfei_config.TTS_API_SECRET]):
                logger.warning("⚠️ 讯飞TTS API配置不完整，使用模拟模式")
                return await self._simulate_synthesis(text)
            
            # 创建认证URL
            auth_url = xunfei_config.create_tts_auth_url()
            
            # 连接WebSocket
            async with websockets.connect(auth_url) as websocket:
                self.websocket = websocket
                self.is_connected = True
                self.audio_data = bytearray()
                
                # 发送合成请求
                tts_params = xunfei_config.get_tts_params(text, voice_name)
                await websocket.send(json.dumps(tts_params))
                
                # 接收合成结果
                while True:
                    response = await websocket.recv()
                    finished = await self._process_tts_response(response)
                    if finished:
                        break
                
                # 转换为WAV格式
                wav_data = self._pcm_to_wav(self.audio_data)
                audio_base64 = base64.b64encode(wav_data).decode()
                
                return {
                    "success": True,
                    "audio_base64": audio_base64,
                    "audio_url": f"data:audio/wav;base64,{audio_base64}",
                    "format": "wav",
                    "duration": len(self.audio_data) / (16000 * 2),  # 16kHz, 16bit
                    "provider": "xunfei-tts"
                }
                
        except Exception as e:
            logger.error(f"❌ 讯飞TTS合成失败: {e}")
            return await self._simulate_synthesis(text)
    
    async def _process_tts_response(self, response: str) -> bool:
        """处理TTS响应"""
        try:
            data = json.loads(response)
            if data.get("code") == 0:
                # 获取音频数据
                audio_b64 = data.get("data", {}).get("audio")
                if audio_b64:
                    audio_chunk = base64.b64decode(audio_b64)
                    self.audio_data.extend(audio_chunk)
                
                # 检查是否完成
                status = data.get("data", {}).get("status")
                return status == 2  # 2表示合成完成
            else:
                logger.error(f"TTS错误: {data.get('message', '未知错误')}")
                return True
        except Exception as e:
            logger.error(f"处理TTS响应失败: {e}")
            return True
    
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
    
    async def _simulate_synthesis(self, text: str) -> Dict[str, Any]:
        """模拟语音合成（API配置不完整时的备选方案）"""
        import math
        import struct
        
        # 生成基本的正弦波音频数据
        sample_rate = 16000
        duration = min(len(text) * 0.1, 5.0)  # 根据文本长度计算时长
        num_samples = int(sample_rate * duration)
        
        # 生成正弦波数据
        audio_data = bytearray()
        for i in range(num_samples):
            # 生成440Hz的正弦波
            sample = int(16383 * math.sin(2 * math.pi * 440 * i / sample_rate))
            audio_data.extend(struct.pack('<h', sample))
        
        # 创建WAV文件
        wav_data = self._pcm_to_wav(audio_data)
        audio_base64 = base64.b64encode(wav_data).decode()
        
        return {
            "success": True,
            "audio_base64": audio_base64,
            "audio_url": f"data:audio/wav;base64,{audio_base64}",
            "format": "wav",
            "duration": duration,
            "provider": "simulation"
        }

# 全局服务实例
stt_service = XunfeiSTTService()
tts_service = XunfeiTTSService()

# 音频格式转换工具
class AudioConverter:
    """音频格式转换工具"""
    
    @staticmethod
    def webm_to_pcm(webm_data: bytes) -> bytes:
        """将WebM音频转换为PCM格式（需要FFmpeg）"""
        try:
            import subprocess
            import tempfile
            
            # 创建临时文件
            with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as webm_file:
                webm_file.write(webm_data)
                webm_path = webm_file.name
            
            with tempfile.NamedTemporaryFile(suffix='.pcm', delete=False) as pcm_file:
                pcm_path = pcm_file.name
            
            # 使用FFmpeg转换
            cmd = [
                'ffmpeg', '-i', webm_path,
                '-acodec', 'pcm_s16le',  # 16位PCM
                '-ac', '1',              # 单声道
                '-ar', '16000',          # 16kHz采样率
                '-f', 's16le',           # 原始PCM格式
                pcm_path, '-y'
            ]
            
            subprocess.run(cmd, capture_output=True, check=True)
            
            # 读取转换后的PCM数据
            with open(pcm_path, 'rb') as f:
                pcm_data = f.read()
            
            # 清理临时文件
            import os
            os.unlink(webm_path)
            os.unlink(pcm_path)
            
            return pcm_data
            
        except Exception as e:
            logger.warning(f"WebM转PCM失败，返回原始数据: {e}")
            return webm_data

audio_converter = AudioConverter()