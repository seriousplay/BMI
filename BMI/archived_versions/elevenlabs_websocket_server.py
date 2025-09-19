#!/usr/bin/env python3
"""
北冥智学 - ElevenLabs WebSocket语音服务器
回退到稳定的ElevenLabs方案，支持WebSocket实时语音对话
"""

import asyncio
import base64
import json
import logging
import os
import tempfile
import uuid
from typing import Dict, Any, Optional
import aiohttp
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
import speech_recognition as sr
from pydub import AudioSegment
from pydub.playback import play
import io

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="ElevenLabs WebSocket语音服务")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 加载环境变量（支持.env文件）
def load_env_config():
    """加载环境配置"""
    # 尝试从.env.elevenlabs文件加载
    env_files = [".env.elevenlabs", ".env"]
    for env_file in env_files:
        if os.path.exists(env_file):
            logger.info(f"📋 加载配置文件: {env_file}")
            with open(env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key.strip()] = value.strip()
            break

load_env_config()

# ElevenLabs配置
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "EXAVITQu4vr4xnSDxMaL")  # Sarah voice (支持中文)

# 验证API密钥
if not ELEVENLABS_API_KEY:
    logger.warning("⚠️ ElevenLabs API密钥未配置，TTS功能将不可用。")
    logger.info("💡 获取API密钥: https://elevenlabs.io/app/developers/api-keys")
    logger.info("🔧 配置方法: 创建 .env.elevenlabs 文件或设置环境变量")
else:
    logger.info(f"✅ ElevenLabs API密钥已配置: {ELEVENLABS_API_KEY[:8]}...")
    logger.info(f"🎤 默认语音ID: {ELEVENLABS_VOICE_ID}")

# 连接管理器
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"🔗 客户端 {client_id} 已连接")

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"❌ 客户端 {client_id} 已断开")

    async def send_message(self, client_id: str, message: dict):
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"发送消息失败: {e}")
                self.disconnect(client_id)

manager = ConnectionManager()

