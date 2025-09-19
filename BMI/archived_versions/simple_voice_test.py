#!/usr/bin/env python3
"""
最简化的语音测试服务 - 快速诊断问题
"""

import asyncio
import base64
import json
import logging
import os
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import uvicorn

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="简化语音测试")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "简化语音测试服务运行中", "status": "ok"}

@app.get("/simple-test")
async def simple_test():
    """超简化的测试页面"""
    return HTMLResponse(content="""
<!DOCTYPE html>
<html>
<head>
    <title>语音测试 - 简化版</title>
    <meta charset="utf-8">
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        button { padding: 15px; margin: 10px; border: none; border-radius: 5px; font-size: 16px; cursor: pointer; }
        .record { background: #4CAF50; color: white; }
        .stop { background: #f44336; color: white; }
        .logs { background: #f5f5f5; padding: 20px; border-radius: 5px; height: 400px; overflow-y: auto; }
    </style>
</head>
<body>
    <h1>🎤 语音测试 - 简化版</h1>
    <p>这个版本只测试基本的录音和数据传输功能</p>
    
    <button id="connectBtn" onclick="connect()">连接WebSocket</button>
    <button id="recordBtn" class="record" onclick="toggleRecording()" disabled>开始录音</button>
    <button onclick="clearLogs()">清空日志</button>
    
    <div id="logs" class="logs"></div>

    <script>
        let ws = null;
        let mediaRecorder = null;
        let audioChunks = [];
        let isRecording = false;
        let clientId = 'test_' + Date.now();

        function log(message) {
            const logs = document.getElementById('logs');
            const time = new Date().toLocaleTimeString();
            logs.innerHTML += `[${time}] ${message}\\n`;
            logs.scrollTop = logs.scrollHeight;
        }

        function connect() {
            if (ws) {
                ws.close();
                return;
            }

            log('🔗 正在连接WebSocket...');
            ws = new WebSocket(`ws://localhost:8009/ws/${clientId}`);
            
            ws.onopen = () => {
                log('✅ WebSocket连接成功');
                document.getElementById('connectBtn').textContent = '断开连接';
                document.getElementById('recordBtn').disabled = false;
            };
            
            ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    log(`📨 收到消息: ${JSON.stringify(data)}`);
                } catch (e) {
                    log(`📨 收到文本消息: ${event.data}`);
                }
            };
            
            ws.onclose = () => {
                log('❌ WebSocket连接关闭');
                ws = null;
                document.getElementById('connectBtn').textContent = '连接WebSocket';
                document.getElementById('recordBtn').disabled = true;
            };
            
            ws.onerror = (error) => {
                log(`❌ WebSocket错误: ${error}`);
            };
        }

        async function toggleRecording() {
            if (!isRecording) {
                await startRecording();
            } else {
                stopRecording();
            }
        }

        async function startRecording() {
            try {
                log('🎤 请求麦克风权限...');
                const stream = await navigator.mediaDevices.getUserMedia({ 
                    audio: {
                        sampleRate: 16000,
                        channelCount: 1,
                        echoCancellation: true,
                        noiseSuppression: true
                    }
                });
                
                log('✅ 麦克风权限获取成功');
                
                mediaRecorder = new MediaRecorder(stream, {
                    mimeType: 'audio/webm;codecs=opus'
                });
                
                audioChunks = [];
                
                mediaRecorder.ondataavailable = (event) => {
                    if (event.data.size > 0) {
                        audioChunks.push(event.data);
                        log(`📦 音频数据块: ${event.data.size} 字节`);
                    }
                };
                
                mediaRecorder.onstop = () => {
                    log('⏹️ 录音停止，处理音频数据...');
                    const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                    log(`🎵 音频总大小: ${audioBlob.size} 字节`);
                    sendAudio(audioBlob);
                    stream.getTracks().forEach(track => track.stop());
                };
                
                mediaRecorder.onerror = (event) => {
                    log(`❌ 录音错误: ${event.error}`);
                };
                
                mediaRecorder.start(1000); // 每秒收集数据
                isRecording = true;
                
                document.getElementById('recordBtn').textContent = '停止录音';
                document.getElementById('recordBtn').className = 'stop';
                
                log('🎤 开始录音...');
                
            } catch (error) {
                log(`❌ 录音启动失败: ${error.message}`);
            }
        }

        function stopRecording() {
            if (mediaRecorder && isRecording) {
                mediaRecorder.stop();
                isRecording = false;
                
                document.getElementById('recordBtn').textContent = '开始录音';
                document.getElementById('recordBtn').className = 'record';
            }
        }

        function sendAudio(audioBlob) {
            if (!ws) {
                log('❌ WebSocket未连接');
                return;
            }
            
            const reader = new FileReader();
            reader.onload = () => {
                const arrayBuffer = reader.result;
                const base64 = btoa(String.fromCharCode(...new Uint8Array(arrayBuffer)));
                
                log(`📤 发送音频数据: ${audioBlob.size} 字节 (base64: ${base64.length} 字符)`);
                
                ws.send(JSON.stringify({
                    type: 'audio_test',
                    audio_base64: base64,
                    format: 'webm',
                    size: audioBlob.size
                }));
            };
            
            reader.onerror = (error) => {
                log(`❌ 文件读取失败: ${error}`);
            };
            
            reader.readAsArrayBuffer(audioBlob);
        }

        function clearLogs() {
            document.getElementById('logs').innerHTML = '';
        }
    </script>
</body>
</html>
    """)

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """简化的WebSocket端点 - 只测试数据传输"""
    await websocket.accept()
    logger.info(f"🔗 客户端 {client_id} 已连接")
    
    try:
        while True:
            data = await websocket.receive_text()
            logger.info(f"📨 收到数据: {len(data)} 字符")
            
            try:
                message = json.loads(data)
                logger.info(f"📋 消息类型: {message.get('type')}")
                
                if message["type"] == "audio_test":
                    audio_base64 = message.get("audio_base64", "")
                    audio_format = message.get("format", "unknown")
                    audio_size = message.get("size", 0)
                    
                    logger.info(f"🎵 音频数据: {audio_size} 字节, 格式: {audio_format}, base64长度: {len(audio_base64)}")
                    
                    # 测试解码
                    try:
                        audio_data = base64.b64decode(audio_base64)
                        logger.info(f"✅ base64解码成功: {len(audio_data)} 字节")
                        
                        # 发送成功回复
                        await websocket.send_text(json.dumps({
                            "type": "test_result",
                            "success": True,
                            "message": f"音频数据接收成功: {len(audio_data)} 字节",
                            "original_size": audio_size,
                            "decoded_size": len(audio_data)
                        }))
                        
                    except Exception as decode_error:
                        logger.error(f"❌ base64解码失败: {decode_error}")
                        await websocket.send_text(json.dumps({
                            "type": "test_result",
                            "success": False,
                            "message": f"base64解码失败: {decode_error}"
                        }))
                        
            except json.JSONDecodeError as json_error:
                logger.error(f"❌ JSON解析失败: {json_error}")
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": f"JSON解析失败: {json_error}"
                }))
                
    except Exception as e:
        logger.error(f"❌ WebSocket错误: {e}")
    finally:
        logger.info(f"❌ 客户端 {client_id} 已断开")

if __name__ == "__main__":
    logger.info("🚀 启动简化语音测试服务")
    logger.info("🌐 测试地址: http://localhost:8009/simple-test")
    logger.info("📝 这个版本只测试:")
    logger.info("   ✅ 麦克风权限获取")
    logger.info("   ✅ 音频录制")
    logger.info("   ✅ WebSocket数据传输")
    logger.info("   ✅ base64编解码")
    logger.info("")
    logger.info("🔍 如果这个版本工作正常，问题在STT处理")
    logger.info("🔍 如果这个版本也失败，问题在基础录音功能")
    
    uvicorn.run(app, host="0.0.0.0", port=8009)