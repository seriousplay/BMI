#!/usr/bin/env python3
"""
北冥智学 - ElevenLabs健康检查和配置验证
"""

import asyncio
import os
import json
from datetime import datetime
from typing import Dict, Any, List
import aiohttp
from elevenlabs_voice_service import ElevenLabsVoiceService


class ElevenLabsHealthChecker:
    """ElevenLabs服务健康检查器"""
    
    def __init__(self):
        self.api_key = os.getenv("ELEVENLABS_API_KEY")
        self.base_url = "https://api.elevenlabs.io/v1"
        
    async def check_api_connectivity(self) -> Dict[str, Any]:
        """检查API连接性"""
        if not self.api_key:
            return {
                "status": "error",
                "message": "API密钥未配置",
                "timestamp": datetime.now().isoformat()
            }
        
        try:
            headers = {"xi-api-key": self.api_key}
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}/user",
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status == 200:
                        user_info = await response.json()
                        return {
                            "status": "healthy",
                            "api_accessible": True,
                            "user_id": user_info.get("xi_api_key", "unknown")[:8] + "...",
                            "timestamp": datetime.now().isoformat()
                        }
                    else:
                        error_text = await response.text()
                        return {
                            "status": "error",
                            "api_accessible": False,
                            "error_code": response.status,
                            "error_message": error_text,
                            "timestamp": datetime.now().isoformat()
                        }
        except Exception as e:
            return {
                "status": "error",
                "api_accessible": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def check_voices_availability(self) -> Dict[str, Any]:
        """检查可用语音"""
        if not self.api_key:
            return {"status": "error", "message": "API密钥未配置"}
        
        try:
            headers = {"xi-api-key": self.api_key}
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}/voices",
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status == 200:
                        voices_data = await response.json()
                        voices = voices_data.get("voices", [])
                        
                        # 检查中文语音
                        chinese_voices = []
                        for voice in voices:
                            labels = voice.get("labels", {})
                            if any("chinese" in str(v).lower() or "multilingual" in str(v).lower() 
                                  for v in labels.values()):
                                chinese_voices.append({
                                    "voice_id": voice.get("voice_id"),
                                    "name": voice.get("name"),
                                    "labels": labels
                                })
                        
                        return {
                            "status": "healthy",
                            "total_voices": len(voices),
                            "chinese_voices": len(chinese_voices),
                            "chinese_voice_details": chinese_voices[:3],  # 显示前3个
                            "timestamp": datetime.now().isoformat()
                        }
                    else:
                        error_text = await response.text()
                        return {
                            "status": "error",
                            "error_code": response.status,
                            "error_message": error_text,
                            "timestamp": datetime.now().isoformat()
                        }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def check_tts_functionality(self) -> Dict[str, Any]:
        """测试TTS功能"""
        try:
            voice_service = ElevenLabsVoiceService(api_key=self.api_key)
            test_text = "你好，这是一个测试"
            
            result = await voice_service.text_to_speech(test_text)
            
            if result.get("success"):
                return {
                    "status": "healthy",
                    "tts_working": True,
                    "audio_size": result.get("size", 0),
                    "attempts": result.get("attempts", 1),
                    "voice_id": result.get("voice_id"),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "error",
                    "tts_working": False,
                    "error": result.get("error"),
                    "attempts": result.get("attempts", 1),
                    "timestamp": datetime.now().isoformat()
                }
        except Exception as e:
            return {
                "status": "error",
                "tts_working": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def check_stt_functionality(self) -> Dict[str, Any]:
        """测试STT功能（使用模拟音频）"""
        try:
            voice_service = ElevenLabsVoiceService(api_key=self.api_key)
            
            # 创建模拟音频数据（1KB的音频数据）
            mock_audio_data = b"fake_audio_data" * 100  # 约1.3KB
            
            result = await voice_service.speech_to_text(mock_audio_data)
            
            return {
                "status": "healthy" if result.get("success") else "warning",
                "stt_working": result.get("success", False),
                "text_result": result.get("text", ""),
                "provider": result.get("provider", "unknown"),
                "note": result.get("note", ""),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "stt_working": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def run_full_health_check(self) -> Dict[str, Any]:
        """运行完整健康检查"""
        print("🏥 开始ElevenLabs服务健康检查...")
        
        checks = {}
        
        # 1. API连接性检查
        print("📡 检查API连接性...")
        checks["api_connectivity"] = await self.check_api_connectivity()
        
        # 2. 语音列表检查
        print("🎤 检查可用语音...")
        checks["voices_availability"] = await self.check_voices_availability()
        
        # 3. TTS功能检查
        print("🔊 测试TTS功能...")
        checks["tts_functionality"] = await self.check_tts_functionality()
        
        # 4. STT功能检查
        print("👂 测试STT功能...")
        checks["stt_functionality"] = await self.check_stt_functionality()
        
        # 综合状态
        all_healthy = all(
            check.get("status") in ["healthy", "warning"] 
            for check in checks.values()
        )
        
        overall_status = {
            "overall_status": "healthy" if all_healthy else "error",
            "timestamp": datetime.now().isoformat(),
            "checks_passed": sum(1 for check in checks.values() if check.get("status") == "healthy"),
            "total_checks": len(checks),
            "details": checks
        }
        
        return overall_status


async def main():
    """主函数"""
    checker = ElevenLabsHealthChecker()
    result = await checker.run_full_health_check()
    
    print("\n" + "="*60)
    print("🏥 ElevenLabs服务健康检查结果")
    print("="*60)
    
    print(f"📊 综合状态: {result['overall_status'].upper()}")
    print(f"✅ 通过检查: {result['checks_passed']}/{result['total_checks']}")
    print(f"⏰ 检查时间: {result['timestamp']}")
    print()
    
    for check_name, check_result in result["details"].items():
        status_emoji = {
            "healthy": "✅",
            "warning": "⚠️",
            "error": "❌"
        }.get(check_result.get("status"), "❓")
        
        print(f"{status_emoji} {check_name.replace('_', ' ').title()}:")
        if check_result.get("status") == "error":
            print(f"   错误: {check_result.get('error', check_result.get('error_message', 'Unknown error'))}")
        elif check_result.get("status") == "healthy":
            if check_name == "api_connectivity":
                print(f"   用户ID: {check_result.get('user_id', 'Unknown')}")
            elif check_name == "voices_availability":
                print(f"   总语音数: {check_result.get('total_voices', 0)}")
                print(f"   中文语音数: {check_result.get('chinese_voices', 0)}")
            elif check_name == "tts_functionality":
                print(f"   音频大小: {check_result.get('audio_size', 0)} bytes")
                print(f"   重试次数: {check_result.get('attempts', 1)}")
            elif check_name == "stt_functionality":
                print(f"   识别结果: {check_result.get('text_result', 'None')}")
                print(f"   提供商: {check_result.get('provider', 'Unknown')}")
        print()
    
    # 保存详细结果到文件
    with open("elevenlabs_health_report.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("📁 详细报告已保存到: elevenlabs_health_report.json")
    
    return result


if __name__ == "__main__":
    asyncio.run(main())