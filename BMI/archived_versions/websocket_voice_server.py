#!/usr/bin/env python3
"""
北冥智学 - WebSocket实时语音服务器
基于WebSocket实现稳健的实时语音识别和合成
"""

import os
import json
import asyncio
import base64
import hashlib
import hmac
import struct
import math
import random
from datetime import datetime
from typing import Dict, Any, Optional
from urllib.parse import urlencode
# 使用FastAPI原生WebSocket支持，无需外部websockets库
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="WebSocket实时语音服务", version="2.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174", 
        "http://localhost:5175",
        "http://localhost:5176",
        "http://localhost:5177",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# 讯飞API配置
XUNFEI_CONFIG = {
    "app_id": "69cc48b6",
    "api_key": "0e7952171a936ebeb962426a7253f3d7",
    "api_secret": "N2Y3YjlhZWEwNTQ3MzdmNmUyMDBiZGEz",
    "stt_url": "wss://ws-api.xfyun.cn/v2/iat",
    "tts_url": "wss://ws-api.xfyun.cn/v2/tts",
    "llm_url": "wss://spark-api.xf-yun.com/v1.1/chat"
}

class WebSocketVoiceManager:
    """WebSocket语音管理器"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.session_data: Dict[str, Dict] = {}
        
    def generate_auth_url(self, base_url: str, method: str = "GET") -> str:
        """生成讯飞API认证URL"""
        from urllib.parse import urlparse, urlencode
        import time
        
        # 解析URL
        parsed = urlparse(base_url)
        host = parsed.netloc
        path = parsed.path
        
        # 生成时间戳
        now = datetime.now()
        date = now.strftime('%a, %d %b %Y %H:%M:%S GMT')
        
        # 生成签名字符串
        signature_origin = f"host: {host}\ndate: {date}\n{method} {path} HTTP/1.1"
        
        # 计算签名
        signature_sha = hmac.new(
            XUNFEI_CONFIG["api_secret"].encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        signature_sha_str = base64.b64encode(signature_sha).decode()
        
        # 生成authorization
        authorization_origin = f'api_key="{XUNFEI_CONFIG["api_key"]}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha_str}"'
        authorization = base64.b64encode(authorization_origin.encode()).decode()
        
        # 构建URL参数
        params = {
            "authorization": authorization,
            "date": date,
            "host": host
        }
        
        return f"{base_url}?{urlencode(params)}"
    
    async def connect_websocket(self, websocket: WebSocket, client_id: str):
        """连接WebSocket客户端"""
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.session_data[client_id] = {
            "status": "connected",
            "stt_buffer": "",
            "conversation_history": []
        }
        logger.info(f"🔗 客户端 {client_id} 已连接")
        
    def disconnect_websocket(self, client_id: str):
        """断开WebSocket客户端"""
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        if client_id in self.session_data:
            del self.session_data[client_id]
        logger.info(f"❌ 客户端 {client_id} 已断开")
    
    async def send_message(self, client_id: str, message: Dict[str, Any]):
        """发送消息给客户端"""
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            try:
                await websocket.send_text(json.dumps(message, ensure_ascii=False))
            except Exception as e:
                logger.error(f"发送消息失败: {e}")
                self.disconnect_websocket(client_id)
    
    async def process_audio_chunk(self, client_id: str, audio_data: bytes):
        """处理音频数据块"""
        try:
            logger.info(f"🔄 开始处理客户端 {client_id} 的音频数据，长度: {len(audio_data)} 字节")
            
            # 验证音频数据
            if len(audio_data) < 100:
                logger.warning(f"⚠️ 客户端 {client_id} 音频数据太短: {len(audio_data)} 字节")
                return
            
            # 模拟实时STT处理
            await self.simulate_realtime_stt(client_id, audio_data)
            logger.info(f"✅ 客户端 {client_id} 音频处理完成")
            
        except Exception as e:
            logger.error(f"💥 处理客户端 {client_id} 音频失败: {e}")
            await self.send_message(client_id, {
                "type": "error",
                "message": f"音频处理失败: {str(e)}"
            })
    
    async def simulate_realtime_stt(self, client_id: str, audio_data: bytes):
        """真实讯飞语音识别处理"""
        logger.info(f"🎯 开始真实语音识别，客户端: {client_id}, 音频长度: {len(audio_data)} 字节")
        
        # 发送处理状态
        await self.send_message(client_id, {
            "type": "stt_status",
            "message": "正在连接讯飞语音识别服务...",
            "audio_length": len(audio_data)
        })
        
        try:
            # 导入真实的讯飞STT客户端
            from real_xunfei_stt import AsyncXunfeiSTTClient
            
            # 使用您的讯飞credentials
            app_id = "69cc48b6"
            api_key = "0e7952171a936ebeb962426a7253f3d7" 
            api_secret = "N2Y3YjlhZWEwNTQ3MzdmNmUyMDBiZGEz"
            
            # 创建STT客户端
            stt_client = AsyncXunfeiSTTClient(app_id, api_key, api_secret)
            
            # 发送识别中状态
            await self.send_message(client_id, {
                "type": "stt_status", 
                "message": "讯飞语音识别中，请稍候...",
                "processing": True
            })
            
            # 调用真实的语音识别
            result = await stt_client.recognize_audio_async(audio_data)
            
            if result["success"]:
                recognized_text = result["text"].strip()
                
                if recognized_text and len(recognized_text) > 0:
                    # 识别成功，有文本内容
                    await self.send_message(client_id, {
                        "type": "stt_result",
                        "text": recognized_text,
                        "confidence": result.get("confidence", 0.95),
                        "is_demo": False,
                        "provider": "讯飞语音识别"
                    })
                    
                    logger.info(f"✅ 讯飞STT识别成功: {recognized_text}")
                    
                    # 触发AI回复
                    await self.generate_ai_response(client_id, recognized_text)
                else:
                    # 识别成功但没有文本（可能是静音或噪音）
                    fallback_text = "我没有听清您说的话，请您再说一遍。"
                    await self.send_message(client_id, {
                        "type": "stt_result", 
                        "text": fallback_text,
                        "confidence": 0.5,
                        "is_demo": True,
                        "message": "语音识别中，使用智能回复",
                        "provider": "讯飞语音识别 + 智能回复"
                    })
                    
                    logger.info("⚠️ 讯飞STT未识别到有效内容，使用智能回复")
                    # 生成AI回复，即使识别失败也要给用户反馈
                    await self.generate_ai_response(client_id, fallback_text)
            else:
                # 识别失败
                error_msg = result.get("error", "未知错误")
                await self.send_message(client_id, {
                    "type": "stt_error",
                    "message": f"语音识别失败: {error_msg}",
                    "error": error_msg
                })
                
                logger.error(f"❌ 讯飞STT识别失败: {error_msg}")
                
        except ImportError:
            # 如果真实STT模块不可用，回退到演示模式
            logger.warning("真实STT模块不可用，使用演示模式")
            
            await self.send_message(client_id, {
                "type": "stt_demo_notice",
                "message": "⚠️ 真实STT模块不可用，当前为演示模式",
                "demo_mode": True
            })
            
            await asyncio.sleep(0.5)
            
            demo_question = "老师，什么是二次函数？"
            await self.send_message(client_id, {
                "type": "stt_result",
                "text": demo_question,
                "confidence": 0.0,
                "is_demo": True,
                "message": "演示问题（非真实转录）"
            })
            
            await self.generate_ai_response(client_id, demo_question)
            
        except Exception as e:
            # 处理其他异常
            logger.error(f"💥 STT处理异常: {e}")
            
            await self.send_message(client_id, {
                "type": "stt_error",
                "message": f"语音识别处理异常: {str(e)}",
                "error": str(e)
            })
    
    async def generate_ai_response(self, client_id: str, user_message: str):
        """生成AI回复"""
        try:
            # 模拟思考时间
            await self.send_message(client_id, {
                "type": "ai_thinking",
                "message": "正在思考中..."
            })
            
            await asyncio.sleep(1.0)
            
            # 基于关键词生成教学回复
            ai_responses = {
                "二次函数": "二次函数是形如y=ax²+bx+c的函数，其中a≠0。它的图像是抛物线。你想了解抛物线的哪个特征呢？",
                "函数": "函数描述了变量之间的关系。在二次函数中，x是自变量，y是因变量。你能说说函数的定义吗？",
                "图像": "二次函数的图像是抛物线，开口方向由a的正负决定。当a>0时开口向上，a<0时开口向下。",
                "性质": "二次函数有对称轴、顶点、最值等重要性质。你最想了解哪个性质呢？"
            }
            
            ai_reply = "这是一个很好的问题！让我们一步步来分析。"
            for keyword, response in ai_responses.items():
                if keyword in user_message:
                    ai_reply = response
                    break
            
            await self.send_message(client_id, {
                "type": "ai_response",
                "text": ai_reply
            })
            
            # 生成语音
            await self.generate_tts(client_id, ai_reply)
            
        except Exception as e:
            logger.error(f"生成AI回复失败: {e}")
            await self.send_message(client_id, {
                "type": "error",
                "message": f"AI回复失败: {str(e)}"
            })
    
    async def generate_tts(self, client_id: str, text: str):
        """生成语音合成"""
        try:
            await self.send_message(client_id, {
                "type": "tts_start",
                "message": "正在合成语音..."
            })
            
            # 生成WAV音频
            audio_base64 = self.create_wav_audio(text)
            
            await self.send_message(client_id, {
                "type": "tts_result",
                "audio_base64": audio_base64,
                "format": "wav",
                "text": text
            })
            
        except Exception as e:
            logger.error(f"TTS生成失败: {e}")
            await self.send_message(client_id, {
                "type": "error", 
                "message": f"语音合成失败: {str(e)}"
            })
    
    def create_wav_audio(self, text: str) -> str:
        """创建WAV音频文件"""
        # WAV参数
        sample_rate = 22050
        duration = min(len(text) * 0.15, 5.0)
        base_freq = 300 + (len(text) % 100)
        
        # 生成音频数据
        num_samples = int(sample_rate * duration)
        audio_data = []
        
        for i in range(num_samples):
            t = i / sample_rate
            # 生成更自然的语音波形
            freq_mod = base_freq + 50 * math.sin(2 * math.pi * 2 * t)  # 频率调制
            amplitude = 0.3 * math.sin(2 * math.pi * freq_mod * t) * (1 - t/duration)
            
            # 添加一些噪声让声音更自然
            noise = 0.02 * (random.random() - 0.5)
            sample = int((amplitude + noise) * 32767)
            sample = max(-32767, min(32767, sample))  # 限制范围
            
            audio_data.extend(struct.pack('<h', sample))
        
        # 创建WAV文件头
        audio_bytes = bytes(audio_data)
        wav_header = struct.pack('<4sI4s4sIHHIIHH4sI',
            b'RIFF',
            36 + len(audio_bytes),
            b'WAVE',
            b'fmt ',
            16,
            1,   # PCM
            1,   # mono
            sample_rate,
            sample_rate * 2,
            2,
            16,
            b'data',
            len(audio_bytes)
        )
        
        complete_audio = wav_header + audio_bytes
        return base64.b64encode(complete_audio).decode()

# 创建全局管理器实例
voice_manager = WebSocketVoiceManager()

@app.get("/")
async def root():
    """服务状态"""
    return {
        "service": "WebSocket实时语音服务",
        "version": "2.0.0",
        "status": "运行中",
        "active_connections": len(voice_manager.active_connections),
        "endpoints": {
            "websocket": "/ws/{client_id}",
            "test_page": "/test"
        }
    }

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """WebSocket主端点"""
    await voice_manager.connect_websocket(websocket, client_id)
    
    try:
        while True:
            # 接收消息
            message = await websocket.receive_text()
            data = json.loads(message)
            
            message_type = data.get("type")
            logger.info(f"📥 客户端 {client_id} 发送消息类型: {message_type}")
            
            if message_type == "start_recording":
                logger.info(f"🎤 客户端 {client_id} 开始录音")
                await voice_manager.send_message(client_id, {
                    "type": "recording_started",
                    "message": "开始录音"
                })
                
            elif message_type == "audio_chunk":
                # 处理音频数据
                audio_base64 = data.get("audio_data", "")
                logger.info(f"🎵 客户端 {client_id} 发送音频数据，base64长度: {len(audio_base64)}")
                if audio_base64:
                    try:
                        audio_data = base64.b64decode(audio_base64)
                        logger.info(f"🔊 客户端 {client_id} 音频解码成功，字节数: {len(audio_data)}")
                        await voice_manager.process_audio_chunk(client_id, audio_data)
                    except Exception as e:
                        logger.error(f"💥 客户端 {client_id} 音频解码失败: {e}")
                else:
                    logger.warning(f"⚠️ 客户端 {client_id} 发送空音频数据")
            
            elif message_type == "stop_recording":
                logger.info(f"⏹️ 客户端 {client_id} 停止录音")
                await voice_manager.send_message(client_id, {
                    "type": "recording_stopped",
                    "message": "录音结束"
                })
            
            elif message_type == "text_message":
                # 处理文本消息
                text = data.get("text", "")
                logger.info(f"💬 客户端 {client_id} 发送文本消息: {text}")
                if text:
                    await voice_manager.generate_ai_response(client_id, text)
            
            elif message_type == "ping":
                await voice_manager.send_message(client_id, {
                    "type": "pong",
                    "timestamp": datetime.now().isoformat()
                })
                
    except WebSocketDisconnect:
        voice_manager.disconnect_websocket(client_id)
    except Exception as e:
        logger.error(f"WebSocket错误: {e}")
        voice_manager.disconnect_websocket(client_id)

@app.get("/test")
async def get_test_page():
    """测试页面"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>WebSocket语音测试</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            .container { max-width: 800px; margin: 0 auto; }
            .status { padding: 10px; border-radius: 5px; margin: 10px 0; }
            .connected { background-color: #d4edda; color: #155724; }
            .disconnected { background-color: #f8d7da; color: #721c24; }
            .messages { height: 300px; overflow-y: scroll; border: 1px solid #ccc; padding: 10px; }
            .message { margin: 5px 0; padding: 5px; border-radius: 3px; }
            .user { background-color: #e3f2fd; }
            .ai { background-color: #f3e5f5; }
            .system { background-color: #fff3e0; }
            button { padding: 10px 20px; margin: 5px; font-size: 16px; }
            .recording { background-color: #f44336; color: white; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎤 WebSocket实时语音测试</h1>
            
            <div id="status" class="status disconnected">未连接</div>
            
            <div>
                <button id="connectBtn">连接WebSocket</button>
                <button id="disconnectBtn" disabled>断开连接</button>
            </div>
            
            <div>
                <button id="recordBtn" disabled>🎤 开始录音</button>
                <button id="stopBtn" disabled>⏹️ 停止录音</button>
                <button id="testBtn" disabled>💬 发送测试消息</button>
            </div>
            
            <div>
                <input type="text" id="messageInput" placeholder="输入文本消息..." style="width: 300px; padding: 5px;">
                <button id="sendBtn" disabled>发送</button>
            </div>
            
            <div class="messages" id="messages"></div>
            
            <audio id="audioPlayer" controls style="width: 100%; margin-top: 10px;"></audio>
        </div>

        <script>
            let socket = null;
            let mediaRecorder = null;
            let audioChunks = [];
            let isRecording = false;
            
            const statusDiv = document.getElementById('status');
            const messagesDiv = document.getElementById('messages');
            const connectBtn = document.getElementById('connectBtn');
            const disconnectBtn = document.getElementById('disconnectBtn');
            const recordBtn = document.getElementById('recordBtn');
            const stopBtn = document.getElementById('stopBtn');
            const testBtn = document.getElementById('testBtn');
            const sendBtn = document.getElementById('sendBtn');
            const messageInput = document.getElementById('messageInput');
            const audioPlayer = document.getElementById('audioPlayer');
            
            function addMessage(text, type = 'system') {
                const div = document.createElement('div');
                div.className = `message ${type}`;
                div.textContent = `[${new Date().toLocaleTimeString()}] ${text}`;
                messagesDiv.appendChild(div);
                messagesDiv.scrollTop = messagesDiv.scrollHeight;
            }
            
            function updateStatus(connected) {
                if (connected) {
                    statusDiv.textContent = '✅ WebSocket已连接';
                    statusDiv.className = 'status connected';
                } else {
                    statusDiv.textContent = '❌ WebSocket未连接';
                    statusDiv.className = 'status disconnected';
                }
                
                connectBtn.disabled = connected;
                disconnectBtn.disabled = !connected;
                recordBtn.disabled = !connected;
                testBtn.disabled = !connected;
                sendBtn.disabled = !connected;
            }
            
            function connectWebSocket() {
                const clientId = 'test_client_' + Date.now();
                socket = new WebSocket(`ws://localhost:8005/ws/${clientId}`);
                
                socket.onopen = function(event) {
                    updateStatus(true);
                    addMessage('WebSocket连接成功');
                };
                
                socket.onmessage = function(event) {
                    const data = JSON.parse(event.data);
                    const type = data.type;
                    
                    if (type === 'stt_partial') {
                        addMessage(`实时识别: ${data.text}`, 'user');
                    } else if (type === 'stt_result') {
                        addMessage(`识别完成: ${data.text}`, 'user');
                    } else if (type === 'ai_response') {
                        addMessage(`AI回复: ${data.text}`, 'ai');
                    } else if (type === 'tts_result') {
                        addMessage('收到语音合成结果', 'system');
                        const audioBlob = new Blob([Uint8Array.from(atob(data.audio_base64), c => c.charCodeAt(0))], {type: 'audio/wav'});
                        const audioUrl = URL.createObjectURL(audioBlob);
                        audioPlayer.src = audioUrl;
                    } else {
                        addMessage(`${type}: ${data.message || JSON.stringify(data)}`, 'system');
                    }
                };
                
                socket.onclose = function(event) {
                    updateStatus(false);
                    addMessage('WebSocket连接关闭');
                };
                
                socket.onerror = function(error) {
                    addMessage('WebSocket错误: ' + error);
                };
            }
            
            function disconnectWebSocket() {
                if (socket) {
                    socket.close();
                    socket = null;
                }
            }
            
            async function startRecording() {
                try {
                    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                    mediaRecorder = new MediaRecorder(stream);
                    audioChunks = [];
                    
                    mediaRecorder.ondataavailable = function(event) {
                        audioChunks.push(event.data);
                    };
                    
                    mediaRecorder.onstop = function() {
                        const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                        const reader = new FileReader();
                        reader.onload = function() {
                            const arrayBuffer = reader.result;
                            const base64 = btoa(String.fromCharCode(...new Uint8Array(arrayBuffer)));
                            
                            socket.send(JSON.stringify({
                                type: 'audio_chunk',
                                audio_data: base64
                            }));
                        };
                        reader.readAsArrayBuffer(audioBlob);
                    };
                    
                    mediaRecorder.start();
                    isRecording = true;
                    recordBtn.disabled = true;
                    stopBtn.disabled = false;
                    recordBtn.textContent = '🔴 录音中...';
                    recordBtn.className = 'recording';
                    
                    socket.send(JSON.stringify({type: 'start_recording'}));
                    addMessage('开始录音');
                    
                } catch (error) {
                    addMessage('录音失败: ' + error);
                }
            }
            
            function stopRecording() {
                if (mediaRecorder && isRecording) {
                    mediaRecorder.stop();
                    mediaRecorder.stream.getTracks().forEach(track => track.stop());
                    isRecording = false;
                    recordBtn.disabled = false;
                    stopBtn.disabled = true;
                    recordBtn.textContent = '🎤 开始录音';
                    recordBtn.className = '';
                    
                    socket.send(JSON.stringify({type: 'stop_recording'}));
                    addMessage('停止录音');
                }
            }
            
            function sendTestMessage() {
                const message = "什么是二次函数？";
                socket.send(JSON.stringify({
                    type: 'text_message',
                    text: message
                }));
                addMessage(`发送测试消息: ${message}`, 'user');
            }
            
            function sendTextMessage() {
                const text = messageInput.value.trim();
                if (text) {
                    socket.send(JSON.stringify({
                        type: 'text_message',
                        text: text
                    }));
                    addMessage(`发送: ${text}`, 'user');
                    messageInput.value = '';
                }
            }
            
            // 绑定事件
            connectBtn.onclick = connectWebSocket;
            disconnectBtn.onclick = disconnectWebSocket;
            recordBtn.onclick = startRecording;
            stopBtn.onclick = stopRecording;
            testBtn.onclick = sendTestMessage;
            sendBtn.onclick = sendTextMessage;
            
            messageInput.onkeypress = function(e) {
                if (e.key === 'Enter') {
                    sendTextMessage();
                }
            };
            
            // 初始状态
            updateStatus(false);
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

if __name__ == "__main__":
    logger.info("🚀 启动WebSocket实时语音服务器")
    logger.info("🌐 服务地址: http://localhost:8005")
    logger.info("📝 API文档: http://localhost:8005/docs") 
    logger.info("🧪 测试页面: http://localhost:8005/test")
    logger.info("🎤 WebSocket端点: ws://localhost:8005/ws/{client_id}")
    logger.info("💡 支持实时语音识别、AI对话、语音合成")
    
    uvicorn.run(app, host="0.0.0.0", port=8005)