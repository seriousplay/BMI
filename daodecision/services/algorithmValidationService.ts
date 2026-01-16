/**
 * 命理算法验证服务
 * 核心功能：使用历史名人八字验证能量算法准确性
 * 技术护城河：算法准确度验证系统
 */

import { UserProfile, BaziChart, DaYunInfo, DestinyEnergyPoint, WuXing } from '../types';
import { calculateBazi } from './baziService';
import { calculateDaYunList } from './baziService';
import { calculateAdvancedEnergy, calculateFullLifecycleEnergyCurve } from './advancedEnergyService';
import { analyzeFatePattern } from './fatePatternService';

// ==========================================
// 历史名人八字数据库
// ==========================================

export interface HistoricalFigure {
  id: string;
  name: string;
  title: string;
  birthYear: number;
  birthMonth: number;
  birthDay: number;
  birthHour: number;
  gender: 'male' | 'female';
  keyEvents: Array<{
    age: number;
    year: number;
    event: string;
    energyExpected: 'high' | 'medium' | 'low';
    actualOutcome: 'success' | 'failure' | 'mixed';
  }>;
  description: string;
}

/**
 * 历史名人数据库
 * 包含：政治家、企业家、艺术家、科学家等
 */
export const HISTORICAL_FIGURES: HistoricalFigure[] = [
  {
    id: 'zhang_jia',
    name: '李嘉诚',
    title: '香港首富、长江集团创始人',
    birthYear: 1928,
    birthMonth: 6,
    birthDay: 13,
    birthHour: 8, // 辰时
    gender: 'male',
    keyEvents: [
      { age: 20, year: 1948, event: '创办长江塑胶厂', energyExpected: 'high', actualOutcome: 'success' },
      { age: 30, year: 1958, event: '进军房地产', energyExpected: 'high', actualOutcome: 'success' },
      { age: 45, year: 1973, event: '石油危机，股市大跌', energyExpected: 'low', actualOutcome: 'mixed' },
      { age: 50, year: 1979, event: '收购和记黄埔', energyExpected: 'high', actualOutcome: 'success' },
      { age: 65, year: 1993, event: '分家给两儿子', energyExpected: 'medium', actualOutcome: 'success' },
      { age: 70, year: 1998, event: '亚洲金融危机', energyExpected: 'low', actualOutcome: 'mixed' },
      { age: 80, year: 2008, event: '全球金融危机', energyExpected: 'medium', actualOutcome: 'mixed' },
      { age: 90, year: 2018, event: '正式退休', energyExpected: 'medium', actualOutcome: 'success' }
    ],
    description: '从难民到首富，典型的商界传奇'
  },
  {
    id: 'ma_yun',
    name: '马云',
    title: '阿里巴巴创始人',
    birthYear: 1964,
    birthMonth: 9,
    birthDay: 10,
    birthHour: 8, // 辰时
    gender: 'male',
    keyEvents: [
      { age: 30, year: 1994, event: '首次接触互联网', energyExpected: 'high', actualOutcome: 'success' },
      { age: 35, year: 1999, event: '创立阿里巴巴', energyExpected: 'high', actualOutcome: 'success' },
      { age: 40, year: 2004, event: '阿里巴巴上市', energyExpected: 'high', actualOutcome: 'success' },
      { age: 50, year: 2014, event: '阿里巴巴再次上市', energyExpected: 'high', actualOutcome: 'success' },
      { age: 54, year: 2018, event: '蚂蚁金服准备上市', energyExpected: 'high', actualOutcome: 'mixed' },
      { age: 56, year: 2020, event: '蚂蚁金服上市失败', energyExpected: 'low', actualOutcome: 'failure' }
    ],
    description: '互联网时代的企业家代表'
  },
  {
    id: 'qin_shihuang',
    name: '秦始皇',
    title: '中国第一位皇帝',
    birthYear: -259,
    birthMonth: 1,
    birthDay: 1,
    birthHour: 8,
    gender: 'male',
    keyEvents: [
      { age: 13, year: -246, event: '即位为秦王', energyExpected: 'medium', actualOutcome: 'success' },
      { age: 22, year: -237, event: '亲政', energyExpected: 'high', actualOutcome: 'success' },
      { age: 35, year: -224, event: '统一六国', energyExpected: 'high', actualOutcome: 'success' },
      { age: 40, year: -219, event: '修建长城', energyExpected: 'medium', actualOutcome: 'mixed' },
      { age: 50, year: -209, event: '驾崩', energyExpected: 'low', actualOutcome: 'failure' }
    ],
    description: '千古一帝，统一中国'
  },
  {
    id: 'li_bai',
    name: '李白',
    title: '诗仙',
    birthYear: 701,
    birthMonth: 2,
    birthDay: 28,
    birthHour: 8,
    gender: 'male',
    keyEvents: [
      { age: 20, year: 721, event: '离家远游', energyExpected: 'high', actualOutcome: 'success' },
      { age: 30, year: 731, event: '结识杜甫', energyExpected: 'high', actualOutcome: 'success' },
      { age: 42, year: 743, event: '入长安待诏', energyExpected: 'high', actualOutcome: 'mixed' },
      { age: 50, year: 751, event: '安史之乱开始', energyExpected: 'low', actualOutcome: 'failure' },
      { age: 62, year: 763, event: '去世', energyExpected: 'low', actualOutcome: 'failure' }
    ],
    description: '浪漫主义诗人代表'
  },
  {
    id: 'du_fu',
    name: '杜甫',
    title: '诗圣',
    birthYear: 712,
    birthMonth: 2,
    birthDay: 12,
    birthHour: 8,
    gender: 'male',
    keyEvents: [
      { age: 20, year: 732, event: '漫游吴越', energyExpected: 'medium', actualOutcome: 'mixed' },
      { age: 30, year: 742, event: '落第', energyExpected: 'low', actualOutcome: 'failure' },
      { age: 35, year: 747, event: '献赋', energyExpected: 'medium', actualOutcome: 'mixed' },
      { age: 45, year: 757, event: '安史之乱中流亡', energyExpected: 'low', actualOutcome: 'failure' },
      { age: 50, year: 762, event: '去世', energyExpected: 'low', actualOutcome: 'failure' }
    ],
    description: '现实主义诗人代表'
  },
  {
    id: 'su_shi',
    name: '苏轼',
    title: '东坡居士',
    birthYear: 1037,
    birthMonth: 1,
    birthDay: 8,
    birthHour: 8,
    gender: 'male',
    keyEvents: [
      { age: 20, year: 1057, event: '进士及第', energyExpected: 'high', actualOutcome: 'success' },
      { age: 30, year: 1067, event: '反对新法被贬', energyExpected: 'low', actualOutcome: 'mixed' },
      { age: 40, year: 1077, event: '乌台诗案', energyExpected: 'low', actualOutcome: 'failure' },
      { age: 50, year: 1087, event: '被贬惠州', energyExpected: 'low', actualOutcome: 'mixed' },
      { age: 60, year: 1097, event: '被贬儋州', energyExpected: 'low', actualOutcome: 'mixed' },
      { age: 64, year: 1101, event: '去世', energyExpected: 'medium', actualOutcome: 'mixed' }
    ],
    description: '文学艺术全才'
  },
  {
    id: 'kangxi',
    name: '康熙',
    title: '清朝皇帝',
    birthYear: 1654,
    birthMonth: 5,
    birthDay: 4,
    birthHour: 8,
    gender: 'male',
    keyEvents: [
      { age: 8, year: 1662, event: '即位', energyExpected: 'medium', actualOutcome: 'success' },
      { age: 15, year: 1669, event: '亲政', energyExpected: 'high', actualOutcome: 'success' },
      { age: 20, year: 1674, event: '平定三藩之乱开始', energyExpected: 'low', actualOutcome: 'mixed' },
      { age: 30, year: 1684, event: '平定三藩', energyExpected: 'high', actualOutcome: 'success' },
      { age: 35, year: 1689, event: '收复台湾', energyExpected: 'high', actualOutcome: 'success' },
      { age: 40, year: 1694, event: '征讨噶尔丹', energyExpected: 'medium', actualOutcome: 'mixed' },
      { age: 50, year: 1704, event: '编纂康熙字典', energyExpected: 'high', actualOutcome: 'success' },
      { age: 60, year: 1714, event: '九子夺嫡开始', energyExpected: 'low', actualOutcome: 'mixed' },
      { age: 69, year: 1723, event: '驾崩', energyExpected: 'low', actualOutcome: 'failure' }
    ],
    description: '千古一帝，开创盛世'
  }
];

