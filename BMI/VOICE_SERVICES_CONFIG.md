# 北冥智学 - 语音服务配置与端点映射

> Bei Ming Intelligence - Voice Services Configuration & Endpoint Mapping

## 🎤 语音服务总览

北冥智学平台的语音功能由两个核心服务组成：STT（语音识别）和TTS（语音合成），为AI智能导师提供完整的语音交互能力。

### 📊 语音服务状态仪表板

| 服务类型 | 端口 | 状态 | 服务名称 | 主要功能 |
|---------|------|------|---------|---------|
| 🎤 STT | 8011 | ✅ | 语音识别服务 | Speech-to-Text |
| 🔊 TTS | 8012 | ✅ | 语音合成服务 | Text-to-Speech |

## 🎯 语音服务详解

### 1. STT语音识别服务 - Port 8011

#### 🌟 服务概述
- **URL**: `http://localhost:8011`
- **框架**: FastAPI + Python 3.11+
- **功能**: 将学生的语音输入转换为文本
- **支持格式**: WAV, MP3, M4A等主流音频格式
- **文件大小限制**: 10MB

#### 🔧 支持的语音识别提供商
```python
STT_PROVIDERS = {
    "iflytek": {
        "name": "科大讯飞",
        "enabled": False  # 需要配置API密钥
    },
    "baidu": {
        "name": "百度语音",
        "enabled": False  # 需要配置API密钥
    },
    "azure": {
        "name": "微软Azure",
        "enabled": False  # 需要配置API密钥
    },
    "mock": {
        "name": "模拟服务",
        "enabled": True   # 开发阶段使用
    }
}
```

#### 📡 核心API端点
```bash
# 健康检查
GET  http://localhost:8011/health

# 文件上传语音识别
POST http://localhost:8011/recognize
Content-Type: multipart/form-data
Parameters:
  - audio: 音频文件
  - language: 语言代码 (zh-CN, en-US)

# Base64音频识别
POST http://localhost:8011/recognize_base64
Content-Type: application/json
Body: {
  "audio_data": "base64编码的音频数据",
  "language": "zh-CN"
}

# 获取服务状态
GET  http://localhost:8011/status

# 切换提供商
POST http://localhost:8011/switch_provider
Body: {"provider": "iflytek"}

# 获取可用提供商
GET  http://localhost:8011/providers
```

#### 🎯 识别响应格式
```json
{
  "success": true,
  "text": "老师，我不太明白这道数学题",
  "confidence": 0.95,
  "provider": "mock",
  "language": "zh-CN",
  "duration": 2.5,
  "timestamp": 1694743200.123
}
```

### 2. TTS语音合成服务 - Port 8012

#### 🌟 服务概述
- **URL**: `http://localhost:8012`
- **框架**: FastAPI + Python 3.11+
- **功能**: 将AI导师的文本回复转换为语音
- **支持声音**: 女声、男声、儿童声
- **文本长度限制**: 1000字符

#### 🔧 支持的语音合成提供商
```python
TTS_PROVIDERS = {
    "iflytek": {
        "name": "科大讯飞",
        "voices": {
            "female": "xiaoyan",
            "male": "xiaoyu", 
            "child": "xiaomeng"
        },
        "enabled": False  # 需要配置API密钥
    },
    "baidu": {
        "name": "百度语音",
        "voices": {
            "female": "0",  # 普通女声
            "male": "1",    # 普通男声
            "child": "4"    # 情感女声
        },
        "enabled": False
    },
    "azure": {
        "name": "微软Azure",
        "voices": {
            "female": "zh-CN-XiaoxiaoNeural",
            "male": "zh-CN-YunxiNeural",
            "child": "zh-CN-XiaoyouNeural"
        },
        "enabled": False
    },
    "elevenlabs": {
        "name": "ElevenLabs",
        "voices": {
            "female": "EXAVITQu4vr4xnSDxMaL",  # Bella
            "male": "VR6AewLTigWG4xSOukaG",    # Arnold  
            "child": "MF3mGyEYCl7XYWbV9V6O"    # Elli
        },
        "enabled": False
    },
    "mock": {
        "name": "模拟服务",
        "enabled": True  # 开发阶段使用
    }
}
```