class ElevenLabsSTT:
    """使用ElevenLabs和Google Speech Recognition的混合STT实现"""
    
    def __init__(self, api_key: str = None, fallback_to_google: bool = True):
        self.api_key = api_key
        self.fallback_to_google = fallback_to_google
        self.base_url = "https://api.elevenlabs.io/v1"
        
        # 初始化Google Speech Recognition作为备选
        if self.fallback_to_google:
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 300
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.pause_threshold = 0.8
            self.recognizer.operation_timeout = 5
        
    async def transcribe_audio(self, audio_data: bytes) -> str:
        """转录音频为文字，优先使用ElevenLabs，失败后回退到Google"""
        logger.info(f"🎤 开始STT转录: {len(audio_data)} 字节")
        
        # 尝试ElevenLabs STT
        if self.api_key:
            try:
                text = await self._transcribe_with_elevenlabs(audio_data)
                if text:
                    logger.info(f"✅ ElevenLabs STT成功: {text}")
                    return text
            except Exception as e:
                logger.warning(f"⚠️ ElevenLabs STT失败: {e}，尝试备选方案")
        
        # 如果没有API密钥或ElevenLabs失败，使用Google
        if self.fallback_to_google:
            try:
                text = await self._transcribe_with_google(audio_data)
                if text:
                    logger.info(f"✅ Google STT成功: {text}")
                    return text
            except Exception as e:
                logger.error(f"❌ Google STT也失败: {e}")
        
        logger.error("❌ 所有STT服务都不可用")
        return ""
    
    async def _transcribe_with_elevenlabs(self, audio_data: bytes) -> str:
        """使用ElevenLabs STT API"""
        try:
            logger.info(f"🎬 尝试ElevenLabs STT，数据大小: {len(audio_data)} 字节")
            
            url = f"{self.base_url}/speech-to-text"
            
            # 先转换为WAV格式（ElevenLabs推荐）
            try:
                audio_segment = AudioSegment.from_file(io.BytesIO(audio_data), format="webm")
                wav_io = io.BytesIO()
                audio_segment.export(wav_io, format="wav")
                processed_audio = wav_io.getvalue()
                logger.info(f"🔄 音频转换成功: WebM -> WAV ({len(processed_audio)} 字节)")
            except Exception as convert_error:
                logger.warning(f"⚠️ 音频转换失败: {convert_error}，使用原始数据")
                processed_audio = audio_data
            
            # 准备文件数据
            files = {
                'file': ('recording.wav', processed_audio, 'audio/wav')
            }
            
            data = {
                'model_id': 'eleven_multilingual_v2',
                'language_code': 'zh',
                'temperature': 0.0,
                'temperature_increment': 0.2
            }
            
            headers = {
                "xi-api-key": self.api_key
            }
            
            logger.info(f"🚀 发送请求到 ElevenLabs STT API...")
            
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
                        try:
                            result = await response.json()
                            text = result.get('text', '').strip()
                            if text:
                                logger.info(f"✅ ElevenLabs STT 成功: '{text}'")
                                return text
                            else:
                                logger.warning("⚠️ ElevenLabs STT 返回空结果")
                                return ""
                        except Exception as json_error:
                            logger.error(f"❌ ElevenLabs STT JSON解析错误: {json_error}")
                            logger.error(f"原始响应: {response_text}")
                            raise Exception(f"JSON解析错误: {json_error}")
                    elif response.status == 401:
                        logger.error("❌ ElevenLabs API 密钥无效或无权限")
                        raise Exception(f"API密钥错误: {response_text}")
                    elif response.status == 402:
                        logger.error("❌ ElevenLabs API 配额不足")
                        raise Exception(f"API配额不足: {response_text}")
                    elif response.status == 422:
                        logger.error("❌ 音频格式不支持或无效")
                        raise Exception(f"音频格式错误: {response_text}")
                    else:
                        logger.error(f"❌ ElevenLabs STT API 错误 {response.status}: {response_text}")
                        raise Exception(f"ElevenLabs STT API错误 {response.status}: {response_text}")
                        
        except Exception as e:
            logger.error(f"❌ ElevenLabs STT 异常: {e}")
            raise e
    
    async def _transcribe_with_google(self, audio_data: bytes) -> str:
        """使用Google Speech Recognition作为备选"""
        try:
            logger.info(f"📽️ 尝试Google STT，原始数据: {len(audio_data)} 字节")
            
            # 将音频数据转换为AudioSegment
            # 先尝试作为WebM格式读取
            try:
                audio_segment = AudioSegment.from_file(io.BytesIO(audio_data), format="webm")
                logger.info(f"✅ 成功解析WebM格式: {len(audio_segment)}ms, {audio_segment.frame_rate}Hz")
            except Exception as webm_error:
                logger.warning(f"⚠️ WebM解析失败: {webm_error}，尝试其他格式")
                # 尝试其他格式
                try:
                    audio_segment = AudioSegment.from_file(io.BytesIO(audio_data))
                    logger.info(f"✅ 成功解析音频: {len(audio_segment)}ms, {audio_segment.frame_rate}Hz")
                except Exception as general_error:
                    logger.error(f"❌ 无法解析音频数据: {general_error}")
                    raise Exception(f"音频格式不支持: {general_error}")
            
            # 检查音频长度
            if len(audio_segment) < 100:  # 小于100ms
                logger.warning("⚠️ 音频太短，可能无法识别")
                return ""
            
            # 音频预处理
            # 转换为单声道，16kHz，提高识别准确率
            audio_segment = audio_segment.set_channels(1)
            audio_segment = audio_segment.set_frame_rate(16000)
            logger.info(f"🔊 音频预处理完成: {len(audio_segment)}ms, {audio_segment.frame_rate}Hz, {audio_segment.channels}声道")
            
            # 转换为WAV格式
            wav_io = io.BytesIO()
            audio_segment.export(wav_io, format="wav")
            wav_io.seek(0)
            wav_size = wav_io.getbuffer().nbytes
            logger.info(f"🎧 WAV转换完成: {wav_size} 字节")
            
            # 使用speech_recognition进行转录
            with sr.AudioFile(wav_io) as source:
                # 调整环境噪音
                self.recognizer.adjust_for_ambient_noise(source, duration=0.2)
                audio = self.recognizer.record(source)
                logger.info(f"🎤 音频记录完成，开始识别...")
            
            # 进行识别
            text = self.recognizer.recognize_google(audio, language='zh-CN')
            logger.info(f"✅ Google STT识别成功: '{text}'")
            return text
            
        except sr.UnknownValueError:
            logger.warning("⚠️ Google STT: 无法识别音频内容（可能是噪音或无语音）")
            return ""
        except sr.RequestError as e:
            logger.error(f"❌ Google STT网络错误: {e}")
            raise Exception(f"Google STT服务错误: {e}")
        except Exception as e:
            logger.error(f"❌ Google STT异常: {e}")
            raise Exception(f"Google STT异常: {e}")

