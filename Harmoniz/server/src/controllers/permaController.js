const { Op } = require('sequelize');
const { getPerma } = require('../models');

// 获取模型实例的辅助函数
const getModel = () => {
  const Perma = getPerma();
  if (!Perma) {
    throw new Error('Perma模型尚未初始化');
  }
  return Perma;
};


// 获取用户的PERMA数据
exports.getUserPermaData = async (req, res) => {
  try {
    const permaData = await getModel().findOne({
      where: { userId: req.user.id },
      order: [['createdAt', 'DESC']]
    });

    if (!permaData) {
      return res.status(404).json({ message: '未找到PERMA数据' });
    }

    res.status(200).json(permaData);
  } catch (error) {
    console.error(error);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 更新用户的PERMA数据
exports.updateUserPermaData = async (req, res) => {
  try {
    const { positiveEmotion, engagement, relationships, meaning, accomplishment } = req.body;

    // 验证输入
    if (!positiveEmotion || !engagement || !relationships || !meaning || !accomplishment) {
      return res.status(400).json({ message: '所有PERMA维度都需要填写' });
    }

    // 创建新的PERMA记录
    const newPermaData = await getModel().create({
      userId: req.user.id,
      positiveEmotion,
      engagement,
      relationships,
      meaning,
      accomplishment,
      date: new Date()
    });

    res.status(201).json(newPermaData);
  } catch (error) {
    console.error(error);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 生成PERMA报告
exports.generatePermaReport = async (req, res) => {
  try {
    // 获取最近7天的PERMA数据
    const sevenDaysAgo = new Date();
    sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);

    const permaData = await getModel().findAll({
      where: {
        userId: req.user.id,
        createdAt: { [Op.gte]: sevenDaysAgo }
      },
      order: [['createdAt', 'ASC']]
    });

    if (!permaData.length) {
      return res.status(404).json({ message: '没有足够的数据生成报告' });
    }

    // 计算平均值
    const avgPositiveEmotion = permaData.reduce((sum, item) => sum + item.positiveEmotion, 0) / permaData.length;
    const avgEngagement = permaData.reduce((sum, item) => sum + item.engagement, 0) / permaData.length;
    const avgRelationships = permaData.reduce((sum, item) => sum + item.relationships, 0) / permaData.length;
    const avgMeaning = permaData.reduce((sum, item) => sum + item.meaning, 0) / permaData.length;
    const avgAccomplishment = permaData.reduce((sum, item) => sum + item.accomplishment, 0) / permaData.length;

    // 生成报告
    const report = {
      userId: req.user.id,
      period: 'weekly',
      startDate: sevenDaysAgo,
      endDate: new Date(),
      averages: {
        positiveEmotion: Math.round(avgPositiveEmotion),
        engagement: Math.round(avgEngagement),
        relationships: Math.round(avgRelationships),
        meaning: Math.round(avgMeaning),
        accomplishment: Math.round(avgAccomplishment)
      },
      trends: {
        positiveEmotion: avgPositiveEmotion > permaData[0].positiveEmotion ? 'up' : 'down',
        engagement: avgEngagement > permaData[0].engagement ? 'up' : 'down',
        relationships: avgRelationships > permaData[0].relationships ? 'up' : 'down',
        meaning: avgMeaning > permaData[0].meaning ? 'up' : 'down',
        accomplishment: avgAccomplishment > permaData[0].accomplishment ? 'up' : 'down'
      },
      recommendations: generateRecommendations({
        positiveEmotion: avgPositiveEmotion,
        engagement: avgEngagement,
        relationships: avgRelationships,
        meaning: avgMeaning,
        accomplishment: avgAccomplishment
      })
    };

    res.status(200).json(report);
  } catch (error) {
    console.error(error);
    res.status(500).json({ message: '服务器错误' });
  }
};

// 生成个性化推荐
function generateRecommendations(permaScores) {
  const recommendations = [];

  if (permaScores.positiveEmotion < 60) {
    recommendations.push('尝试每天记录3件让你感恩的事情，这有助于提升积极情绪。');
  }

  if (permaScores.engagement < 60) {
    recommendations.push('找出你感兴趣的活动，每天投入至少30分钟，提高专注力。');
  }

  if (permaScores.relationships < 60) {
    recommendations.push('每周安排一次与亲友的见面或视频通话，加强人际关系。');
  }

  if (permaScores.meaning < 60) {
    recommendations.push('思考你的核心价值观，并尝试将它们融入日常决策中。');
  }

  if (permaScores.accomplishment < 60) {
    recommendations.push('设定具体、可实现的小目标，并在完成后给自己奖励。');
  }

  // 如果所有分数都很高
  if (recommendations.length === 0) {
    recommendations.push('恭喜你！你的生活平衡状态非常好。尝试帮助他人实现他们的平衡吧。');
  }

  return recommendations;
}