#### 📡 核心API端点
```bash
# 健康检查
GET  http://localhost:8012/health

# 语音合成
POST http://localhost:8012/synthesize
Content-Type: application/json
Body: {
  "text": "你好，我是北冥智学AI导师",
  "voice": "female",
  "language": "zh-CN",
  "speed": 1.0,
  "pitch": 1.0,
  "format": "json"
}

# 获取支持的声音列表
GET  http://localhost:8012/voices

# 获取服务状态
GET  http://localhost:8012/status

# 切换提供商
POST http://localhost:8012/switch_provider
Body: {"provider": "azure"}

# 获取可用提供商
GET  http://localhost:8012/providers

# 声音预览
POST http://localhost:8012/preview
Body: {
  "voice": "female",
  "text": "这是声音预览"
}
```

#### 🎯 合成响应格式
```json
{
  "success": true,
  "audio_data": "UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmweBSuZ3+/EeikNMIT...",
  "audio_format": "wav",
  "content_type": "audio/wav",
  "text": "你好，我是北冥智学AI导师",
  "voice": "female",
  "language": "zh-CN",
  "duration": 3.2,
  "provider": "mock",
  "size": 51200,
  "sample_rate": 16000
}
```

## 🔗 语音服务集成架构

### 前端集成配置

#### 语音服务配置 (frontend/.env)
```bash
# 语音服务端点
VITE_STT_SERVICE_URL=http://localhost:8011
VITE_TTS_SERVICE_URL=http://localhost:8012

# 语音功能配置
VITE_VOICE_ENABLED=true
VITE_DEFAULT_VOICE=female
VITE_DEFAULT_LANGUAGE=zh-CN
VITE_VOICE_SPEED=1.0
VITE_VOICE_PITCH=1.0

# 音频配置
VITE_AUDIO_MAX_DURATION=30
VITE_AUDIO_SAMPLE_RATE=16000
VITE_AUDIO_FORMAT=wav
```

#### 前端语音服务类 (voiceService.ts)
```typescript
class VoiceService {
  private sttUrl = 'http://localhost:8011'
  private ttsUrl = 'http://localhost:8012'
  
  // STT语音识别
  async recognizeSpeech(audioBlob: Blob): Promise<string>
  
  // TTS语音合成  
  async synthesizeSpeech(text: string, voice: string): Promise<string>
  
  // 录音功能
  async startRecording(): Promise<void>
  async stopRecording(): Promise<Blob>
  
  // 播放功能
  async playAudio(audioData: string): Promise<void>
}
```

### 语音对话流程

#### 完整语音交互流程
```mermaid
graph TD
    A[学生点击语音按钮] --> B[开始录音]
    B --> C[录音完成，获取音频数据] 
    C --> D[调用STT服务识别语音]
    D --> E[将识别文本发送给AI导师]
    E --> F[AI导师生成回复文本]
    F --> G[调用TTS服务合成语音]
    G --> H[播放合成的语音回复]
    H --> I[等待下一轮语音输入]
```

#### 错误处理和降级方案
```javascript
// 语音识别降级
if (sttError) {
  // 降级到文本输入
  showTextInput()
}

// 语音合成降级  
if (ttsError) {
  // 仅显示文本回复
  showTextResponse(aiResponse)
}

// 网络错误处理
if (networkError) {
  // 使用本地缓存或离线模式
  useOfflineMode()
}
```

## 🛠️ 语音服务部署和配置

### 服务启动命令
```bash
# 启动STT语音识别服务
python3 stt_service.py

# 启动TTS语音合成服务  
python3 tts_service.py

# 检查服务状态
curl http://localhost:8011/health
curl http://localhost:8012/health
```

