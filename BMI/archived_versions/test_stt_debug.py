#!/usr/bin/env python3
"""
北冥智学 - STT调试测试脚本
"""

import asyncio
import base64
import io
import os
import logging
from pydub import AudioSegment
from pydub.generators import Sine
import speech_recognition as sr

# 设置详细日志
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def create_test_audio():
    """创建测试音频数据"""
    logger.info("🎵 创建测试音频...")
    
    # 生成1秒的测试音频（1000Hz正弦波）
    tone = Sine(1000).to_audio_segment(duration=1000)
    
    # 导出为WebM格式（模拟浏览器录音）
    webm_io = io.BytesIO()
    try:
        tone.export(webm_io, format="webm")
        webm_data = webm_io.getvalue()
        logger.info(f"✅ WebM测试音频创建成功: {len(webm_data)} 字节")
        return webm_data
    except Exception as e:
        logger.error(f"❌ WebM创建失败: {e}")
        # 回退到WAV格式
        wav_io = io.BytesIO()
        tone.export(wav_io, format="wav")
        wav_data = wav_io.getvalue()
        logger.info(f"✅ WAV测试音频创建成功: {len(wav_data)} 字节")
        return wav_data

async def test_audio_conversion(audio_data):
    """测试音频格式转换"""
    logger.info("🔄 测试音频格式转换...")
    
    try:
        # 尝试解析为WebM
        audio_segment = AudioSegment.from_file(io.BytesIO(audio_data), format="webm")
        logger.info(f"✅ WebM解析成功: {len(audio_segment)}ms, {audio_segment.frame_rate}Hz, {audio_segment.channels}声道")
        
        # 转换为WAV
        wav_io = io.BytesIO()
        audio_segment.export(wav_io, format="wav")
        wav_data = wav_io.getvalue()
        logger.info(f"✅ WAV转换成功: {len(wav_data)} 字节")
        
        return True, wav_data
    except Exception as e:
        logger.error(f"❌ 音频转换失败: {e}")
        return False, None

async def test_google_stt(audio_data):
    """测试Google Speech Recognition"""
    logger.info("🎤 测试Google STT...")
    
    try:
        recognizer = sr.Recognizer()
        recognizer.energy_threshold = 300
        recognizer.dynamic_energy_threshold = True
        recognizer.pause_threshold = 0.8
        recognizer.operation_timeout = 5
        
        # 转换音频格式
        try:
            audio_segment = AudioSegment.from_file(io.BytesIO(audio_data), format="webm")
        except:
            audio_segment = AudioSegment.from_file(io.BytesIO(audio_data))
        
        # 预处理
        audio_segment = audio_segment.set_channels(1)
        audio_segment = audio_segment.set_frame_rate(16000)
        
        # 转换为WAV
        wav_io = io.BytesIO()
        audio_segment.export(wav_io, format="wav")
        wav_io.seek(0)
        
        # 使用speech_recognition
        with sr.AudioFile(wav_io) as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.2)
            audio = recognizer.record(source)
        
        # 尝试识别（这里用英语，因为测试音频是纯音调）
        try:
            text = recognizer.recognize_google(audio, language='zh-CN')
            logger.info(f"✅ Google STT识别结果: '{text}'")
            return True, text
        except sr.UnknownValueError:
            logger.warning("⚠️ Google STT: 无法识别音频内容（正常，因为是测试音调）")
            return True, ""
        except sr.RequestError as e:
            logger.error(f"❌ Google STT网络错误: {e}")
            return False, str(e)
    except Exception as e:
        logger.error(f"❌ Google STT异常: {e}")
        return False, str(e)

async def test_elevenlabs_stt(audio_data):
    """测试ElevenLabs STT"""
    logger.info("🎬 测试ElevenLabs STT...")
    
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        logger.warning("⚠️ 未配置ElevenLabs API密钥，跳过测试")
        return False, "API密钥未配置"
    
    try:
        import aiohttp
        
        # 音频预处理
        try:
            audio_segment = AudioSegment.from_file(io.BytesIO(audio_data), format="webm")
            wav_io = io.BytesIO()
            audio_segment.export(wav_io, format="wav")
            processed_audio = wav_io.getvalue()
            logger.info(f"🔄 音频转换成功: WebM -> WAV ({len(processed_audio)} 字节)")
        except:
            processed_audio = audio_data
            logger.info("ℹ️ 使用原始音频数据")
        
        url = "https://api.elevenlabs.io/v1/speech-to-text"
        files = {'file': ('test.wav', processed_audio, 'audio/wav')}
        data = {
            'model_id': 'eleven_multilingual_v2',
            'language_code': 'zh',
            'temperature': 0.0,
            'temperature_increment': 0.2
        }
        headers = {"xi-api-key": api_key}
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                url, 
                data=data, 
                headers=headers, 
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                response_text = await response.text()
                logger.info(f"📝 ElevenLabs STT 响应: {response.status} - {response_text[:200]}...")
                
                if response.status == 200:
                    result = await response.json()
                    text = result.get('text', '').strip()
                    logger.info(f"✅ ElevenLabs STT成功: '{text}'")
                    return True, text
                else:
                    logger.error(f"❌ ElevenLabs STT错误 {response.status}: {response_text}")
                    return False, f"API错误 {response.status}: {response_text}"
                    
    except Exception as e:
        logger.error(f"❌ ElevenLabs STT异常: {e}")
        return False, str(e)

async def main():
    """主测试函数"""
    print("🧪 STT服务调试测试")
    print("=" * 50)
    
    # 1. 创建测试音频
    audio_data = await create_test_audio()
    
    # 2. 测试音频转换
    conversion_ok, converted_audio = await test_audio_conversion(audio_data)
    
    # 3. 测试Google STT
    google_ok, google_result = await test_google_stt(audio_data)
    
    # 4. 测试ElevenLabs STT
    elevenlabs_ok, elevenlabs_result = await test_elevenlabs_stt(audio_data)
    
    # 总结
    print("\n" + "=" * 50)
    print("🏁 测试结果总结:")
    print(f"🔄 音频转换: {'✅ 成功' if conversion_ok else '❌ 失败'}")
    print(f"🎤 Google STT: {'✅ 可用' if google_ok else '❌ 不可用'}")
    print(f"🎬 ElevenLabs STT: {'✅ 可用' if elevenlabs_ok else '❌ 不可用'}")
    
    if not google_ok and not elevenlabs_ok:
        print("\n⚠️ 所有STT服务都不可用，请检查网络连接和配置")
    elif google_ok and not elevenlabs_ok:
        print("\n💡 建议: 使用Google STT作为主要服务")
    elif elevenlabs_ok:
        print("\n🎉 ElevenLabs STT可用，建议优先使用")
    
    print("\n📋 调试建议:")
    if not conversion_ok:
        print("   - 检查pydub依赖和音频编解码器")
    if not google_ok:
        print("   - 检查网络连接到Google服务")
        print("   - 确认speech_recognition库已正确安装")
    if not elevenlabs_ok:
        print("   - 检查ELEVENLABS_API_KEY环境变量")
        print("   - 验证API密钥有效性和配额")
        print("   - 检查网络连接到ElevenLabs服务")

if __name__ == "__main__":
    asyncio.run(main())