class ElevenLabsTTS:
    """ElevenLabs TTS实现"""
    
    def __init__(self, api_key: str, voice_id: str):
        self.api_key = api_key
        self.voice_id = voice_id
        self.base_url = "https://api.elevenlabs.io/v1"
        
    async def synthesize_speech(self, text: str) -> Optional[bytes]:
        """将文本转换为语音"""
        try:
            logger.info(f"🔊 开始TTS合成: {text[:50]}...")
            
            url = f"{self.base_url}/text-to-speech/{self.voice_id}"
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": self.api_key
            }
            
            data = {
                "text": text,
                "model_id": "eleven_multilingual_v2",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.5,
                    "style": 0.5,
                    "use_speaker_boost": True
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data, headers=headers) as response:
                    if response.status == 200:
                        audio_data = await response.read()
                        logger.info(f"✅ TTS合成成功: {len(audio_data)} 字节")
                        return audio_data
                    else:
                        error_text = await response.text()
                        logger.error(f"❌ TTS失败 {response.status}: {error_text}")
                        return None
                        
        except Exception as e:
            logger.error(f"❌ TTS异常: {e}")
            return None

# 初始化服务
stt_service = ElevenLabsSTT(api_key=ELEVENLABS_API_KEY, fallback_to_google=True)
tts_service = ElevenLabsTTS(ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID) if ELEVENLABS_API_KEY else None

@app.get("/")
async def root():
    return {
        "service": "ElevenLabs WebSocket语音服务",
        "version": "1.0.0",
        "status": "运行中",
        "endpoints": {
            "websocket": "/ws/{client_id}",
            "test": "/test"
        }
    }

