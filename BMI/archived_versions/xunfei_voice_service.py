#!/usr/bin/env python3
"""
北冥智学 - 讯飞星火语音服务
集成讯飞语音识别、星火大模型、语音合成的完整对话系统
"""

import os
import json
import base64
import hmac
import hashlib
import time
import urllib.parse
import websocket
import threading
from datetime import datetime
from typing import Dict, Any, Optional, Callable
import requests
import asyncio
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class XunfeiVoiceService:
    """讯飞语音服务 - 集成ASR、大模型、TTS的完整对话系统"""
    
    def __init__(self, app_id: str, api_secret: str, api_key: str):
        """初始化讯飞语音服务
        
        Args:
            app_id: 讯飞应用ID
            api_secret: API密钥
            api_key: API KEY
        """
        self.app_id = app_id
        self.api_secret = api_secret
        self.api_key = api_key
        
        # 讯飞API端点
        self.asr_url = "wss://iat-api.xfyun.cn/v2/iat"  # 语音识别
        self.spark_url = "wss://spark-api.xf-yun.com/v3.5/chat"  # 星火大模型
        self.tts_url = "wss://tts-api.xfyun.cn/v2/tts"  # 语音合成
        
        # 状态管理
        self.asr_ws = None
        self.spark_ws = None  
        self.tts_ws = None
        self.conversation_context = []  # 对话上下文
        
    def create_auth_url(self, base_url: str) -> str:
        """创建带鉴权的URL"""
        # RFC1123格式的时间戳 - 使用UTC时间
        now = datetime.utcnow()
        date = now.strftime('%a, %d %b %Y %H:%M:%S GMT')
        
        # 解析URL
        parsed_url = urllib.parse.urlparse(base_url)
        host = parsed_url.netloc
        path = parsed_url.path
        
        # 构建签名字符串 - 讯飞要求的格式
        signature_origin = f"host: {host}\ndate: {date}\nGET {path} HTTP/1.1"
        logger.info(f"签名原文: {repr(signature_origin)}")
        
        # 计算签名 - APISecret需要base64解码
        api_secret_bytes = base64.b64decode(self.api_secret)
        signature_sha = hmac.new(
            api_secret_bytes,
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        
        signature_sha_str = base64.b64encode(signature_sha).decode('utf-8')
        
        # 构建authorization字符串
        authorization_origin = f'api_key="{self.api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha_str}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')
        
        logger.info(f"鉴权信息: {authorization_origin}")
        
        # 构建最终URL
        params = {
            "authorization": authorization,
            "date": date,
            "host": host
        }
        
        return f"{base_url}?" + urllib.parse.urlencode(params)

    async def speech_to_text_realtime(self, audio_data: bytes, callback: Callable = None) -> Dict[str, Any]:
        """实时语音识别
        
        Args:
            audio_data: 音频数据
            callback: 实时结果回调函数
            
        Returns:
            识别结果
        """
        try:
            logger.info("🎤 开始讯飞实时语音识别")
            
            # 创建鉴权URL
            auth_url = self.create_auth_url(self.asr_url)
            
            # WebSocket连接结果
            result = {"success": False, "text": "", "confidence": 0.0}
            
            def on_message(ws, message):
                try:
                    data = json.loads(message)
                    logger.info(f"ASR消息: {data}")
                    
                    if data.get("code") == 0:
                        # 解析识别结果
                        if "data" in data:
                            ws_data = data["data"]
                            if "result" in ws_data:
                                ws_result = ws_data["result"]
                                if "ws" in ws_result:
                                    for word in ws_result["ws"]:
                                        for cw in word.get("cw", []):
                                            result["text"] += cw.get("w", "")
                                
                                # 如果是最终结果
                                if ws_data.get("status") == 2:
                                    result["success"] = True
                                    result["confidence"] = 0.9
                                    logger.info(f"✅ ASR识别完成: {result['text']}")
                                    ws.close()
                                
                                # 实时回调
                                if callback and result["text"]:
                                    callback(result["text"])
                    else:
                        logger.error(f"❌ ASR错误: {data}")
                        result["error"] = data.get("message", "识别失败")
                        ws.close()
                        
                except Exception as e:
                    logger.error(f"💥 ASR消息处理异常: {e}")
                    result["error"] = str(e)
                    ws.close()
            
            def on_error(ws, error):
                logger.error(f"💥 ASR WebSocket错误: {error}")
                result["error"] = str(error)
                
            def on_close(ws, close_status_code, close_msg):
                logger.info("🔌 ASR WebSocket连接已关闭")
            
            def on_open(ws):
                logger.info("🔗 ASR WebSocket连接已建立")
                
                # 发送音频数据
                def send_audio():
                    try:
                        # 构建首帧数据
                        first_frame = {
                            "common": {
                                "app_id": self.app_id
                            },
                            "business": {
                                "language": "zh_cn",  # 中文
                                "domain": "iat",      # 语音转写
                                "accent": "mandarin", # 普通话
                                "vad_eos": 10000,     # 静音检测
                                "dwa": "wpgs"         # 动态修正
                            },
                            "data": {
                                "status": 0,          # 开始
                                "format": "audio/L16;rate=16000",
                                "audio": base64.b64encode(audio_data[:1280]).decode(),
                                "encoding": "raw"
                            }
                        }
                        
                        ws.send(json.dumps(first_frame))
                        
                        # 发送剩余音频数据
                        chunk_size = 1280  # 每次发送1280字节
                        for i in range(chunk_size, len(audio_data), chunk_size):
                            chunk = audio_data[i:i+chunk_size]
                            frame = {
                                "data": {
                                    "status": 1,  # 继续
                                    "format": "audio/L16;rate=16000",
                                    "audio": base64.b64encode(chunk).decode(),
                                    "encoding": "raw"
                                }
                            }
                            ws.send(json.dumps(frame))
                            time.sleep(0.04)  # 40ms间隔
                        
                        # 发送结束标识
                        end_frame = {
                            "data": {
                                "status": 2,  # 结束
                                "format": "audio/L16;rate=16000",
                                "audio": "",
                                "encoding": "raw"
                            }
                        }
                        ws.send(json.dumps(end_frame))
                        
                    except Exception as e:
                        logger.error(f"💥 发送音频数据异常: {e}")
                        result["error"] = str(e)
                        ws.close()
                
                # 启动发送线程
                threading.Thread(target=send_audio).start()
            
            # 创建WebSocket连接
            ws = websocket.WebSocketApp(
                auth_url,
                on_message=on_message,
                on_error=on_error,
                on_close=on_close,
                on_open=on_open
            )
            
            # 运行WebSocket (阻塞)
            ws.run_forever()
            
            return result
            
        except Exception as e:
            logger.error(f"💥 语音识别异常: {e}")
            return {"success": False, "error": str(e)}

    async def chat_with_spark(self, message: str, context: list = None) -> Dict[str, Any]:
        """与星火大模型对话
        
        Args:
            message: 用户消息
            context: 对话上下文
            
        Returns:
            对话结果
        """
        try:
            logger.info(f"🤖 开始星火大模型对话: {message}")
            
            # 构建对话消息
            messages = context or []
            messages.append({"role": "user", "content": message})
            
            # 创建鉴权URL  
            auth_url = self.create_auth_url(self.spark_url)
            
            # 对话结果
            result = {"success": False, "content": "", "usage": {}}
            
            def on_message(ws, message):
                try:
                    data = json.loads(message)
                    logger.info(f"Spark消息: {data}")
                    
                    if data.get("header", {}).get("code") == 0:
                        # 提取回复内容
                        choices = data.get("payload", {}).get("choices", {})
                        if "text" in choices:
                            for text_item in choices["text"]:
                                result["content"] += text_item.get("content", "")
                        
                        # 检查是否完成
                        header = data.get("header", {})
                        if header.get("status") == 2:  # 对话完成
                            result["success"] = True
                            
                            # 提取使用统计
                            usage = data.get("payload", {}).get("usage", {})
                            if "text" in usage:
                                result["usage"] = usage["text"]
                            
                            logger.info(f"✅ Spark对话完成: {result['content']}")
                            ws.close()
                    else:
                        logger.error(f"❌ Spark错误: {data}")
                        result["error"] = data.get("header", {}).get("message", "对话失败")
                        ws.close()
                        
                except Exception as e:
                    logger.error(f"💥 Spark消息处理异常: {e}")
                    result["error"] = str(e)
                    ws.close()
            
            def on_error(ws, error):
                logger.error(f"💥 Spark WebSocket错误: {error}")
                result["error"] = str(error)
                
            def on_close(ws, close_status_code, close_msg):
                logger.info("🔌 Spark WebSocket连接已关闭")
            
            def on_open(ws):
                logger.info("🔗 Spark WebSocket连接已建立")
                
                # 构建请求数据
                request_data = {
                    "header": {
                        "app_id": self.app_id,
                        "uid": "beiming_user"
                    },
                    "parameter": {
                        "chat": {
                            "domain": "generalv3.5",  # 星火3.5
                            "temperature": 0.7,
                            "max_tokens": 2048
                        }
                    },
                    "payload": {
                        "message": {
                            "text": [
                                {"role": "system", "content": "你是北冥智学的AI导师，采用苏格拉底式教学法。回复要简洁明了，控制在50字以内。"},
                                {"role": "user", "content": message}
                            ]
                        }
                    }
                }
                
                ws.send(json.dumps(request_data))
            
            # 创建WebSocket连接
            ws = websocket.WebSocketApp(
                auth_url,
                on_message=on_message,
                on_error=on_error,
                on_close=on_close,
                on_open=on_open
            )
            
            # 运行WebSocket (阻塞)
            ws.run_forever()
            
            return result
            
        except Exception as e:
            logger.error(f"💥 星火对话异常: {e}")
            return {"success": False, "error": str(e)}

    async def text_to_speech(self, text: str, voice: str = "xiaoyan") -> Dict[str, Any]:
        """语音合成
        
        Args:
            text: 要合成的文本
            voice: 声音类型 (xiaoyan, aisjiuxu, etc.)
            
        Returns:
            合成结果
        """
        try:
            logger.info(f"🔊 开始讯飞语音合成: {text[:50]}...")
            
            # 创建鉴权URL
            auth_url = self.create_auth_url(self.tts_url)
            
            # 合成结果
            result = {"success": False, "audio_base64": "", "audio_data": b""}
            
            def on_message(ws, message):
                try:
                    data = json.loads(message)
                    logger.info(f"TTS消息状态: {data.get('code', 'unknown')}")
                    
                    if data.get("code") == 0:
                        # 提取音频数据
                        if "data" in data:
                            tts_data = data["data"]
                            if "audio" in tts_data:
                                audio_chunk = tts_data["audio"]
                                result["audio_base64"] += audio_chunk
                                
                            # 检查是否完成
                            if tts_data.get("status") == 2:
                                # 解码音频数据
                                result["audio_data"] = base64.b64decode(result["audio_base64"])
                                result["success"] = True
                                logger.info(f"✅ TTS合成完成，音频大小: {len(result['audio_data'])} bytes")
                                ws.close()
                    else:
                        logger.error(f"❌ TTS错误: {data}")
                        result["error"] = data.get("message", "合成失败")
                        ws.close()
                        
                except Exception as e:
                    logger.error(f"💥 TTS消息处理异常: {e}")
                    result["error"] = str(e)
                    ws.close()
            
            def on_error(ws, error):
                logger.error(f"💥 TTS WebSocket错误: {error}")
                result["error"] = str(error)
                
            def on_close(ws, close_status_code, close_msg):
                logger.info("🔌 TTS WebSocket连接已关闭")
            
            def on_open(ws):
                logger.info("🔗 TTS WebSocket连接已建立")
                
                # 构建TTS请求
                tts_request = {
                    "common": {
                        "app_id": self.app_id
                    },
                    "business": {
                        "aue": "raw",        # 音频编码
                        "auf": "audio/L16;rate=16000",  # 音频格式
                        "vcn": voice,        # 音色
                        "speed": 50,         # 语速
                        "volume": 50,        # 音量
                        "pitch": 50,         # 音调
                        "bgs": 0,            # 背景音
                        "tte": "UTF8"        # 文本编码
                    },
                    "data": {
                        "status": 2,         # 一次性发送
                        "text": base64.b64encode(text.encode('utf-8')).decode()
                    }
                }
                
                ws.send(json.dumps(tts_request))
            
            # 创建WebSocket连接
            ws = websocket.WebSocketApp(
                auth_url,
                on_message=on_message,
                on_error=on_error,
                on_close=on_close,
                on_open=on_open
            )
            
            # 运行WebSocket (阻塞)
            ws.run_forever()
            
            # 转换为base64格式返回（兼容现有接口）
            if result["success"] and result["audio_data"]:
                result["audio_base64"] = base64.b64encode(result["audio_data"]).decode()
                result["format"] = "wav"
                result["size"] = len(result["audio_data"])
            
            return result
            
        except Exception as e:
            logger.error(f"💥 语音合成异常: {e}")
            return {"success": False, "error": str(e)}

    async def full_voice_conversation(self, audio_data: bytes, session_id: str = "demo") -> Dict[str, Any]:
        """完整的语音对话流程: ASR -> Spark -> TTS
        
        Args:
            audio_data: 输入音频数据
            session_id: 会话ID
            
        Returns:
            完整对话结果
        """
        try:
            logger.info(f"🎯 开始讯飞完整语音对话 - 会话: {session_id}")
            
            # 步骤1: 语音识别
            asr_result = await self.speech_to_text_realtime(audio_data)
            
            if not asr_result.get("success"):
                return {
                    "success": False,
                    "error": f"ASR失败: {asr_result.get('error')}",
                    "step": "speech_to_text"
                }
            
            user_text = asr_result.get("text", "").strip()
            logger.info(f"📝 用户说: {user_text}")
            
            if not user_text:
                return {
                    "success": False,
                    "error": "未识别到有效语音内容",
                    "step": "speech_to_text"
                }
            
            # 步骤2: 星火大模型对话
            chat_result = await self.chat_with_spark(user_text, self.conversation_context)
            
            if not chat_result.get("success"):
                return {
                    "success": False,
                    "error": f"Spark对话失败: {chat_result.get('error')}",
                    "step": "spark_chat"
                }
            
            ai_response = chat_result.get("content", "").strip()
            logger.info(f"🤖 AI回复: {ai_response}")
            
            # 更新对话上下文
            self.conversation_context.append({"role": "user", "content": user_text})
            self.conversation_context.append({"role": "assistant", "content": ai_response})
            
            # 保持上下文在合理长度
            if len(self.conversation_context) > 10:
                self.conversation_context = self.conversation_context[-8:]
            
            # 步骤3: 语音合成
            tts_result = await self.text_to_speech(ai_response, "xiaoyan")
            
            if not tts_result.get("success"):
                return {
                    "success": False,
                    "error": f"TTS失败: {tts_result.get('error')}",
                    "step": "text_to_speech"
                }
            
            logger.info("✅ 讯飞完整语音对话流程完成")
            
            return {
                "success": True,
                "user_text": user_text,
                "user_confidence": asr_result.get("confidence", 0.9),
                "ai_response": ai_response,
                "ai_audio_base64": tts_result.get("audio_base64"),
                "audio_format": "wav",
                "audio_size": tts_result.get("size", 0),
                "session_id": session_id,
                "provider": "讯飞星火",
                "usage": chat_result.get("usage", {}),
                "steps_completed": ["speech_to_text", "spark_chat", "text_to_speech"]
            }
            
        except Exception as e:
            logger.error(f"💥 讯飞语音对话流程异常: {e}")
            return {
                "success": False,
                "error": f"语音对话异常: {str(e)}",
                "step": "voice_conversation"
            }

