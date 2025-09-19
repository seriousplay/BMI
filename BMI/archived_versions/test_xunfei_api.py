#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试讯飞API连接
"""

import asyncio
import logging
from xunfei_rtasr_service import rtasr_service
from xunfei_tts_service import tts_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_tts():
    """测试TTS服务"""
    print("🔊 测试讯飞超拟人TTS...")
    
    try:
        result = await tts_service.synthesize_text("你好，这是一个测试", "x5_lingxiaowan_boy_flow")
        print(f"TTS结果: {result.get('success', False)}")
        print(f"提供者: {result.get('provider', 'unknown')}")
        
        if result.get('success') and result.get('provider') == 'xunfei-supertts':
            print("✅ TTS真实API测试成功")
            return True
        elif result.get('provider') == 'simulation':
            print("⚠️ TTS使用模拟模式")
            return False
        else:
            print("❌ TTS测试失败")
            return False
            
    except Exception as e:
        print(f"❌ TTS测试异常: {e}")
        return False

async def test_stt():
    """测试STT服务"""
    print("🎤 测试讯飞实时STT...")
    
    try:
        # 创建测试音频数据 (模拟WebM格式头)
        test_audio = b'\x1a\x45\xdf\xa3' + b'\x00' * 5000  # 小于10KB的WebM数据
        
        result = await rtasr_service.recognize_audio(test_audio)
        print(f"STT结果: {result.get('success', False)}")
        print(f"识别文本: {result.get('text', '')}")
        print(f"提供者: {result.get('provider', 'unknown')}")
        
        if result.get('success') and result.get('provider') == 'xunfei-rtasr':
            print("✅ STT真实API测试成功")
            return True
        elif result.get('provider') == 'simulation':
            print("⚠️ STT使用模拟模式")
            return False
        else:
            print("❌ STT测试失败")
            return False
            
    except Exception as e:
        print(f"❌ STT测试异常: {e}")
        return False

async def main():
    """主测试函数"""
    print("🧪 开始讯飞API连接测试...\n")
    
    # 测试TTS
    tts_success = await test_tts()
    print()
    
    # 测试STT  
    stt_success = await test_stt()
    print()
    
    # 总结
    print("📊 测试结果总结:")
    print(f"TTS API: {'✅ 连接成功' if tts_success else '❌ 连接失败或使用模拟模式'}")
    print(f"STT API: {'✅ 连接成功' if stt_success else '❌ 连接失败或使用模拟模式'}")
    
    if tts_success and stt_success:
        print("\n🎉 所有API测试通过！语音功能已可使用真实讯飞服务。")
    elif tts_success or stt_success:
        print("\n⚠️ 部分API连接成功，建议检查网络和配置。")
    else:
        print("\n❌ 所有API连接失败，使用模拟模式。")

if __name__ == "__main__":
    asyncio.run(main())