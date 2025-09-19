const express = require('express');
const router = express.Router();
const permaController = require('../controllers/permaController');
const authMiddleware = require('../middleware/auth');

// 获取当前用户的PERMA数据
router.get('/', authMiddleware, permaController.getUserPermaData);

// 更新用户的PERMA数据
router.post('/', authMiddleware, permaController.updateUserPermaData);

// 生成PERMA报告
router.get('/report', authMiddleware, permaController.generatePermaReport);

module.exports = router;