# 全局服务实例
xunfei_service = XunfeiVoiceService(
    app_id="69cc48b6",
    api_secret="N2Y3YjlhZWEwNTQ3MzdmNmUyMDBiZGEz", 
    api_key="0e7952171a936ebeb962426a7253f3d7"
)

# 便捷函数
async def xunfei_voice_chat(audio_data: bytes, session_id: str = "demo") -> Dict[str, Any]:
    """讯飞语音对话便捷函数"""
    return await xunfei_service.full_voice_conversation(audio_data, session_id)

async def xunfei_asr(audio_data: bytes) -> Dict[str, Any]:
    """讯飞语音识别便捷函数"""
    return await xunfei_service.speech_to_text_realtime(audio_data)

async def xunfei_tts(text: str) -> Dict[str, Any]:
    """讯飞语音合成便捷函数"""
    return await xunfei_service.text_to_speech(text)

# 测试函数
async def test_xunfei_service():
    """测试讯飞语音服务"""
    logger.info("🧪 开始测试讯飞语音服务")
    
    # 测试语音合成
    tts_result = await xunfei_tts("你好，我是北冥智学的AI导师，很高兴为你服务！")
    logger.info(f"TTS测试结果: {tts_result.get('success')}")
    
    # 测试星火对话
    chat_result = await xunfei_service.chat_with_spark("什么是二次函数？")
    logger.info(f"Spark测试结果: {chat_result.get('success')} - {chat_result.get('content', '')[:50]}...")
    
    return {
        "tts": tts_result.get("success", False),
        "chat": chat_result.get("success", False)
    }

if __name__ == "__main__":
    # 运行测试
    asyncio.run(test_xunfei_service())