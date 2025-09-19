#!/usr/bin/env python3
"""
北冥智学 - 真实讯飞语音识别集成
使用讯飞WebSocket API实现真实的语音转文字功能
"""

import asyncio
import base64
import hashlib
import hmac
import json
import time
import urllib.parse
from datetime import datetime
from typing import Dict, Any, Callable, Optional
import websocket
import logging

logger = logging.getLogger(__name__)

class XunfeiSTTClient:
    """讯飞语音识别WebSocket客户端"""
    
    def __init__(self, app_id: str, api_key: str, api_secret: str):
        self.app_id = app_id
        self.api_key = api_key
        self.api_secret = api_secret
        self.ws = None
        self.session_id = None
        self.result_callback: Optional[Callable] = None
        
        # 讯飞语音识别WebSocket API地址
        self.base_url = "wss://iat-api.xfyun.cn/v2/iat"
        
    def create_auth_url(self) -> str:
        """创建带鉴权信息的WebSocket URL"""
        # RFC1123格式的时间戳
        date = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S GMT')
        
        # 拼接字符串
        signature_origin = f"host: iat-api.xfyun.cn\ndate: {date}\nGET /v2/iat HTTP/1.1"
        
        # 计算签名
        signature_sha = hmac.new(
            self.api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        signature_sha_base64 = base64.b64encode(signature_sha).decode('utf-8')
        
        # 构建authorization
        authorization_origin = f'api_key="{self.api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha_base64}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')
        
        # 构建请求参数
        params = {
            "authorization": authorization,
            "date": date,
            "host": "iat-api.xfyun.cn"
        }
        
        # 构建完整URL
        return f"{self.base_url}?" + urllib.parse.urlencode(params)
    
    def on_message(self, ws, message):
        """处理WebSocket消息"""
        try:
            data = json.loads(message)
            code = data.get('code')
            
            if code != 0:
                logger.error(f"讯飞STT错误: {data.get('message', '未知错误')}")
                if self.result_callback:
                    self.result_callback({
                        "success": False,
                        "error": f"讯飞API错误: {data.get('message', '未知错误')}"
                    })
                return
            
            # 解析识别结果
            result = data.get('data', {})
            if result:
                status = result.get('status')
                result_text = self.parse_result(result)
                
                if self.result_callback:
                    self.result_callback({
                        "success": True,
                        "text": result_text,
                        "is_final": status == 2,  # 2表示识别结束
                        "confidence": 0.95  # 讯飞默认置信度
                    })
                
                if status == 2:  # 识别结束
                    logger.info(f"讯飞STT识别完成: {result_text}")
                    ws.close()
                    
        except Exception as e:
            logger.error(f"处理讯飞STT消息失败: {e}")
            if self.result_callback:
                self.result_callback({
                    "success": False,
                    "error": f"消息处理失败: {str(e)}"
                })
    
    def parse_result(self, result: dict) -> str:
        """解析讯飞返回的识别结果"""
        try:
            result_text = ""
            result_data = result.get('result', {})
            ws_list = result_data.get('ws', [])
            
            for ws_item in ws_list:
                cw_list = ws_item.get('cw', [])
                for cw_item in cw_list:
                    result_text += cw_item.get('w', '')
                    
            return result_text
        except Exception as e:
            logger.error(f"解析讯飞结果失败: {e}")
            return ""
    
    def on_error(self, ws, error):
        """处理WebSocket错误"""
        logger.error(f"讯飞STT WebSocket错误: {error}")
        if self.result_callback:
            self.result_callback({
                "success": False,
                "error": f"WebSocket连接错误: {str(error)}"
            })
    
    def on_close(self, ws, close_status_code, close_msg):
        """WebSocket连接关闭"""
        logger.info("讯飞STT WebSocket连接已关闭")
    
    def on_open(self, ws):
        """WebSocket连接打开"""
        logger.info("讯飞STT WebSocket连接已建立")
        
        # 发送配置参数
        config = {
            "common": {
                "app_id": self.app_id
            },
            "business": {
                "language": "zh_cn",  # 中文
                "domain": "iat",      # 语音识别
                "accent": "mandarin", # 普通话
                "vinfo": 1,          # 开启实时识别
                "vad_eos": 2000      # 静音检测时间
            },
            "data": {
                "status": 0,         # 开始标识
                "format": "audio/L16;rate=16000",  # 音频格式
                "encoding": "raw"    # 编码方式
            }
        }
        
        ws.send(json.dumps(config))
        logger.info("讯飞STT配置已发送")
    
    def recognize_audio(self, audio_data: bytes, callback: Callable) -> bool:
        """识别音频数据"""
        try:
            self.result_callback = callback
            
            # 创建WebSocket连接
            websocket.enableTrace(False)  # 关闭调试信息
            auth_url = self.create_auth_url()
            
            self.ws = websocket.WebSocketApp(
                auth_url,
                on_message=self.on_message,
                on_error=self.on_error,
                on_close=self.on_close,
                on_open=self.on_open
            )
            
            # 在新线程中运行WebSocket
            def run_websocket():
                self.ws.run_forever()
            
            import threading
            ws_thread = threading.Thread(target=run_websocket)
            ws_thread.daemon = True
            ws_thread.start()
            
            # 等待连接建立
            time.sleep(1)
            
            # 发送音频数据
            if self.ws and self.ws.sock and self.ws.sock.connected:
                # 将音频数据分块发送
                chunk_size = 1280  # 每次发送1280字节
                for i in range(0, len(audio_data), chunk_size):
                    chunk = audio_data[i:i + chunk_size]
                    
                    # 准备数据帧
                    if i + chunk_size >= len(audio_data):
                        # 最后一帧
                        frame = {
                            "data": {
                                "status": 2,  # 结束标识
                                "format": "audio/L16;rate=16000",
                                "encoding": "raw",
                                "audio": base64.b64encode(chunk).decode('utf-8')
                            }
                        }
                    else:
                        # 中间帧
                        frame = {
                            "data": {
                                "status": 1,  # 继续标识
                                "format": "audio/L16;rate=16000", 
                                "encoding": "raw",
                                "audio": base64.b64encode(chunk).decode('utf-8')
                            }
                        }
                    
                    self.ws.send(json.dumps(frame))
                    time.sleep(0.04)  # 控制发送速度
                
                logger.info(f"讯飞STT音频数据发送完成，总长度: {len(audio_data)} 字节")
                return True
            else:
                logger.error("讯飞STT WebSocket连接未建立")
                callback({
                    "success": False,
                    "error": "WebSocket连接未建立"
                })
                return False
                
        except Exception as e:
            logger.error(f"讯飞STT识别失败: {e}")
            callback({
                "success": False,
                "error": f"识别失败: {str(e)}"
            })
            return False