// ==========================================
// 算法验证结果
// ==========================================

export interface AlgorithmValidationResult {
  figureId: string;
  figureName: string;
  patternType: string;
  patternDescription: string;
  energyCurve: DestinyEnergyPoint[];
  validationTests: Array<{
    age: number;
    year: number;
    event: string;
    expectedEnergy: 'high' | 'medium' | 'low';
    calculatedEnergy: number;
    actualOutcome: 'success' | 'failure' | 'mixed';
    isMatch: boolean;
    energyAccuracy: number; // 0-1
  }>;
  accuracy: {
    overall: number; // 0-100
    highEnergyEvents: number;
    mediumEnergyEvents: number;
    lowEnergyEvents: number;
    correctPredictions: number;
    totalEvents: number;
  };
  insights: string[];
}

// ==========================================
// 核心验证函数
// ==========================================

/**
 * 验证算法对单个历史人物的准确性
 */
export const validateAlgorithmForFigure = async (
  figure: HistoricalFigure
): Promise<AlgorithmValidationResult> => {
  // 1. 构建用户档案
  const userProfile: UserProfile = {
    name: figure.name,
    birthDate: `${figure.birthYear}-${String(figure.birthMonth).padStart(2, '0')}-${String(figure.birthDay).padStart(2, '0')}`,
    birthTime: `${String(figure.birthHour).padStart(2, '0')}:00`,
    gender: figure.gender,
    locationName: '北京',
    longitude: 116.4074,
    latitude: 39.9042,
    timezoneOffset: 480
  };

  // 2. 计算八字
  const bazi = calculateBazi(userProfile);
  
  // 3. 计算大运
  const daYunList = calculateDaYunList(userProfile);
  
  // 4. 分析格局
  const pattern = analyzeFatePattern(bazi);
  
  // 5. 计算全生命周期能量曲线
  const energyCurve = calculateFullLifecycleEnergyCurve(
    userProfile,
    bazi,
    daYunList,
    0,
    figure.keyEvents[figure.keyEvents.length - 1].age + 10
  );
  
  // 6. 验证关键事件
  const validationTests = figure.keyEvents.map(event => {
    const energyPoint = energyCurve.find(ep => ep.age === event.age);
    const calculatedEnergy = energyPoint?.totalEnergy || 50;
    
    // 判断能量等级
    let calculatedLevel: 'high' | 'medium' | 'low';
    if (calculatedEnergy >= 65) calculatedLevel = 'high';
    else if (calculatedEnergy >= 45) calculatedLevel = 'medium';
    else calculatedLevel = 'low';
    
    // 判断是否匹配
    const isMatch = calculatedLevel === event.energyExpected;
    
    // 计算准确度
    let energyAccuracy = 0;
    if (isMatch) {
      energyAccuracy = 1;
    } else if (
      (event.energyExpected === 'high' && calculatedLevel === 'medium') ||
      (event.energyExpected === 'low' && calculatedLevel === 'medium')
    ) {
      energyAccuracy = 0.5; // 差一级
    }
    
    return {
      ...event,
      calculatedEnergy,
      isMatch,
      energyAccuracy
    };
  });
  
  // 7. 计算总体准确度
  const correctPredictions = validationTests.filter(t => t.isMatch).length;
  const totalEvents = validationTests.length;
  const overallAccuracy = (correctPredictions / totalEvents) * 100;
  
  // 8. 生成洞察
  const insights: string[] = [];
  insights.push(`命局格局：${pattern.description}`);
  insights.push(`命局强弱评分：${pattern.strengthScore}/100`);
  insights.push(`喜用五行：${pattern.favorableWuXings.join('、') || '无'}`);
  insights.push(`忌神五行：${pattern.unfavorableWuXings.join('、') || '无'}`);
  
  // 分析匹配情况
  const highEvents = validationTests.filter(t => t.expectedEnergy === 'high');
  const mediumEvents = validationTests.filter(t => t.expectedEnergy === 'medium');
  const lowEvents = validationTests.filter(t => t.expectedEnergy === 'low');
  
  const highAccuracy = highEvents.filter(t => t.isMatch).length / highEvents.length;
  const mediumAccuracy = mediumEvents.filter(t => t.isMatch).length / mediumEvents.length;
  const lowAccuracy = lowEvents.filter(t => t.isMatch).length / lowEvents.length;
  
  if (highAccuracy >= 0.7) {
    insights.push('✅ 高能量事件预测准确');
  } else {
    insights.push('⚠️ 高能量事件预测有偏差');
  }
  
  if (lowAccuracy >= 0.7) {
    insights.push('✅ 低能量事件预测准确');
  } else {
    insights.push('⚠️ 低能量事件预测有偏差');
  }
  
  return {
    figureId: figure.id,
    figureName: figure.name,
    patternType: pattern.pattern,
    patternDescription: pattern.description,
    energyCurve,
    validationTests,
    accuracy: {
      overall: Math.round(overallAccuracy),
      highEnergyEvents: highEvents.length,
      mediumEnergyEvents: mediumEvents.length,
      lowEnergyEvents: lowEvents.length,
      correctPredictions,
      totalEvents
    },
    insights
  };
};

