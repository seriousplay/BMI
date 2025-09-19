const jwt = require('jsonwebtoken');
const bcrypt = require('bcryptjs');
const { Op } = require('sequelize');
const { getUser } = require('../models');

// 辅助函数：获取User模型
const getModel = () => {
  const User = getUser();
  if (!User) {
    throw new Error('User模型尚未初始化');
  }
  return User;
};

// 生成JWT令牌
const generateToken = (id) => {
  return jwt.sign({ id }, process.env.JWT_SECRET, {
    expiresIn: process.env.JWT_EXPIRE
  });
};

// 注册新用户
exports.register = async (req, res) => {
  try {
    const { name, email, password } = req.body;

    // 检查用户是否已存在
    const userExists = await getModel().findOne({
      where: { email: email }
    });

    if (userExists) {
      return res.status(400).json({ message: '用户已存在' });
    }

    // 创建新用户
    const user = await getModel().create({
      name,
      email,
      password
    });

    res.status(201).json({
      success: true,
      token: generateToken(user.id),
      user: {
        id: user.id,
        name: user.name,
        email: user.email,
        role: user.role
      }
    });
  } catch (error) {
    console.error(error);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 用户登录
exports.login = async (req, res) => {
  try {
    const { email, password } = req.body;

    // 检查用户是否存在
    const user = await getModel().findOne({
      where: { email: email }
    });

    if (!user) {
      return res.status(401).json({ message: '邮箱或密码错误' });
    }

    // 验证密码
    const isMatch = await user.comparePassword(password);

    if (!isMatch) {
      return res.status(401).json({ message: '邮箱或密码错误' });
    }

    // 更新最后登录时间
    user.lastLogin = new Date();
    await user.save();

    res.status(200).json({
      success: true,
      token: generateToken(user.id),
      user: {
        id: user.id,
        name: user.name,
        email: user.email,
        role: user.role
      }
    });
  } catch (error) {
    console.error(error);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 获取当前用户信息
exports.getMe = async (req, res) => {
  try {
    const user = await getModel().findByPk(req.user.id, {
      attributes: { exclude: ['password'] }
    });

    if (!user) {
      return res.status(404).json({ message: '用户不存在' });
    }

    res.status(200).json({
      success: true,
      user
    });
  } catch (error) {
    console.error(error);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 更新用户信息
exports.updateProfile = async (req, res) => {
  try {
    const { name, email, avatar, notificationsEnabled } = req.body;

    const user = await getModel().findByPk(req.user.id);

    if (!user) {
      return res.status(404).json({ message: '用户不存在' });
    }

    // 检查邮箱是否已被使用
    if (email && email !== user.email) {
      const emailExists = await getModel().findOne({
        where: {
          email: email,
          id: { [Op.ne]: req.user.id }
        }
      });

      if (emailExists) {
        return res.status(400).json({ message: '邮箱已被使用' });
      }
      user.email = email;
    }

    // 更新用户信息
    if (name) user.name = name;
    if (avatar) user.avatar = avatar;
    if (notificationsEnabled !== undefined) user.notificationsEnabled = notificationsEnabled;

    await user.save();

    res.status(200).json({
      success: true,
      user: {
        id: user.id,
        name: user.name,
        email: user.email,
        avatar: user.avatar,
        role: user.role,
        notificationsEnabled: user.notificationsEnabled
      }
    });
  } catch (error) {
    console.error(error);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 修改密码
exports.changePassword = async (req, res) => {
  try {
    const { currentPassword, newPassword } = req.body;

    const user = await getModel().findByPk(req.user.id);

    if (!user) {
      return res.status(404).json({ message: '用户不存在' });
    }

    // 验证当前密码
    const isMatch = await user.comparePassword(currentPassword);

    if (!isMatch) {
      return res.status(401).json({ message: '当前密码错误' });
    }

    // 更新密码
    user.password = newPassword;
    await user.save();

    res.status(200).json({
      success: true,
      message: '密码修改成功'
    });
  } catch (error) {
    console.error(error);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 用户登出
exports.logout = (req, res) => {
  // 在客户端删除token即可，服务器不需要做特殊处理
  res.status(200).json({
    success: true,
    message: '登出成功'
  });
};