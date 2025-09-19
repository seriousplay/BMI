const express = require('express');
const bodyParser = require('body-parser');
const cors = require('cors');
const dotenv = require('dotenv');
const { initModels } = require('./models');
const authRoutes = require('./routes/authRoutes');
const permaRoutes = require('./routes/permaRoutes');

// 加载环境变量
dotenv.config();

// 初始化应用
const app = express();

// 初始化数据库和模型
const initApp = async () => {
  try {
    await initModels();
    console.log('应用初始化完成');
  } catch (error) {
    console.error('应用初始化失败:', error);
    process.exit(1);
  }
};

// 中间件
app.use(cors());
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));

// 路由
app.use('/api/auth', authRoutes);
app.use('/api/perma', permaRoutes);

// 根路由
app.get('/', (req, res) => {
  res.send('Harmoniz API服务器运行中');
});

// 错误处理中间件
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).send('服务器错误!');
});

// 启动服务器
const PORT = process.env.PORT || 5000;

const startServer = async () => {
  await initApp();
  app.listen(PORT, () => {
    console.log(`服务器运行在端口 ${PORT}`);
  });
};

// 只有在直接运行这个文件时才启动服务器
if (require.main === module) {
  startServer().catch(console.error);
}

module.exports = app;