### 语音服务依赖
```bash
# Python依赖包
pip install fastapi uvicorn aiohttp python-multipart

# 音频处理依赖
pip install wave struct io base64

# 可选：真实语音服务提供商SDK
pip install baidu-aip azure-cognitiveservices-speech iflytek-python
```

### 环境变量配置
```bash
# 科大讯飞配置
IFLYTEK_APP_ID=your_app_id
IFLYTEK_API_KEY=your_api_key  
IFLYTEK_API_SECRET=your_api_secret

# 百度语音配置
BAIDU_APP_ID=your_app_id
BAIDU_API_KEY=your_api_key
BAIDU_SECRET_KEY=your_secret_key

# Azure语音配置
AZURE_SPEECH_KEY=your_subscription_key
AZURE_SPEECH_REGION=eastasia

# ElevenLabs配置
ELEVENLABS_API_KEY=your_api_key
```

## 📊 语音服务监控和日志

### 健康检查端点
```bash
# STT服务健康检查
curl http://localhost:8011/health
# 响应: {"status": "healthy", "service": "北冥智学 STT服务", "provider": "mock"}

# TTS服务健康检查  
curl http://localhost:8012/health
# 响应: {"status": "healthy", "service": "北冥智学 TTS服务", "provider": "mock"}
```

### 服务监控脚本
```bash
#!/bin/bash
# 语音服务监控脚本

echo "🎤 检查语音服务状态..."

services=(
  "8011:STT语音识别"
  "8012:TTS语音合成"
)

for service in "${services[@]}"; do
  port="${service%%:*}"
  name="${service##*:}"
  
  if curl -s http://localhost:$port/health > /dev/null; then
    echo "✅ $name (端口$port) - 正常运行"
  else
    echo "❌ $name (端口$port) - 服务异常"
  fi
done
```

### 日志配置
```python
# 语音服务日志配置
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('voice_service.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
```

## 🔒 语音服务安全配置

### CORS跨域配置
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5175"],  # 仅允许前端域名
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

### 音频文件安全限制
```python
# 文件大小限制
MAX_AUDIO_SIZE = 10 * 1024 * 1024  # 10MB

# 文件格式验证
ALLOWED_AUDIO_TYPES = [
    "audio/wav", "audio/mpeg", "audio/mp4", 
    "audio/ogg", "audio/webm"
]

# 文本长度限制
MAX_TEXT_LENGTH = 1000
```

## 🚀 语音功能使用指南

### 学生端语音交互
1. **开始语音对话**: 点击"语音对话"按钮
2. **录音**: 按住麦克风按钮说话
3. **识别**: 松开按钮，系统自动识别语音
4. **AI回复**: 收到AI导师的文本和语音回复
5. **继续对话**: 可继续语音或切换到文本输入

### 教师端语音设置
1. **语音配置**: 在设置中选择语音提供商
2. **声音选择**: 为AI导师选择合适的声音
3. **参数调整**: 调整语速、音调等参数
4. **测试预览**: 预览不同声音效果

## 📈 语音服务优化建议

### 性能优化
- 使用音频压缩减少传输时间
- 实现音频流式处理
- 添加本地音频缓存
- 优化音频编解码算法

### 用户体验优化
- 添加录音可视化指示器
- 实现声音波形显示
- 支持语音指令快捷操作
- 提供离线语音功能

### 扩展功能
- 多语言语音支持
- 情感语音合成
- 声音个性化定制
- 语音对话历史记录

---

## 📝 更新日志

### 2025-09-18 语音服务实现
- ✅ 创建STT语音识别服务 (端口8011)
- ✅ 创建TTS语音合成服务 (端口8012)  
- ✅ 支持多提供商智能切换
- ✅ 实现模拟语音服务用于开发测试
- ✅ 完整的API文档和配置说明

### 待实现功能
- [ ] 集成真实语音服务提供商API
- [ ] 前端VoiceChatInterface组件对接
- [ ] 语音对话历史记录
- [ ] 语音质量监控和分析
- [ ] 多语言语音支持

---

*本文档为北冥智学语音服务的完整配置指南，实时更新最新的服务状态和配置信息*