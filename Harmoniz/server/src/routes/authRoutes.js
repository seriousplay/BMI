const express = require('express');
const router = express.Router();
const authController = require('../controllers/authController');
const authMiddleware = require('../middleware/auth');

// 注册新用户
router.post('/register', authController.register);

// 用户登录
router.post('/login', authController.login);

// 获取当前用户信息
router.get('/me', authMiddleware, authController.getMe);

// 更新用户信息
router.put('/update', authMiddleware, authController.updateProfile);

// 修改密码
router.put('/change-password', authMiddleware, authController.changePassword);

// 用户登出
router.post('/logout', authMiddleware, authController.logout);

module.exports = router;