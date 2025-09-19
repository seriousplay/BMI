# 🚀 北冥智学服务器连接指南

## 📋 服务器状态

✅ **演示服务器已启动成功！**
- 🌐 访问地址: http://localhost:8000 (现已支持浏览器访问)
- 📖 API文档: http://localhost:8000/docs
- 🔄 健康检查: http://localhost:8000/health
- 🛡️ 演示模式: 无需数据库，即开即用
- 🎨 欢迎页面: 直观的Web界面，包含所有功能链接

---

## 🌐 连接方式

### 1. 浏览器访问

直接在浏览器中访问以下地址：

```
主页面: http://localhost:8000
API文档: http://localhost:8000/docs
健康检查: http://localhost:8000/health
系统信息: http://localhost:8000/api/v1/system/info
```

### 2. 命令行测试

使用curl测试API连接：

```bash
# 健康检查
curl http://localhost:8000/health

# 获取系统信息
curl http://localhost:8000/api/v1/system/info

# 用户注册演示
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "test_student",
    "email": "student@test.com",
    "real_name": "测试学生",
    "role": "student"
  }'

# 用户登录演示
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "test_student",
    "password": "test123"
  }'
```

### 3. Python客户端连接

```python
import requests
import json

# 基础URL
BASE_URL = "http://localhost:8000"

def test_connection():
    """测试服务器连接"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ 服务器连接成功!")
            print(json.dumps(response.json(), ensure_ascii=False, indent=2))
            return True
        else:
            print(f"❌ 连接失败，状态码: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 连接错误: {e}")
        return False

def demo_ai_chat():
    """演示AI对话功能"""
    
    # 1. 模拟登录获取token
    login_response = requests.post(f"{BASE_URL}/api/v1/auth/login", json={
        "username": "demo_user",
        "password": "demo123"
    })
    
    if login_response.status_code == 200:
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. 创建AI对话会话
        session_response = requests.post(
            f"{BASE_URL}/api/v1/agents/sessions",
            headers=headers,
            json={
                "title": "数学学习辅导",
                "context": {"subject": "数学", "grade": "高一"}
            }
        )
        
        if session_response.status_code == 200:
            session_id = session_response.json()["session_id"]
            
            # 3. 进行AI对话
            chat_response = requests.post(
                f"{BASE_URL}/api/v1/agents/chat",
                headers=headers,
                json={
                    "message": "请帮我解释二次函数的概念",
                    "session_id": session_id
                }
            )
            
            if chat_response.status_code == 200:
                print("🤖 AI回复:")
                print(chat_response.json()["content"])
                return True
    
    print("❌ AI对话测试失败")
    return False

if __name__ == "__main__":
    test_connection()
    demo_ai_chat()
```

### 4. JavaScript/前端连接

```javascript
// 基础配置
const API_BASE = 'http://localhost:8000';

// 测试连接
async function testConnection() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        console.log('✅ 服务器连接成功:', data);
        return true;
    } catch (error) {
        console.error('❌ 连接失败:', error);
        return false;
    }
}

// AI对话演示
async function demoAIChat() {
    try {
        // 1. 模拟登录
        const loginResponse = await fetch(`${API_BASE}/api/v1/auth/login`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                username: 'demo_user',
                password: 'demo123'
            })
        });
        
        const loginData = await loginResponse.json();
        const token = loginData.access_token;
        
        // 2. AI对话
        const chatResponse = await fetch(`${API_BASE}/api/v1/agents/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                message: '你好，我想学习数学',
                session_id: 'demo_session'
            })
        });
        
        const chatData = await chatResponse.json();
        console.log('🤖 AI回复:', chatData.content);
        
    } catch (error) {
        console.error('❌ AI对话失败:', error);
    }
}

// 执行测试
testConnection().then(demoAIChat);
```

---

## 🔧 API接口一览

### 认证相关
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录

### AI对话相关
- `POST /api/v1/agents/sessions` - 创建AI会话
- `POST /api/v1/agents/chat` - AI对话

### 推荐系统
- `GET /api/v1/recommendations/courses` - 获取课程推荐

### 学习进度
- `GET /api/v1/learning/dashboard` - 学习仪表板

### 教师功能
- `GET /api/v1/teacher/classes` - 获取班级列表
- `GET /api/v1/teacher/assignments` - 获取作业列表

### 系统信息
- `GET /health` - 健康检查
- `GET /api/v1/system/info` - 系统信息
- `GET /api/v1/stats` - API统计

---

## 🛠️ 故障排除

### 连接失败处理

1. **检查服务器状态**
```bash
# 检查端口是否占用
lsof -i :8000

# 检查服务器进程
ps aux | grep demo_server
```

2. **重启服务器**
```bash
# 停止当前服务器
pkill -f demo_server

# 重新启动
python3 demo_server.py
```

3. **更换端口**
```bash
# 使用不同端口启动
python3 -c "
import uvicorn
from demo_server import app
uvicorn.run(app, host='0.0.0.0', port=8001)
"
```

### 网络配置

如果需要外网访问：

1. **防火墙设置**
```bash
# macOS开放端口
sudo pfctl -f /etc/pf.conf
```

2. **局域网访问**
```bash
# 获取本机IP
ifconfig | grep inet

# 使用IP地址访问
# 例如: http://192.168.1.100:8000
```

---

## 📱 移动端连接

### iOS/Android开发
```swift
// iOS Swift
let url = URL(string: "http://localhost:8000/health")!
let task = URLSession.shared.dataTask(with: url) { data, response, error in
    // 处理响应
}
task.resume()
```

```java
// Android Java
OkHttpClient client = new OkHttpClient();
Request request = new Request.Builder()
    .url("http://localhost:8000/health")
    .build();
client.newCall(request).enqueue(callback);
```

---

## 🔐 安全注意事项

1. **演示环境**：当前为演示模式，无需真实认证
2. **生产环境**：实际部署时需要：
   - HTTPS加密
   - 真实的JWT认证
   - 数据库连接
   - API限流
   - 输入验证

---

## 📞 技术支持

如遇到连接问题，请检查：
1. ✅ 服务器是否正常启动
2. ✅ 端口8000是否可用
3. ✅ 防火墙是否阻止连接
4. ✅ 网络连接是否正常

**服务器日志查看**：
```bash
# 查看服务器输出日志
tail -f logs/demo_server.log
```

---

🎉 **恭喜！您已成功建立与北冥智学服务器的连接！**

现在可以开始体验AI驱动的个性化学习功能了！