/**
 * 批量验证算法（对多个历史人物）
 */
export const validateAlgorithmBatch = async (
  figures: HistoricalFigure[] = HISTORICAL_FIGURES
): Promise<{
  overallAccuracy: number;
  individualResults: AlgorithmValidationResult[];
  summary: {
    totalFigures: number;
    avgAccuracy: number;
    bestFigure: string;
    worstFigure: string;
    byPattern: Record<string, number>;
  };
  recommendations: string[];
}> => {
  const results: AlgorithmValidationResult[] = [];
  
  // 逐个验证
  for (const figure of figures) {
    const result = await validateAlgorithmForFigure(figure);
    results.push(result);
  }
  
  // 计算总体准确度
  const avgAccuracy = results.reduce((sum, r) => sum + r.accuracy.overall, 0) / results.length;
  
  // 找出最好和最差
  const sortedByAccuracy = [...results].sort((a, b) => b.accuracy.overall - a.accuracy.overall);
  const bestFigure = sortedByAccuracy[0];
  const worstFigure = sortedByAccuracy[sortedByAccuracy.length - 1];
  
  // 按格局类型统计
  const byPattern: Record<string, { total: number; accuracy: number }> = {};
  results.forEach(result => {
    if (!byPattern[result.patternType]) {
      byPattern[result.patternType] = { total: 0, accuracy: 0 };
    }
    byPattern[result.patternType].total++;
    byPattern[result.patternType].accuracy += result.accuracy.overall;
  });
  
  const byPatternAccuracy: Record<string, number> = {};
  Object.keys(byPattern).forEach(pattern => {
    byPatternAccuracy[pattern] = Math.round(byPattern[pattern].accuracy / byPattern[pattern].total);
  });
  
  // 生成建议
  const recommendations: string[] = [];
  
  if (avgAccuracy >= 70) {
    recommendations.push('✅ 算法整体准确度高，可投入使用');
  } else if (avgAccuracy >= 60) {
    recommendations.push('⚠️ 算法准确度中等，建议优化特定格局');
  } else {
    recommendations.push('❌ 算法准确度较低，需要重新校准');
  }
  
  // 找出准确度低的格局
  const lowAccuracyPatterns = Object.entries(byPatternAccuracy)
    .filter(([_, accuracy]) => accuracy < 60)
    .map(([pattern, _]) => pattern);
  
  if (lowAccuracyPatterns.length > 0) {
    recommendations.push(`⚠️ 以下格局需要优化：${lowAccuracyPatterns.join('、')}`);
  }
  
  return {
    overallAccuracy: Math.round(avgAccuracy),
    individualResults: results,
    summary: {
      totalFigures: results.length,
      avgAccuracy: Math.round(avgAccuracy),
      bestFigure: bestFigure.figureName,
      worstFigure: worstFigure.figureName,
      byPattern: byPatternAccuracy
    },
    recommendations
  };
};

// ==========================================
// AI交叉验证接口
// ==========================================

/**
 * 使用AI模型交叉验证算法
 * 可调用DeepSeek、千问、Gemini等
 */
export const crossValidateWithAI = async (
  figure: HistoricalFigure,
  bazi: BaziChart,
  energyCurve: DestinyEnergyPoint[],
  aiProvider: 'deepseek' | 'tongyi' | 'gemini' = 'deepseek'
): Promise<{
  provider: string;
  aiInsights: string[];
  aiAccuracy: number;
  algorithmAccuracy: number;
  comparison: string;
}> => {
  // TODO: 集成AI模型进行交叉验证
  // 这里可以调用不同的AI模型，让AI分析八字能量，并与我们的算法对比
  
  return {
    provider: aiProvider,
    aiInsights: [],
    aiAccuracy: 0,
    algorithmAccuracy: 0,
    comparison: 'AI交叉验证功能待实现'
  };
};

// ==========================================
// 导出
// ==========================================
