# Harmoniz项目结构与代码模板

## 一、项目目录结构
```
Harmoniz/
├── client/                      # 前端代码
│   ├── mobile/                  # React Native移动端
│   │   ├── android/             # Android平台代码
│   │   ├── ios/                 # iOS平台代码
│   │   ├── src/                 # 源代码
│   │   │   ├── components/      # 通用组件
│   │   │   ├── screens/         # 屏幕组件
│   │   │   ├── redux/           # Redux状态管理
│   │   │   ├── services/        # API服务
│   │   │   ├── utils/           # 工具函数
│   │   │   ├── App.js           # 应用入口
│   │   │   └── index.js         # 程序入口
│   │   ├── package.json         # 依赖配置
│   │   └── metro.config.js      # Metro配置
│   └── web/                     # React Web管理后台
│       ├── public/              # 静态资源
│       ├── src/                 # 源代码
│       ├── package.json         # 依赖配置
│       └── vite.config.js       # Vite配置
├── server/                      # 后端代码
│   ├── src/                     # 源代码
│   │   ├── controllers/         # 控制器
│   │   ├── models/              # 数据模型
│   │   ├── routes/              # 路由
│   │   ├── services/            # 业务逻辑
│   │   ├── middleware/          # 中间件
│   │   ├── utils/               # 工具函数
│   │   ├── config/              # 配置文件
│   │   └── app.js               # 应用入口
│   ├── package.json             # 依赖配置
│   └── .env.example             # 环境变量示例
├── database/                    # 数据库相关
│   ├── migrations/              # 数据库迁移
│   └── seeders/                 # 种子数据
├── docs/                        # 文档
│   ├── api/                     # API文档
│   └── design/                  # 设计文档
├── scripts/                     # 脚本文件
├── docker-compose.yml           # Docker Compose配置
└── README.md                    # 项目说明
```

## 二、关键文件模板

### 1. 前端移动应用模板 (React Native)

#### App.js
```javascript
import React, { useEffect } from 'react';
import { Provider } from 'react-redux';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import store from './redux/store';
import HomeScreen from './screens/HomeScreen';
import LoginScreen from './screens/LoginScreen';
import RegisterScreen from './screens/RegisterScreen';
import PermaReportScreen from './screens/PermaReportScreen';
import GoalSettingScreen from './screens/GoalSettingScreen';
import CommunityScreen from './screens/CommunityScreen';
import ChallengeScreen from './screens/ChallengeScreen';
import ProfileScreen from './screens/ProfileScreen';
import { initializeApp } from 'firebase/app';
import { requestNotifications } from './utils/notification';

// Firebase配置
const firebaseConfig = {
  apiKey: 'YOUR_API_KEY',
  authDomain: 'YOUR_AUTH_DOMAIN',
  projectId: 'YOUR_PROJECT_ID',
  storageBucket: 'YOUR_STORAGE_BUCKET',
  messagingSenderId: 'YOUR_MESSAGING_SENDER_ID',
  appId: 'YOUR_APP_ID'
};

// 初始化Firebase
initializeApp(firebaseConfig);

const Stack = createNativeStackNavigator();

const App = () => {
  useEffect(() => {
    // 请求通知权限
    requestNotifications();
  }, []);

  return (
    <Provider store={store}>
      <NavigationContainer>
        <Stack.Navigator initialRouteName="Login">
          <Stack.Screen name="Login" component={LoginScreen} options={{ headerShown: false }} />
          <Stack.Screen name="Register" component={RegisterScreen} options={{ headerShown: false }} />
          <Stack.Screen name="Home" component={HomeScreen} options={{ headerShown: false }} />
          <Stack.Screen name="PermaReport" component={PermaReportScreen} />
          <Stack.Screen name="GoalSetting" component={GoalSettingScreen} />
          <Stack.Screen name="Community" component={CommunityScreen} />
          <Stack.Screen name="Challenge" component={ChallengeScreen} />
          <Stack.Screen name="Profile" component={ProfileScreen} />
        </Stack.Navigator>
      </NavigationContainer>
    </Provider>
  );
};

export default App;
```

