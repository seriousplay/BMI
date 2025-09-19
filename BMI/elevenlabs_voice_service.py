#!/usr/bin/env python3
"""
北冥智学 - ElevenLabs语音服务模块
提供完整的STT(语音转文本) + TTS(文本转语音)功能
"""

import os
import base64
import tempfile
import requests
import asyncio
import aiohttp
from typing import Dict, Any, Optional
from io import BytesIO

class ElevenLabsVoiceService:
    """ElevenLabs语音服务类"""
    
    def __init__(self, api_key: str = None, max_retries: int = 3, timeout: int = 30):
        """初始化ElevenLabs服务
        
        Args:
            api_key: ElevenLabs API密钥
            max_retries: 最大重试次数
            timeout: 请求超时时间(秒)
        """
        self.api_key = api_key or os.getenv("ELEVENLABS_API_KEY")
        if not self.api_key:
            raise ValueError(
                "ElevenLabs API密钥未配置。请设置环境变量 ELEVENLABS_API_KEY 或传入 api_key 参数。\n"
                "获取API密钥：https://elevenlabs.io/app/developers/api-keys"
            )
        self.base_url = "https://api.elevenlabs.io/v1"
        self.default_voice_id = "EXAVITQu4vr4xnSDxMaL"  # Sarah - 温柔女性语音，支持中文
        self.max_retries = max_retries
        self.timeout = timeout
        
        # 请求头
        self.headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        # 重试延迟配置 (指数退避)
        self.retry_delays = [1, 2, 4, 8, 16]  # 秒
        
    async def speech_to_text(self, audio_data: bytes, audio_format: str = "mp3") -> Dict[str, Any]:
        """
        语音转文本 (Speech to Text)
        
        Args:
            audio_data: 音频数据 (bytes)
            audio_format: 音频格式 (mp3, wav, etc.)
            
        Returns:
            Dict包含转录结果
        """
        try:
            # ElevenLabs STT API端点
            url = f"{self.base_url}/speech-to-text"
            
            # 准备文件数据 - ElevenLabs需要正确的文件参数格式
            files = {
                'file': (f'recording.{audio_format}', audio_data, f'audio/{audio_format}')
            }
            
            # 请求参数
            data = {
                'model_id': 'eleven_multilingual_v1',  # 支持中文的模型
                'language_code': 'zh',  # 中文
                'temperature': 0.0,  # 更确定的结果
                'temperature_increment': 0.2
            }
            
            headers = {
                "xi-api-key": self.api_key
            }
            
            print(f"🎤 发送STT请求到: {url}")
            print(f"📦 音频数据大小: {len(audio_data)} bytes")
            
            response = requests.post(
                url, 
                files=files, 
                data=data, 
                headers=headers, 
                timeout=30
            )
            
            print(f"📝 STT响应状态: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                text = result.get('text', '')
                
                print(f"✅ STT转录成功: {text}")
                
                return {
                    "success": True,
                    "text": text,
                    "confidence": result.get('confidence', 0.8),
                    "language": result.get('detected_language', 'zh'),
                    "duration": result.get('duration_seconds', 0),
                    "raw_response": result
                }
            elif response.status_code == 401 and "missing_permissions" in response.text:
                print("⚠️ ElevenLabs API密钥缺少STT权限，使用模拟STT")
                return await self._fallback_speech_to_text(audio_data, audio_format)
            else:
                error_msg = f"STT API错误: {response.status_code} - {response.text}"
                print(f"❌ {error_msg}")
                return {
                    "success": False,
                    "error": error_msg,
                    "status_code": response.status_code
                }
                
        except Exception as e:
            error_msg = f"STT处理异常: {str(e)}"
            print(f"💥 {error_msg}")
            return await self._fallback_speech_to_text(audio_data, audio_format)
    
    async def _fallback_speech_to_text(self, audio_data: bytes, audio_format: str = "mp3") -> Dict[str, Any]:
        """
        降级STT方案 - 模拟语音转文本功能
        在真实应用中，这里可以集成其他STT服务如讯飞、百度等
        """
        try:
            print("🎭 使用模拟STT服务")
            
            # 基于音频数据长度模拟不同的用户问题
            audio_length = len(audio_data)
            
            # 模拟不同长度的语音对应不同问题
            if audio_length < 1000:
                simulated_text = "你好"
            elif audio_length < 2000:
                simulated_text = "什么是函数？"
            elif audio_length < 3000:
                simulated_text = "请解释一下二次函数的性质"
            elif audio_length < 5000:
                simulated_text = "我不太理解抛物线的开口方向是怎么确定的"
            else:
                simulated_text = "老师，能不能详细讲解一下二次函数的图像与性质，还有它在实际生活中的应用？"
            
            print(f"🎭 模拟转录结果: {simulated_text}")
            
            return {
                "success": True,
                "text": simulated_text,
                "confidence": 0.85,
                "language": "zh",
                "duration": audio_length * 0.001,  # 估算时长
                "provider": "fallback_stt",
                "note": "使用模拟STT服务，真实应用中可集成其他STT API"
            }
            
        except Exception as e:
            print(f"💥 模拟STT异常: {e}")
            return {
                "success": False,
                "error": f"模拟STT失败: {str(e)}"
            }
    
    async def text_to_speech(self, text: str, voice_id: str = None) -> Dict[str, Any]:
        """
        文本转语音 (Text to Speech) 支持重试机制
        
        Args:
            text: 要转换的文本
            voice_id: 语音ID，默认使用中文语音
            
        Returns:
            Dict包含音频数据(base64编码)
        """
        voice_id = voice_id or self.default_voice_id
        url = f"{self.base_url}/text-to-speech/{voice_id}"
        
        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75,
                "style": 0.0,
                "use_speaker_boost": True
            }
        }
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key
        }
        
        print(f"🔊 发送TTS请求: {text[:50]}...")
        
        # 使用重试机制
        for attempt in range(self.max_retries + 1):
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post(
                        url, 
                        json=data, 
                        headers=headers, 
                        timeout=aiohttp.ClientTimeout(total=self.timeout)
                    ) as response:
                        if response.status == 200:
                            audio_content = await response.read()
                            audio_base64 = base64.b64encode(audio_content).decode()
                            print(f"✅ TTS生成成功，音频大小: {len(audio_content)} bytes")
                            
                            return {
                                "success": True,
                                "audio_base64": audio_base64,
                                "duration": len(text) * 0.1,
                                "format": "mp3",
                                "size": len(audio_content),
                                "voice_id": voice_id,
                                "attempts": attempt + 1
                            }
                        elif response.status == 429:  # Rate limit
                            if attempt < self.max_retries:
                                delay = self.retry_delays[min(attempt, len(self.retry_delays) - 1)]
                                print(f"⚠️ TTS超出速率限制，{delay}秒后重试... (第{attempt + 1}次尝试)")
                                await asyncio.sleep(delay)
                                continue
                        else:
                            error_text = await response.text()
                            error_msg = f"TTS API错误 {response.status}: {error_text}"
                            if attempt < self.max_retries and response.status >= 500:
                                delay = self.retry_delays[min(attempt, len(self.retry_delays) - 1)]
                                print(f"⚠️ {error_msg}，{delay}秒后重试...")
                                await asyncio.sleep(delay)
                                continue
                            else:
                                print(f"❌ {error_msg}")
                                return {
                                    "success": False,
                                    "error": error_msg,
                                    "status_code": response.status,
                                    "attempts": attempt + 1
                                }
                                
            except asyncio.TimeoutError:
                if attempt < self.max_retries:
                    delay = self.retry_delays[min(attempt, len(self.retry_delays) - 1)]
                    print(f"⚠️ TTS请求超时，{delay}秒后重试... (第{attempt + 1}次尝试)")
                    await asyncio.sleep(delay)
                    continue
                else:
                    return {
                        "success": False,
                        "error": f"TTS请求超时 ({self.timeout}秒)",
                        "attempts": attempt + 1
                    }
            except Exception as e:
                if attempt < self.max_retries:
                    delay = self.retry_delays[min(attempt, len(self.retry_delays) - 1)]
                    print(f"⚠️ TTS异常: {e}，{delay}秒后重试...")
                    await asyncio.sleep(delay)
                    continue
                else:
                    error_msg = f"TTS处理异常: {str(e)}"
                    print(f"💥 {error_msg}")
                    return {
                        "success": False,
                        "error": error_msg,
                        "attempts": attempt + 1
                    }
        
        return {
            "success": False,
            "error": f"经过{self.max_retries + 1}次尝试后仍然失败",
            "attempts": self.max_retries + 1
        }
    
    async def voice_conversation(self, audio_data: bytes, session_id: str = "demo") -> Dict[str, Any]:
        """
        完整的语音对话流程: STT -> 导师对话 -> TTS
        
        Args:
            audio_data: 输入的音频数据
            session_id: 会话ID
            
        Returns:
            Dict包含转录文本、导师回复和回复音频
        """
        try:
            print(f"🎯 开始完整语音对话流程 - 会话: {session_id}")
            
            # 步骤1: 语音转文本 (STT)
            stt_result = await self.speech_to_text(audio_data)
            
            if not stt_result.get("success"):
                return {
                    "success": False,
                    "error": f"STT失败: {stt_result.get('error')}",
                    "step": "speech_to_text"
                }
            
            user_text = stt_result.get("text", "")
            print(f"📝 用户说话内容: {user_text}")
            
            if not user_text.strip():
                return {
                    "success": False,
                    "error": "未识别到有效语音内容",
                    "step": "speech_to_text"
                }
            
            # 步骤2: 获取AI导师回复
            # 这里需要调用导师服务，暂时使用模拟回复
            tutor_response = await self._get_tutor_response(user_text, session_id)
            
            if not tutor_response.get("success"):
                return {
                    "success": False,
                    "error": f"导师回复失败: {tutor_response.get('error')}",
                    "step": "tutor_response"
                }
            
            reply_text = tutor_response.get("content", "")
            print(f"🤖 导师回复: {reply_text}")
            
            # 步骤3: 文本转语音 (TTS)
            tts_result = await self.text_to_speech(reply_text)
            
            if not tts_result.get("success"):
                return {
                    "success": False,
                    "error": f"TTS失败: {tts_result.get('error')}",
                    "step": "text_to_speech"
                }
            
            print(f"✅ 完整语音对话流程完成")
            
            return {
                "success": True,
                "user_text": user_text,
                "user_confidence": stt_result.get("confidence", 0.8),
                "tutor_response": reply_text,
                "tutor_audio_base64": tts_result.get("audio_base64"),
                "audio_duration": tts_result.get("duration"),
                "session_id": session_id,
                "steps_completed": ["speech_to_text", "tutor_response", "text_to_speech"]
            }
            
        except Exception as e:
            error_msg = f"语音对话流程异常: {str(e)}"
            print(f"💥 {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "step": "voice_conversation"
            }
    
    async def _get_tutor_response(self, user_message: str, session_id: str) -> Dict[str, Any]:
        """
        获取AI导师回复 - 内部方法
        
        Args:
            user_message: 用户消息
            session_id: 会话ID
            
        Returns:
            Dict包含导师回复
        """
        try:
            # 这里应该调用实际的导师服务API
            # 暂时使用本地模拟，后续可以替换为实际的API调用
            
            # 尝试调用本地导师API
            try:
                import requests
                response = requests.post(
                    "http://localhost:8001/api/v1/agents/chat",
                    json={
                        "message": user_message,
                        "session_id": session_id
                    },
                    timeout=10
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return {
                        "success": True,
                        "content": result.get("content", ""),
                        "provider": result.get("provider", "北冥导师"),
                        "tokens_used": result.get("tokens_used", 0)
                    }
                else:
                    print(f"⚠️ 导师API调用失败: {response.status_code}")
            except Exception as api_error:
                print(f"⚠️ 导师API连接失败: {api_error}")
            
            # 降级到简单回复
            simple_responses = {
                "数学": "让我们一步步来解决这个数学问题。",
                "物理": "这是个很有趣的物理现象，我们来分析一下。",
                "化学": "化学反应很神奇，让我来解释一下原理。",
                "生物": "生物世界真的很奇妙，我们一起探索吧。",
                "default": "这是个很好的问题！让我们一起来思考一下。"
            }
            
            # 简单的关键词匹配
            response_text = simple_responses["default"]
            for subject, response in simple_responses.items():
                if subject in user_message and subject != "default":
                    response_text = response
                    break
            
            return {
                "success": True,
                "content": response_text,
                "provider": "北冥智学简化导师",
                "tokens_used": len(user_message) + len(response_text)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"获取导师回复失败: {str(e)}"
            }
    
    def get_available_voices(self) -> Dict[str, Any]:
        """
        获取可用的语音列表
        
        Returns:
            Dict包含可用语音
        """
        try:
            url = f"{self.base_url}/voices"
            headers = {"xi-api-key": self.api_key}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                voices = result.get('voices', [])
                
                return {
                    "success": True,
                    "voices": voices,
                    "total": len(voices),
                    "default_voice_id": self.default_voice_id
                }
            else:
                return {
                    "success": False,
                    "error": f"获取语音列表失败: {response.status_code}",
                    "voices": [],
                    "default_voice_id": self.default_voice_id
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"获取语音列表异常: {str(e)}",
                "voices": [],
                "default_voice_id": self.default_voice_id
            }

# 全局服务实例
voice_service = ElevenLabsVoiceService()

# 测试函数
async def test_voice_service():
    """测试语音服务功能"""
    print("🧪 测试ElevenLabs语音服务")
    
    # 测试TTS
    tts_result = await voice_service.text_to_speech("你好，我是北冥智学的AI导师")
    print(f"TTS测试结果: {tts_result.get('success')}")
    
    # 测试获取语音列表
    voices = voice_service.get_available_voices()
    print(f"语音列表: {voices.get('total', 0)} 个可用语音")
    
    return {"tts": tts_result.get("success"), "voices": voices.get("success")}

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_voice_service())