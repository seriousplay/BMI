# STT识别失败 - 快速修复指南

## 🔍 问题诊断

您遇到的错误信息：
```
❌ 错误: STT识别失败
```

## 🛠️ 修复步骤

### 1. 立即测试 - 运行调试脚本

```bash
# 测试STT组件是否正常工作
python test_stt_debug.py
```

这个脚本会检查：
- ✅ 音频格式转换
- ✅ Google STT可用性
- ✅ ElevenLabs STT可用性

### 2. 确保配置正确

确认API密钥已配置：
```bash
# 检查环境变量
echo $ELEVENLABS_API_KEY

# 或检查配置文件
cat .env.elevenlabs
```

如果没有配置，创建 `.env.elevenlabs` 文件：
```bash
ELEVENLABS_API_KEY=sk_a8dea6201968b1fa4c5471eca4dde85b0914e92e171473a4
ELEVENLABS_VOICE_ID=EXAVITQu4vr4xnSDxMaL
```

### 3. 重启服务器（获得详细日志）

```bash
# 停止当前服务器 (Ctrl+C)

# 重新启动并查看详细日志
python elevenlabs_websocket_server.py
```

现在服务器会显示更详细的调试信息，包括：
- 🎵 音频数据大小和格式
- 🔄 音频转换过程
- 🎤 STT服务尝试过程
- ✅/❌ 每个步骤的结果

### 4. 测试新的Web界面

访问 http://localhost:8008/test 再次测试录音。

现在您应该看到更详细的日志，例如：
```
🎬 开始处理客户端 elevenlabs_client_xxx 的音频数据
🎵 音频解码成功: 80672 字节, 格式: webm
🎤 开始STT转录...
🎬 尝试ElevenLabs STT，数据大小: 80672 字节
🔄 音频转换成功: WebM -> WAV (xxxx 字节)
🚀 发送请求到 ElevenLabs STT API...
```

## 🔧 常见问题解决

### 问题1: "音频格式不支持"
**解决**: 安装音频编解码器
```bash
# macOS
brew install ffmpeg

# 或确保pydub依赖完整
pip install pydub[extra]
```

### 问题2: "Google STT网络错误"
**解决**: 检查网络连接
```bash
# 测试Google连接
curl -I https://www.google.com
```

### 问题3: "ElevenLabs API错误401"
**解决**: 验证API密钥
```bash
# 测试API密钥
curl -H "xi-api-key: YOUR_API_KEY" https://api.elevenlabs.io/v1/user
```

### 问题4: "音频数据太小"
**可能原因**: 
- 录音时间太短
- 麦克风权限问题
- 浏览器录音失败

**解决**: 
- 录音至少2-3秒
- 检查浏览器麦克风权限
- 在录音过程中说话

## 📊 新增的调试功能

1. **详细的音频处理日志**
   - 显示音频数据大小
   - 格式转换状态
   - 每个步骤的成功/失败

2. **智能回退机制**
   - ElevenLabs STT (优先)
   - Google STT (备选)
   - 详细错误信息

3. **配置自动加载**
   - 自动加载 `.env.elevenlabs`
   - 启动时验证配置
   - 显示当前设置状态

## 🎯 预期结果

修复后，您应该看到类似这样的成功日志：
```
✅ STT识别成功: '你好，这是一个测试'
🤖 导师回复: 你好！我是北冥导师，很高兴为您服务！
🔊 TTS生成成功，音频大小: 15234 bytes
```

## 🆘 如果仍然失败

1. **检查依赖**:
   ```bash
   pip install speechrecognition pydub aiohttp fastapi uvicorn
   ```

2. **查看完整日志**: 运行服务器时注意所有输出
3. **测试单独组件**: 运行 `test_stt_debug.py`
4. **网络问题**: 检查防火墙和代理设置

---

**✨ 现在重新测试您的语音录音，应该能看到详细的处理过程和更好的错误提示！**