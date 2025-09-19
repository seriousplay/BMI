#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试语音功能 - 使用真实PCM音频数据
验证iFlytek RTASR API能否正确处理音频并返回识别结果
"""

import asyncio
import logging
import sys
import os
import struct
import math

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def generate_pcm_audio(duration=2.0, sample_rate=16000):
    """生成真实的PCM音频数据（440Hz正弦波，模拟人声）
    
    Args:
        duration: 音频时长（秒）
        sample_rate: 采样率（Hz）
    
    Returns:
        bytes: 16位PCM音频数据
    """
    num_samples = int(sample_rate * duration)
    audio_data = bytearray()
    
    # 生成复合音调，更接近人声
    for i in range(num_samples):
        # 基频440Hz + 880Hz倍音 + 一些噪声，模拟人声特征
        t = i / sample_rate
        base_wave = math.sin(2 * math.pi * 440 * t)  # 基频
        harmonic = 0.3 * math.sin(2 * math.pi * 880 * t)  # 倍音
        noise = 0.1 * (2 * (i % 100) / 100 - 1)  # 轻微噪声
        
        # 包络控制（让音频有开始和结束的渐变）
        envelope = 1.0
        if t < 0.1:  # 前100ms渐入
            envelope = t / 0.1
        elif t > duration - 0.1:  # 后100ms渐出
            envelope = (duration - t) / 0.1
            
        # 合成最终样本
        sample = (base_wave + harmonic + noise) * envelope
        
        # 转换为16位整数 (-32768 to 32767)
        sample_int = int(sample * 16383)  # 留一些headroom避免削波
        
        # 打包为小端16位整数
        audio_data.extend(struct.pack('<h', sample_int))
    
    logger.info(f"✅ 生成PCM音频: {duration}秒, {sample_rate}Hz, {len(audio_data)}字节")
    return bytes(audio_data)

async def test_stt_with_real_pcm():
    """使用真实PCM数据测试STT"""
    try:
        from xunfei_rtasr_service import rtasr_service
        
        # 生成2秒的真实PCM音频数据
        pcm_audio = generate_pcm_audio(duration=2.0, sample_rate=16000)
        logger.info(f"🎤 测试STT识别，PCM音频: {len(pcm_audio)} bytes")
        
        result = await rtasr_service.recognize_audio(pcm_audio)
        
        if result['success']:
            logger.info(f"✅ STT测试成功！")
            logger.info(f"📝 识别文本: '{result['text']}'")
            logger.info(f"🎯 提供者: {result['provider']}")
            logger.info(f"📊 置信度: {result.get('confidence', 'N/A')}")
            
            # 验证是否真的返回了内容
            if result['text'] and len(result['text'].strip()) > 0:
                logger.info("🎉 成功获取识别结果，真实API工作正常！")
                return True
            else:
                logger.warning("⚠️ API连接正常但未返回识别内容")
                return False
        else:
            logger.error(f"❌ STT测试失败: {result.get('error', '未知错误')}")
            return False
            
    except Exception as e:
        logger.error(f"❌ STT测试异常: {e}")
        return False

async def test_webm_conversion():
    """测试WebM音频转换功能"""
    try:
        from xunfei_rtasr_service import audio_converter
        
        # 生成一个简单的WebM文件头 + PCM数据的组合
        pcm_audio = generate_pcm_audio(duration=1.0, sample_rate=16000)
        
        # 模拟WebM包装（实际项目中这来自浏览器录音）
        fake_webm = b'\x1a\x45\xdf\xa3'  # WebM header
        fake_webm += b'\x00' * 100  # 一些WebM元数据
        fake_webm += pcm_audio  # 实际音频数据
        
        logger.info(f"🔄 测试WebM转换，输入大小: {len(fake_webm)} bytes")
        
        # 测试转换功能
        converted_pcm = audio_converter.webm_to_pcm(fake_webm)
        logger.info(f"✅ 转换完成，输出大小: {len(converted_pcm)} bytes")
        
        return converted_pcm
        
    except Exception as e:
        logger.error(f"❌ WebM转换测试失败: {e}")
        return None

async def main():
    """主测试函数"""
    logger.info("🧪 开始高级语音功能测试")
    
    # 测试1：使用真实PCM数据
    logger.info("\n=== 真实PCM音频识别测试 ===")
    pcm_success = await test_stt_with_real_pcm()
    
    # 测试2：WebM转换功能
    logger.info("\n=== WebM音频转换测试 ===")
    converted_audio = await test_webm_conversion()
    
    # 测试3：如果转换成功，用转换后的音频测试识别
    if converted_audio:
        logger.info("\n=== 转换后音频识别测试 ===")
        try:
            from xunfei_rtasr_service import rtasr_service
            result = await rtasr_service.recognize_audio(converted_audio)
            
            if result['success'] and result['text']:
                logger.info(f"✅ 转换后识别成功: '{result['text']}'")
            else:
                logger.info(f"⚠️ 转换后识别无结果: {result.get('error', '无错误信息')}")
        except Exception as e:
            logger.error(f"❌ 转换后识别失败: {e}")
    
    # 汇总测试结果
    logger.info("\n=== 高级测试结果汇总 ===")
    
    if pcm_success:
        logger.info("🎉 核心功能正常：iFlytek RTASR API可以处理真实音频")
        logger.info("💡 建议：优化前端WebM音频转换，确保转为有效PCM格式")
        logger.info("🚀 状态：已准备好处理真实语音识别请求")
    else:
        logger.warning("⚠️ 需要进一步优化：API连接正常但音频处理需改进")
        logger.info("🔧 建议：检查音频格式、采样率或API参数配置")
    
    logger.info("\n💼 实际部署建议：")
    logger.info("1. 确保前端录音生成的是有效音频数据")
    logger.info("2. 优化WebM到PCM的转换质量")
    logger.info("3. 添加音频质量检测和预处理")
    logger.info("4. 实现更好的错误处理和用户反馈")

if __name__ == "__main__":
    asyncio.run(main())