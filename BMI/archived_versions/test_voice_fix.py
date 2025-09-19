#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试语音功能修复效果
验证STT和TTS的真实模式工作情况
"""

import asyncio
import logging
import sys
import os

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_tts_voice_config():
    """测试TTS音色配置修复"""
    try:
        from xunfei_tts_service import tts_service
        
        test_text = "您好，我是北冥智学的AI导师，很高兴为您服务。"
        logger.info(f"🔊 测试TTS合成，文本: {test_text}")
        
        # 测试新的音色配置
        result = await tts_service.synthesize_text(test_text, "x5_lingxiaowan_boy_flow")
        
        if result['success']:
            logger.info(f"✅ TTS测试成功，音频格式: {result['format']}")
            logger.info(f"✅ 提供者: {result['provider']}")
            logger.info(f"✅ 音频时长: {result.get('duration', 'N/A')} 秒")
        else:
            logger.error(f"❌ TTS测试失败: {result.get('error', '未知错误')}")
            
        return result
        
    except Exception as e:
        logger.error(f"❌ TTS测试异常: {e}")
        return {"success": False, "error": str(e)}

async def test_stt_real_mode():
    """测试STT真实模式"""
    try:
        from xunfei_rtasr_service import rtasr_service
        
        # 创建一个简单的测试音频数据（模拟WebM格式）
        test_audio = b'\x1a\x45\xdf\xa3' + b'\x00' * 1000  # WebM header + dummy data
        logger.info(f"🎤 测试STT识别，音频大小: {len(test_audio)} bytes")
        
        result = await rtasr_service.recognize_audio(test_audio)
        
        if result['success']:
            logger.info(f"✅ STT测试成功，识别文本: {result['text']}")
            logger.info(f"✅ 提供者: {result['provider']}")
            logger.info(f"✅ 置信度: {result.get('confidence', 'N/A')}")
        else:
            logger.error(f"❌ STT测试失败: {result.get('error', '未知错误')}")
            
        return result
        
    except Exception as e:
        logger.error(f"❌ STT测试异常: {e}")
        return {"success": False, "error": str(e)}

async def main():
    """主测试函数"""
    logger.info("🧪 开始语音功能修复效果测试")
    
    # 测试TTS音色配置
    logger.info("\n=== TTS音色配置测试 ===")
    tts_result = await test_tts_voice_config()
    
    # 测试STT真实模式
    logger.info("\n=== STT真实模式测试 ===")
    stt_result = await test_stt_real_mode()
    
    # 汇总测试结果
    logger.info("\n=== 测试结果汇总 ===")
    logger.info(f"TTS功能状态: {'✅ 正常' if tts_result['success'] else '❌ 异常'}")
    logger.info(f"STT功能状态: {'✅ 正常' if stt_result['success'] else '❌ 异常'}")
    
    if tts_result['success'] and stt_result['success']:
        logger.info("🎉 语音功能修复完成，已可正常使用真实API")
    else:
        logger.warning("⚠️ 部分功能仍需优化，但已启用真实API模式")

if __name__ == "__main__":
    asyncio.run(main())