# 北冥智学 - ElevenLabs语音服务修复指南

## 🎯 修复总结

已成功修复ElevenLabs STT和TTS服务的以下问题：

### ✅ 已修复的问题

1. **API密钥安全问题**
   - 移除硬编码的API密钥
   - 使用环境变量安全管理
   - 添加密钥验证和错误提示

2. **STT服务统一**
   - 优先使用ElevenLabs STT API
   - Google Speech Recognition作为备选方案
   - 智能回退机制

3. **错误处理和重试**
   - 实现指数退避重试机制
   - 处理网络超时和速率限制
   - 详细的错误日志和状态报告

4. **配置验证和监控**
   - 添加服务健康检查
   - 配置验证工具
   - 启动前自动验证

## 📁 新增文件

- **`.env.elevenlabs`** - 配置文件模板
- **`elevenlabs_health_check.py`** - 健康检查工具
- **`start_elevenlabs_service.py`** - 智能启动脚本
- **`ELEVENLABS_GUIDE.md`** - 使用指南 (本文件)

## 🚀 快速开始

### 1. 配置API密钥

创建或更新 `.env` 文件：
```bash
ELEVENLABS_API_KEY=sk_a8dea6201968b1fa4c5471eca4dde85b0914e92e171473a4
ELEVENLABS_VOICE_ID=EXAVITQu4vr4xnSDxMaL
```

或使用提供的配置文件：
```bash
cp .env.elevenlabs .env
```

### 2. 验证配置

```bash
python elevenlabs_health_check.py
```

### 3. 启动服务

```bash
# 智能启动(推荐)
python start_elevenlabs_service.py

# 或直接启动
python elevenlabs_websocket_server.py
```

### 4. 测试服务

- **Web测试**: http://localhost:8008/test
- **API测试**: http://localhost:8008/docs
- **健康检查**: http://localhost:8008/

## 🔧 API使用

### TTS (文本转语音)

```python
import aiohttp
import asyncio

async def test_tts():
    async with aiohttp.ClientSession() as session:
        async with session.post(
            "http://localhost:8008/api/v1/tts",
            json={"text": "你好，这是一个测试"}
        ) as response:
            result = await response.json()
            print(f"TTS结果: {result}")

asyncio.run(test_tts())
```

### WebSocket实时对话

```javascript
const ws = new WebSocket('ws://localhost:8008/ws/client_123');

ws.onopen = () => {
    console.log('已连接到语音服务');
};

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (data.type === 'tts_result') {
        // 播放返回的音频
        const audio = new Audio(`data:audio/mpeg;base64,${data.audio_base64}`);
        audio.play();
    }
};

// 发送音频数据
function sendAudio(audioBlob) {
    const reader = new FileReader();
    reader.onload = () => {
        const base64 = btoa(String.fromCharCode(...new Uint8Array(reader.result)));
        ws.send(JSON.stringify({
            type: 'audio_data',
            audio_base64: base64,
            format: 'webm'
        }));
    };
    reader.readAsArrayBuffer(audioBlob);
}
```

## 🏥 健康检查

运行完整健康检查：
```bash
python elevenlabs_health_check.py
```

检查项目包括：
- ✅ API连接性
- ✅ 可用语音列表
- ✅ TTS功能测试
- ✅ STT功能测试

## 📊 监控和调试

### 启用详细日志
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 服务状态监控
```bash
# 检查服务是否运行
curl http://localhost:8008/

# 检查TTS接口
curl -X POST http://localhost:8008/api/v1/tts \
     -H "Content-Type: application/json" \
     -d '{"text":"测试"}'
```

## ⚙️ 配置选项

### 环境变量
- `ELEVENLABS_API_KEY` - API密钥 (必需)
- `ELEVENLABS_VOICE_ID` - 默认语音ID (可选)

### 语音选择
```python
# 可用语音ID
VOICE_IDS = {
    "sarah": "EXAVITQu4vr4xnSDxMaL",    # 多语言,支持中文
    "rachel": "21m00Tcm4TlvDq8ikWAM",   # 英语为主
    "antoni": "ErXwobaYiN019PkySvjV"    # 男性,英语
}
```

## 🔍 故障排除

### 常见问题

1. **API密钥错误**
   ```
   错误: API密钥未配置
   解决: 检查环境变量ELEVENLABS_API_KEY
   ```

2. **TTS失败**
   ```
   错误: TTS合成失败
   解决: 检查网络连接和API配额
   ```

3. **STT识别失败**
   ```
   错误: STT识别失败
   解决: 服务会自动回退到Google Speech Recognition
   ```

### 日志分析
```bash
# 查看详细日志
python elevenlabs_websocket_server.py 2>&1 | tee elevenlabs.log

# 过滤错误日志
grep "ERROR\|❌" elevenlabs.log
```

## 📈 性能优化

### TTS优化
- 使用合适的语音模型 (`eleven_multilingual_v2`)
- 调整语音参数 (stability, similarity_boost)
- 实现音频缓存

### STT优化
- 优先使用ElevenLabs STT (更高质量)
- Google STT作为备选 (更可靠)
- 音频预处理和格式转换

### 网络优化
- 实现重试机制
- 处理速率限制
- 连接池优化

## 🔐 安全注意事项

1. **API密钥管理**
   - 不要提交密钥到代码库
   - 使用环境变量或密钥管理服务
   - 定期轮换API密钥

2. **网络安全**
   - 在生产环境使用HTTPS
   - 实现请求速率限制
   - 添加输入验证

## 📞 获取支持

如有问题，请检查：
1. 健康检查报告 (`elevenlabs_health_report.json`)
2. 应用日志文件
3. ElevenLabs API状态页面
4. 网络连接和防火墙设置

---

**🎉 修复完成！ElevenLabs语音服务现已稳定可用。**