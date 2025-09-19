# 北冥智学 - 服务模块

from .tts_service import (
    ElevenLabsTTSService,
    convert_text_to_speech,
    get_available_voices,
    VOICE_PRESETS,
    tts_service
)

__all__ = [
    "ElevenLabsTTSService",
    "convert_text_to_speech", 
    "get_available_voices",
    "VOICE_PRESETS",
    "tts_service"
]