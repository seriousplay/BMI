# 北冥智学 - TTS语音合成服务
# ElevenLabs API集成

import os
import httpx
import asyncio
from typing import Optional, Dict, Any
import tempfile
import base64
from pathlib import Path

class ElevenLabsTTSService:
    """ElevenLabs TTS服务"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ELEVENLABS_API_KEY", "sk_a8dea6201968b1fa4c5471eca4dde85b0914e92e171473a4")
        self.base_url = "https://api.elevenlabs.io/v1"
        self.default_voice_id = "EXAVITQu4vr4xnSDxMaL"  # Sarah - 温柔女性语音，支持中文
        self.chinese_voice_id = "EXAVITQu4vr4xnSDxMaL"   # Sarah - 温柔女性语音，支持中文
        
        # 语音设置
        self.voice_settings = {
            "stability": 0.5,
            "similarity_boost": 0.8,
            "style": 0.0,
            "use_speaker_boost": True
        }
        
    async def get_available_voices(self) -> Dict[str, Any]:
        """获取可用的语音列表"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/voices",
                    headers={"xi-api-key": self.api_key}
                )
                
                if response.status_code == 200:
                    voices_data = response.json()
                    return {
                        "success": True,
                        "voices": voices_data.get("voices", []),
                        "total": len(voices_data.get("voices", []))
                    }
                else:
                    return {
                        "success": False,
                        "error": f"API错误: {response.status_code}",
                        "voices": []
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "error": f"获取语音列表失败: {e}",
                "voices": []
            }
    
    async def text_to_speech(
        self, 
        text: str, 
        voice_id: Optional[str] = None,
        model_id: str = "eleven_multilingual_v2"
    ) -> Dict[str, Any]:
        """文本转语音"""
        
        # 选择合适的语音
        if voice_id is None:
            # 检测文本语言，选择合适的语音
            if self._contains_chinese(text):
                voice_id = self.chinese_voice_id
            else:
                voice_id = self.default_voice_id
        
        try:
            # 准备请求数据
            tts_data = {
                "text": text,
                "model_id": model_id,
                "voice_settings": self.voice_settings
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/text-to-speech/{voice_id}",
                    headers={
                        "Accept": "audio/mpeg",
                        "Content-Type": "application/json",
                        "xi-api-key": self.api_key
                    },
                    json=tts_data
                )
                
                if response.status_code == 200:
                    # 获取音频数据
                    audio_data = response.content
                    
                    # 将音频数据转换为base64编码
                    audio_base64 = base64.b64encode(audio_data).decode('utf-8')
                    
                    return {
                        "success": True,
                        "audio_base64": audio_base64,
                        "audio_format": "mp3",
                        "text": text,
                        "voice_id": voice_id,
                        "size": len(audio_data)
                    }
                else:
                    error_detail = ""
                    try:
                        error_data = response.json()
                        error_detail = error_data.get("detail", {}).get("message", "未知错误")
                    except:
                        error_detail = response.text
                    
                    return {
                        "success": False,
                        "error": f"TTS API错误 ({response.status_code}): {error_detail}",
                        "text": text
                    }
                    
        except asyncio.TimeoutError:
            return {
                "success": False,
                "error": "TTS请求超时",
                "text": text
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"TTS转换失败: {e}",
                "text": text
            }
    
    async def save_audio_file(self, audio_data: bytes, filename: Optional[str] = None) -> str:
        """保存音频文件到临时目录"""
        try:
            if filename is None:
                # 创建临时文件
                temp_file = tempfile.NamedTemporaryFile(
                    delete=False, 
                    suffix=".mp3",
                    prefix="beiming_tts_"
                )
                filename = temp_file.name
                temp_file.close()
            
            # 写入音频数据
            with open(filename, "wb") as f:
                f.write(audio_data)
            
            return filename
            
        except Exception as e:
            raise Exception(f"保存音频文件失败: {e}")
    
    def _contains_chinese(self, text: str) -> bool:
        """检测文本是否包含中文字符"""
        for char in text:
            if '\u4e00' <= char <= '\u9fff':
                return True
        return False
    
    async def get_voice_info(self, voice_id: str) -> Dict[str, Any]:
        """获取特定语音的详细信息"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/voices/{voice_id}",
                    headers={"xi-api-key": self.api_key}
                )
                
                if response.status_code == 200:
                    return {
                        "success": True,
                        "voice": response.json()
                    }
                else:
                    return {
                        "success": False,
                        "error": f"获取语音信息失败: {response.status_code}"
                    }
                    
        except Exception as e:
            return {
                "success": False,
                "error": f"获取语音信息异常: {e}"
            }

# 全局TTS服务实例
tts_service = ElevenLabsTTSService()

# 便捷函数
async def convert_text_to_speech(text: str, voice_id: Optional[str] = None) -> Dict[str, Any]:
    """便捷的文本转语音函数"""
    return await tts_service.text_to_speech(text, voice_id)

async def get_available_voices() -> Dict[str, Any]:
    """获取可用语音列表"""
    return await tts_service.get_available_voices()

# 语音配置
VOICE_PRESETS = {
    "teacher_male": {
        "voice_id": "pNInz6obpgDQGcFmaJgB",  # Adam
        "name": "男性导师",
        "description": "温和的男性声音，适合教学场景",
        "language": "多语言"
    },
    "teacher_female": {
        "voice_id": "21m00Tcm4TlvDq8ikWAM",  # Rachel  
        "name": "女性导师",
        "description": "清晰的女性声音，适合解释概念",
        "language": "英语为主"
    },
    "friendly": {
        "voice_id": "AZnzlk1XvdvUeBnXmlld",  # Domi
        "name": "友好导师",
        "description": "活泼友好的声音，适合互动对话",
        "language": "英语"
    }
}