class AsyncXunfeiSTTClient:
    """异步版本的讯飞STT客户端"""
    
    def __init__(self, app_id: str, api_key: str, api_secret: str):
        self.sync_client = XunfeiSTTClient(app_id, api_key, api_secret)
        
    async def recognize_audio_async(self, audio_data: bytes) -> Dict[str, Any]:
        """异步识别音频"""
        result = {"success": False, "text": "", "error": ""}
        event = asyncio.Event()
        
        def callback(data):
            nonlocal result
            result.update(data)
            if data.get("is_final") or not data.get("success"):
                event.set()
        
        # 在线程池中运行同步识别
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None, 
            self.sync_client.recognize_audio, 
            audio_data, 
            callback
        )
        
        # 等待识别完成
        try:
            await asyncio.wait_for(event.wait(), timeout=30.0)
        except asyncio.TimeoutError:
            result = {
                "success": False,
                "error": "识别超时"
            }
        
        return result

# 测试函数
async def test_xunfei_stt():
    """测试讯飞STT功能"""
    # 使用您提供的credentials
    app_id = "69cc48b6"
    api_key = "0e7952171a936ebeb962426a7253f3d7"
    api_secret = "N2Y3YjlhZWEwNTQ3MzdmNmUyMDBiZGEz"
    
    client = AsyncXunfeiSTTClient(app_id, api_key, api_secret)
    
    # 生成测试音频数据（16kHz, 16bit, mono）
    import struct
    import math
    
    sample_rate = 16000
    duration = 2.0  # 2秒测试音频
    frequency = 440  # A4音符
    
    audio_data = []
    for i in range(int(sample_rate * duration)):
        t = i / sample_rate
        sample = int(0.3 * 32767 * math.sin(2 * math.pi * frequency * t))
        audio_data.extend(struct.pack('<h', sample))
    
    test_audio = bytes(audio_data)
    
    print("🎤 开始测试讯飞语音识别...")
    result = await client.recognize_audio_async(test_audio)
    
    if result["success"]:
        print(f"✅ 识别成功: {result['text']}")
    else:
        print(f"❌ 识别失败: {result['error']}")
    
    return result

if __name__ == "__main__":
    # 配置日志
    logging.basicConfig(level=logging.INFO)
    
    # 运行测试
    asyncio.run(test_xunfei_stt())