#### PermaReportScreen.js (PERMA报告页面)
```javascript
import React, { useEffect, useState } from 'react';
import { View, Text, Button, StyleSheet } from 'react-native';
import { PieChart, Pie, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, ResponsiveContainer } from 'react-native-svg-charts';
import { useSelector, useDispatch } from 'react-redux';
import { fetchPermaData } from '../redux/actions/permaActions';
import { shareToSocialMedia } from '../utils/share';

const PermaReportScreen = () => {
  const [chartData, setChartData] = useState([]);
  const dispatch = useDispatch();
  const permaData = useSelector(state => state.perma.data);
  const loading = useSelector(state => state.perma.loading);

  useEffect(() => {
    dispatch(fetchPermaData());
  }, [dispatch]);

  useEffect(() => {
    if (permaData) {
      setChartData([
        { subject: '积极情绪', value: permaData.positiveEmotion, fill: '#FF6B6B' },
        { subject: '专注', value: permaData.engagement, fill: '#4ECDC4' },
        { subject: '关系', value: permaData.relationships, fill: '#FFE66D' },
        { subject: '意义', value: permaData.meaning, fill: '#1A535C' },
        { subject: '成就', value: permaData.accomplishment, fill: '#FF9F1C' },
      ]);
    }
  }, [permaData]);

  const handleShare = () => {
    if (permaData) {
      shareToSocialMedia(permaData);
    }
  };

  if (loading) {
    return (
      <View style={styles.container}>
        <Text>加载中...</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <Text style={styles.title}>PERMA平衡报告</Text>
      <Text style={styles.subtitle}>本周生活平衡分析</Text>

      <View style={styles.chartContainer}>
        <ResponsiveContainer width="100%" height={300}>
          <RadarChart outerRadius={90} data={chartData}>
            <PolarGrid />
            <PolarAngleAxis dataKey="subject" />
            <PolarRadiusAxis angle={30} domain={[0, 100]} />
            <Radar name="PERMA分数" dataKey="value" stroke="#8884d8" fill="#8884d8" fillOpacity={0.6} />
          </RadarChart>
        </ResponsiveContainer>
      </View>

      <View style={styles.statsContainer}>
        <View style={styles.statItem}>
          <Text style={styles.statLabel}>积极情绪</Text>
          <Text style={styles.statValue}>{permaData?.positiveEmotion || 0}%</Text>
        </View>
        <View style={styles.statItem}>
          <Text style={styles.statLabel}>专注</Text>
          <Text style={styles.statValue}>{permaData?.engagement || 0}%</Text>
        </View>
        <View style={styles.statItem}>
          <Text style={styles.statLabel}>关系</Text>
          <Text style={styles.statValue}>{permaData?.relationships || 0}%</Text>
        </View>
        <View style={styles.statItem}>
          <Text style={styles.statLabel}>意义</Text>
          <Text style={styles.statValue}>{permaData?.meaning || 0}%</Text>
        </View>
        <View style={styles.statItem}>
          <Text style={styles.statLabel}>成就</Text>
          <Text style={styles.statValue}>{permaData?.accomplishment || 0}%</Text>
        </View>
      </View>

      <Button title="分享到社交媒体" onPress={handleShare} />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 20,
    backgroundColor: '#f5f5f5',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 10,
    textAlign: 'center',
  },
  subtitle: {
    fontSize: 16,
    color: '#666',
    marginBottom: 20,
    textAlign: 'center',
  },
  chartContainer: {
    marginBottom: 30,
  },
  statsContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
    marginBottom: 30,
  },
  statItem: {
    width: '45%',
    marginBottom: 10,
    padding: 10,
    backgroundColor: '#fff',
    borderRadius: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.2,
    shadowRadius: 1,
  },
  statLabel: {
    fontSize: 14,
    color: '#666',
  },
  statValue: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
  },
});

export default PermaReportScreen;
```

### 2. 后端服务模板 (Node.js + Express)

#### app.js
```javascript
const express = require('express');
const cors = require('cors');
const dotenv = require('dotenv');
const connectDB = require('./config/db');
const authRoutes = require('./routes/authRoutes');
const userRoutes = require('./routes/userRoutes');
const permaRoutes = require('./routes/permaRoutes');
const goalRoutes = require('./routes/goalRoutes');
const communityRoutes = require('./routes/communityRoutes');
const challengeRoutes = require('./routes/challengeRoutes');
const errorHandler = require('./middleware/errorHandler');

// 加载环境变量
dotenv.config();

// 连接数据库
connectDB();

const app = express();

// 中间件
app.use(cors());
app.use(express.json());

// 路由
app.use('/api/auth', authRoutes);
app.use('/api/users', userRoutes);
app.use('/api/perma', permaRoutes);
app.use('/api/goals', goalRoutes);
app.use('/api/community', communityRoutes);
app.use('/api/challenges', challengeRoutes);

// 错误处理中间件
app.use(errorHandler);

const PORT = process.env.PORT || 5000;

app.listen(PORT, () => {
  console.log(`服务器运行在端口 ${PORT}`);
});

// 处理未捕获的异常
process.on('uncaughtException', (err) => {
  console.log('未捕获的异常:', err);
  process.exit(1);
});

// 处理未处理的Promise拒绝
process.on('unhandledRejection', (err) => {
  console.log('未处理的Promise拒绝:', err);
  process.exit(1);
});
```