@app.get("/test")
async def test_page():
    """测试页面"""
    return HTMLResponse(content="""
<!DOCTYPE html>
<html>
<head>
    <title>ElevenLabs语音测试</title>
    <meta charset="utf-8">
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
        .container { background: rgba(255,255,255,0.1); padding: 30px; border-radius: 15px; max-width: 800px; margin: 0 auto; }
        h1 { text-align: center; margin-bottom: 30px; }
        .controls { text-align: center; margin: 20px 0; }
        button { padding: 15px 30px; margin: 10px; border: none; border-radius: 8px; font-size: 16px; cursor: pointer; }
        .record-btn { background: #4CAF50; color: white; }
        .record-btn:hover { background: #45a049; }
        .record-btn.recording { background: #f44336; }
        .stop-btn { background: #ff9800; color: white; }
        .logs { background: rgba(0,0,0,0.3); padding: 20px; border-radius: 8px; height: 300px; overflow-y: auto; font-family: monospace; }
        .status { text-align: center; margin: 20px 0; padding: 10px; border-radius: 8px; }
        .status.connected { background: rgba(76, 175, 80, 0.3); }
        .status.disconnected { background: rgba(244, 67, 54, 0.3); }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎤 ElevenLabs语音测试</h1>
        <div id="status" class="status disconnected">连接状态: 未连接</div>
        
        <div class="controls">
            <button id="connectBtn" onclick="connect()">连接WebSocket</button>
            <button id="recordBtn" class="record-btn" onclick="toggleRecording()" disabled>开始录音</button>
            <button onclick="clearLogs()">清空日志</button>
        </div>
        
        <div id="logs" class="logs"></div>
    </div>

    <script>
        let ws = null;
        let mediaRecorder = null;
        let audioChunks = [];
        let isRecording = false;
        let clientId = 'elevenlabs_client_' + Date.now();

        function log(message) {
            const logs = document.getElementById('logs');
            const time = new Date().toLocaleTimeString();
            logs.innerHTML += `[${time}] ${message}\\n`;
            logs.scrollTop = logs.scrollHeight;
        }

        function updateStatus(connected) {
            const status = document.getElementById('status');
            const connectBtn = document.getElementById('connectBtn');
            const recordBtn = document.getElementById('recordBtn');
            
            if (connected) {
                status.textContent = '连接状态: 已连接';
                status.className = 'status connected';
                connectBtn.textContent = '断开连接';
                recordBtn.disabled = false;
            } else {
                status.textContent = '连接状态: 未连接';
                status.className = 'status disconnected';
                connectBtn.textContent = '连接WebSocket';
                recordBtn.disabled = true;
            }
        }

        function connect() {
            if (ws) {
                ws.close();
                return;
            }

            ws = new WebSocket(`ws://localhost:8008/ws/${clientId}`);
            
            ws.onopen = () => {
                log('✅ WebSocket连接成功');
                updateStatus(true);
            };
            
            ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                log(`📨 收到消息: ${data.type}`);
                
                if (data.type === 'stt_result') {
                    log(`🎤 识别结果: ${data.text}`);
                } else if (data.type === 'tts_result') {
                    log(`🔊 TTS完成: ${data.text}`);
                    if (data.audio_base64) {
                        playAudio(data.audio_base64);
                    }
                } else if (data.type === 'error') {
                    log(`❌ 错误: ${data.message}`);
                }
            };
            
            ws.onclose = () => {
                log('❌ WebSocket连接关闭');
                ws = null;
                updateStatus(false);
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
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                mediaRecorder = new MediaRecorder(stream);
                audioChunks = [];
                
                mediaRecorder.ondataavailable = (event) => {
                    audioChunks.push(event.data);
                };
                
                mediaRecorder.onstop = () => {
                    const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                    sendAudio(audioBlob);
                    stream.getTracks().forEach(track => track.stop());
                };
                
                mediaRecorder.start();
                isRecording = true;
                
                const recordBtn = document.getElementById('recordBtn');
                recordBtn.textContent = '停止录音';
                recordBtn.className = 'record-btn recording';
                
                log('🎤 开始录音...');
                
                ws.send(JSON.stringify({
                    type: 'start_recording'
                }));
                
            } catch (error) {
                log(`❌ 录音失败: ${error.message}`);
            }
        }

        function stopRecording() {
            if (mediaRecorder && isRecording) {
                mediaRecorder.stop();
                isRecording = false;
                
                const recordBtn = document.getElementById('recordBtn');
                recordBtn.textContent = '开始录音';
                recordBtn.className = 'record-btn';
                
                log('⏹️ 停止录音');
                
                ws.send(JSON.stringify({
                    type: 'stop_recording'
                }));
            }
        }

        function sendAudio(audioBlob) {
            const reader = new FileReader();
            reader.onload = () => {
                const arrayBuffer = reader.result;
                const base64 = btoa(String.fromCharCode(...new Uint8Array(arrayBuffer)));
                
                log(`📤 发送音频: ${audioBlob.size} 字节`);
                
                ws.send(JSON.stringify({
                    type: 'audio_data',
                    audio_base64: base64,
                    format: 'webm'
                }));
            };
            reader.readAsArrayBuffer(audioBlob);
        }

        function playAudio(base64Audio) {
            try {
                const audio = new Audio(`data:audio/mpeg;base64,${base64Audio}`);
                audio.play();
                log('🔊 播放TTS音频');
            } catch (error) {
                log(`❌ 播放音频失败: ${error.message}`);
            }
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
    """WebSocket端点"""
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message["type"] == "start_recording":
                logger.info(f"🎤 客户端 {client_id} 开始录音")
                
            elif message["type"] == "stop_recording":
                logger.info(f"⏹️ 客户端 {client_id} 停止录音")
                
            elif message["type"] == "audio_data":
                logger.info(f"🎤 处理客户端 {client_id} 音频数据")
                await process_audio(client_id, message["audio_base64"], message.get("format", "webm"))
                
    except WebSocketDisconnect:
        manager.disconnect(client_id)

async def process_audio(client_id: str, audio_base64: str, audio_format: str):
    """处理音频数据"""
    try:
        logger.info(f"🎬 开始处理客户端 {client_id} 的音频数据")
        
        # 解码音频
        try:
            audio_data = base64.b64decode(audio_base64)
            logger.info(f"🎵 音频解码成功: {len(audio_data)} 字节, 格式: {audio_format}")
        except Exception as decode_error:
            logger.error(f"❌ 音频解码失败: {decode_error}")
            await manager.send_message(client_id, {
                "type": "error",
                "message": f"音频数据解码失败: {decode_error}"
            })
            return
        
        # 检查音频数据大小
        if len(audio_data) < 1000:
            logger.warning(f"⚠️ 音频数据太小: {len(audio_data)} 字节，可能无法识别")
        elif len(audio_data) > 10 * 1024 * 1024:  # 10MB
            logger.warning(f"⚠️ 音频数据太大: {len(audio_data)} 字节")
        
        # STT: 转录音频
        logger.info(f"🎤 开始STT转录...")
        text = await stt_service.transcribe_audio(audio_data)
        
        if text:
            logger.info(f"✅ STT识别成功: '{text}'")
            # 发送STT结果
            await manager.send_message(client_id, {
                "type": "stt_result",
                "text": text
            })
            
            # 生成AI回复（简单示例）
            ai_response = generate_ai_response(text)
            
            # TTS: 合成语音
            if tts_service:
                tts_result = await tts_service.text_to_speech(ai_response)
                
                if tts_result.get("success"):
                    await manager.send_message(client_id, {
                        "type": "tts_result",
                        "text": ai_response,
                        "audio_base64": tts_result.get("audio_base64"),
                        "format": "mp3",
                        "duration": tts_result.get("duration"),
                        "size": tts_result.get("size"),
                        "attempts": tts_result.get("attempts", 1)
                    })
                else:
                    await manager.send_message(client_id, {
                        "type": "error",
                        "message": f"TTS合成失败: {tts_result.get('error', 'Unknown error')}"
                    })
            else:
                # 只返回文本，不进行TTS
                await manager.send_message(client_id, {
                    "type": "text_result",
                    "text": ai_response,
                    "message": "TTS服务不可用，返回纯文本"
                })
        else:
            await manager.send_message(client_id, {
                "type": "error",
                "message": "STT识别失败"
            })
            
    except Exception as e:
        logger.error(f"❌ 处理音频异常: {e}")
        await manager.send_message(client_id, {
            "type": "error",
            "message": f"处理失败: {str(e)}"
        })

def generate_ai_response(user_text: str) -> str:
    """生成AI回复（简单实现）"""
    responses = {
        "你好": "你好！我是北冥导师，很高兴为您服务！",
        "二次函数": "二次函数的一般形式是y=ax²+bx+c，其中a≠0。你想了解它的哪个性质呢？",
        "数学": "数学是思维的体操！你想学习数学的哪个领域呢？",
        "函数": "函数是数学中的重要概念，它描述了输入和输出之间的关系。你想了解哪种函数？"
    }
    
    # 简单的关键词匹配
    for keyword, response in responses.items():
        if keyword in user_text:
            return response
    
    return f"你说：「{user_text}」。这是个很好的问题！让我们一起来探讨一下。"

@app.post("/api/v1/tts")
async def tts_endpoint(request: dict):
    """HTTP TTS端点"""
    try:
        text = request.get("text", "")
        if not text:
            raise HTTPException(status_code=400, detail="文本不能为空")
        
        if not tts_service:
            raise HTTPException(status_code=503, detail="TTS服务不可用，请检查ElevenLabs API配置")
        
        tts_result = await tts_service.text_to_speech(text)
        
        if tts_result.get("success"):
            return JSONResponse(content={
                "success": True,
                "audio_base64": tts_result.get("audio_base64"),
                "format": "mp3",
                "provider": "ElevenLabs",
                "duration": tts_result.get("duration"),
                "size": tts_result.get("size"),
                "attempts": tts_result.get("attempts", 1)
            })
        else:
            raise HTTPException(
                status_code=500, 
                detail=f"TTS合成失败: {tts_result.get('error', 'Unknown error')}"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ TTS接口异常: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/agents/text-to-speech")
async def agents_tts_endpoint(request: dict):
    """兼容原有TTS接口"""
    return await tts_endpoint(request)

if __name__ == "__main__":
    logger.info("🚀 启动ElevenLabs WebSocket语音服务器")
    logger.info("🌐 服务地址: http://localhost:8008")
    logger.info("🧪 测试页面: http://localhost:8008/test")
    logger.info("🎤 WebSocket端点: ws://localhost:8008/ws/{client_id}")
    logger.info("🔧 技术栈:")
    logger.info("   ✅ STT: Google Speech Recognition (免费可靠)")
    logger.info("   ✅ TTS: ElevenLabs (高质量语音合成)")
    logger.info("   ✅ 协议: WebSocket实时通信")
    
    uvicorn.run(app, host="0.0.0.0", port=8008)