#### models/User.js
```javascript
const mongoose = require('mongoose');
const bcrypt = require('bcryptjs');

const UserSchema = new mongoose.Schema({
  name: {
    type: String,
    required: [true, '请输入您的姓名'],
    trim: true
  },
  email: {
    type: String,
    required: [true, '请输入您的邮箱'],
    unique: true,
    trim: true,
    match: [
      /^\w+([.-]?\w+)*@\w+([.-]?\w+)*(\.\w{2,3})+$/,
      '请输入有效的邮箱地址'
    ]
  },
  password: {
    type: String,
    required: [true, '请输入密码'],
    minlength: [6, '密码长度不能少于6个字符'],
    select: false
  },
  avatar: {
    type: String,
    default: 'default-avatar.png'
  },
  role: {
    type: String,
    enum: ['user', 'mentor', 'admin'],
    default: 'user'
  },
  preferences: {
    notifications: {
      type: Boolean,
      default: true
    },
    language: {
      type: String,
      enum: ['zh', 'en'],
      default: 'zh'
    },
    theme: {
      type: String,
      enum: ['light', 'dark'],
      default: 'light'
    }
  },
  permaWeights: {
    positiveEmotion: {
      type: Number,
      default: 20
    },
    engagement: {
      type: Number,
      default: 20
    },
    relationships: {
      type: Number,
      default: 20
    },
    meaning: {
      type: Number,
      default: 20
    },
    accomplishment: {
      type: Number,
      default: 20
    }
  },
  createdAt: {
    type: Date,
    default: Date.now
  }
});

// 密码加密中间件
UserSchema.pre('save', async function(next) {
  if (!this.isModified('password')) {
    next();
  }

  const salt = await bcrypt.genSalt(10);
  this.password = await bcrypt.hash(this.password, salt);
  next();
});

// 密码验证方法
UserSchema.methods.matchPassword = async function(enteredPassword) {
  return await bcrypt.compare(enteredPassword, this.password);
};

module.exports = mongoose.model('User', UserSchema);
```

#### routes/permaRoutes.js
```javascript
const express = require('express');
const router = express.Router();
const { protect } = require('../middleware/authMiddleware');
const {
  getPermaReport,
  updatePermaData,
  generateWeeklyReport
} = require('../controllers/permaController');

router.route('/report')
  .get(protect, getPermaReport)
  .post(protect, updatePermaData);

router.route('/weekly-report')
  .get(protect, generateWeeklyReport);

module.exports = router;
```

## 三、数据库设计

### 主要数据表
1. **users**: 用户信息
2. **goals**: 目标信息
3. **perma_records**: PERMA记录
4. **community_posts**: 社区帖子
5. **comments**: 评论
6. **challenges**: 挑战活动
7. **user_challenges**: 用户参与的挑战
8. **mentor_matches**: 导师匹配记录
9. **badges**: 徽章
10. **user_badges**: 用户获得的徽章

### PostgreSQL Schema示例
```sql
-- users表
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  password VARCHAR(255) NOT NULL,
  avatar VARCHAR(255) DEFAULT 'default-avatar.png',
  role VARCHAR(20) DEFAULT 'user',
  preferences JSONB DEFAULT '{"notifications": true, "language": "zh", "theme": "light"}',
  perma_weights JSONB DEFAULT '{"positiveEmotion": 20, "engagement": 20, "relationships": 20, "meaning": 20, "accomplishment": 20}',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- goals表
CREATE TABLE goals (
  id SERIAL PRIMARY KEY,
  user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  category VARCHAR(50) NOT NULL,
  target_value INTEGER NOT NULL,
  current_value INTEGER DEFAULT 0,
  deadline DATE,
  status VARCHAR(20) DEFAULT 'pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- perma_records表
CREATE TABLE perma_records (
  id SERIAL PRIMARY KEY,
  user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
  date DATE NOT NULL,
  positive_emotion INTEGER NOT NULL,
  engagement INTEGER NOT NULL,
  relationships INTEGER NOT NULL,
  meaning INTEGER NOT NULL,
  accomplishment INTEGER NOT NULL,
  notes TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 为常用查询创建索引
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_goals_user_id ON goals(user_id);
CREATE INDEX idx_perma_records_user_id_date ON perma_records(user_id, date);
```

## 四、启动开发命令

### 前端移动应用
```bash
# 安装依赖
cd client/mobile
npm install

# 启动iOS模拟器
npx react-native run-ios

# 启动Android模拟器
npx react-native run-android
```

### 后端服务
```bash
# 安装依赖
cd server
npm install

# 配置环境变量
cp .env.example .env
# 编辑.env文件设置数据库连接等

# 启动开发服务器
npm run dev
```

### 数据库迁移
```bash
# 创建迁移
npx sequelize-cli migration:generate --name create-users-table

# 运行迁移
npx sequelize-cli db:migrate

# 撤销迁移
npx sequelize-cli db:migrate:undo
```

## 五、总结
本文件提供了Harmoniz项目的基础目录结构和关键文件模板，包括前端React Native应用、后端Node.js服务和数据库设计。这些模板可以帮助开发团队快速启动项目开发，遵循一致的代码规范和架构设计。在实际开发过程中，可以根据具体需求进行调整和扩展。