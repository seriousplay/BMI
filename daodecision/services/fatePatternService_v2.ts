/**
 * 命局格局分析服务 v2.0
 * 基于传统命理学标准，重构格局判断逻辑
 */

import { BaziChart } from '../types.ts';

// ==========================================
// 五行生克关系
// ==========================================

const WUXING = {
  木: ['甲', '乙', '寅', '卯'],
  火: ['丙', '丁', '巳', '午'],
  土: ['戊', '己', '辰', '戌', '丑', '未'],
  金: ['庚', '辛', '申', '酉'],
  水: ['壬', '癸', '亥', '子']
};

// 五行生克
const WUXING_SHENGKE: Record<string, { sheng: string, ke: string, bei_sheng: string, bei_ke: string }> = {
  木: { sheng: '火', ke: '土', bei_sheng: '水', bei_ke: '金' },
  火: { sheng: '土', ke: '金', bei_sheng: '木', bei_ke: '水' },
  土: { sheng: '金', ke: '水', bei_sheng: '火', bei_ke: '木' },
  金: { sheng: '水', ke: '木', bei_sheng: '土', bei_ke: '火' },
  水: { sheng: '木', ke: '火', bei_sheng: '金', bei_ke: '土' }
};

// 地支本气
const ZHI_BENQI: Record<string, string> = {
  子: '水', 丑: '土', 寅: '木', 卯: '木',
  辰: '土', 巳: '火', 午: '火', 未: '土',
  申: '金', 酉: '金', 戌: '土', 亥: '水'
};

// 天干五行
const GAN_WUXING: Record<string, string> = {
  '甲': '木', '乙': '木', '丙': '火', '丁': '火', 
  '戊': '土', '己': '土', '庚': '金', '辛': '金', 
  '壬': '水', '癸': '水'
};

// ==========================================
// 格局判断核心逻辑
// ==========================================

export interface FatePatternV2 {
  pattern: string;
  patternType: '强局' | '弱局' | '从局';
  description: string;
  dayMaster: string;
  dayMasterElement: string;
  monthBranch: string;
  monthBranchElement: string;
  relationship: string; // 日干与月令关系
  hasRoot: boolean; // 日元是否有根
  rootDescription: string;
  strengthScore: number; // 0-100
  favorableWuXings: string[]; // 喜用五行
  unfavorableWuXings: string[]; // 忌神五行
  recommendations: string[];
}

/**
 * 分析命局格局（v2.0 - 基于传统命理学）
 */
export const analyzeFatePatternV2 = (bazi: Partial<BaziChart>): FatePatternV2 => {
  // 1. 提取关键信息
  const dayMaster = bazi.dayColumn[0]; // 日干，如'壬'
  const dayMasterElement = GAN_WUXING[dayMaster]; // 日干五行，如'水'
  const monthBranch = bazi.monthColumn[1]; // 月令，如'亥'
  const monthBranchElement = ZHI_BENQI[monthBranch]; // 月令五行，如'水'

  // 2. 判断日干与月令关系
  const relationship = getRelationship(dayMasterElement, monthBranchElement);
  
  // 3. 判断日元是否有根
  const hasRoot = checkHasRoot(bazi, dayMasterElement);
  
  // 4. 判断格局类型
  let patternType: '强局' | '弱局' | '从局';
  let pattern = '';
  
  if (!hasRoot) {
    // 日元无根，判断从局
    patternType = '从局';
    pattern = determineCongPattern(bazi, dayMasterElement);
  } else {
    // 日元有根，判断强局或弱局
    if (relationship === '同我' || relationship === '月令生日干') {
      patternType = '强局';
      pattern = relationship === '同我' ? '命旺局' : '印重局';
    } else {
      patternType = '弱局';
      if (relationship === '月令克日干') {
        pattern = '官杀弱局';
      } else if (relationship === '日干克月令') {
        pattern = '财星弱局';
      } else if (relationship === '日干生月令') {
        pattern = '食伤弱局';
      }
    }
  }

  // 5. 计算命局强弱评分
  const strengthScore = calculateStrengthScore(bazi, patternType, relationship);

  // 6. 确定喜忌五行
  const { favorableWuXings, unfavorableWuXings } = determineFavorableUnfavorable(
    patternType,
    pattern,
    dayMasterElement,
    bazi
  );

  // 7. 生成建议
  const recommendations = generateRecommendations(
    pattern,
    patternType,
    dayMasterElement,
    favorableWuXings,
    unfavorableWuXings
  );

  // 8. 生成描述
  const description = generateDescription(
    pattern,
    patternType,
    relationship,
    hasRoot,
    dayMaster,
    dayMasterElement,
    monthBranch,
    monthBranchElement
  );

  return {
    pattern,
    patternType,
    description,
    dayMaster,
    dayMasterElement,
    monthBranch,
    monthBranchElement,
    relationship,
    hasRoot,
    rootDescription: hasRoot 
      ? '日元有根，四柱中有同类支撑'
      : '日元无根，四柱中无同类支撑',
    strengthScore,
    favorableWuXings,
    unfavorableWuXings,
    recommendations
  };
};

/**
 * 获取日干与月令的关系
 */
const getRelationship = (dayElement: string, monthElement: string): string => {
  if (dayElement === monthElement) {
    return '同我'; // 命旺局
  }

  const shengke = WUXING_SHENGKE[dayElement];
  
  if (monthElement === shengke.sheng) {
    return '日干生月令'; // 食伤弱局
  } else if (monthElement === shengke.ke) {
    return '日干克月令'; // 财星弱局
  } else if (monthElement === shengke.bei_sheng) {
    return '月令生日干'; // 印重局（强）
  } else if (monthElement === shengke.bei_ke) {
    return '月令克日干'; // 官杀弱局
  }

  return '未知';
};

/**
 * 判断日元是否有根
 */
const checkHasRoot = (bazi: Partial<BaziChart>, dayElement: string): boolean => {
  // 日元有根的条件：四柱中有同类天干或地支本气
  const pillars = [bazi.yearColumn, bazi.monthColumn, bazi.dayColumn, bazi.timeColumn];
  
  for (const pillar of pillars) {
    const gan = pillar[0];
    const zhi = pillar[1];
    
    // 检查天干是否同类
    if (GAN_WUXING[gan] === dayElement && gan !== bazi.dayColumn[0]) {
      return true;
    }
    
    // 检查地支是否同类
    if (ZHI_BENQI[zhi] === dayElement && zhi !== bazi.dayColumn[1]) {
      return true;
    }
  }

  return false;
};

/**
 * 判断从局类型
 */
const determineCongPattern = (bazi: Partial<BaziChart>, dayElement: string): string => {
  // 统计各五行数量
  const counts = { 木: 0, 火: 0, 土: 0, 金: 0, 水: 0 };
  const pillars = [bazi.yearColumn, bazi.monthColumn, bazi.dayColumn, bazi.timeColumn];
  
  for (const pillar of pillars) {
    const gan = pillar[0];
    const zhi = pillar[1];
    counts[GAN_WUXING[gan]]++;
    counts[ZHI_BENQI[zhi]]++;
  }

  // 找出最旺的五行
  let maxCount = 0;
  let strongestWuXing = '';
  for (const [wuXing, count] of Object.entries(counts)) {
    if (count > maxCount) {
      maxCount = count;
      strongestWuXing = wuXing;
    }
  }

  // 判断从局类型
  const shengke = WUXING_SHENGKE[dayElement];
  
  if (strongestWuXing === shengke.bei_ke) {
    return '从杀局'; // 从官杀
  } else if (strongestWuXing === shengke.ke) {
    return '从财局'; // 从财
  } else if (strongestWuXing === shengke.sheng) {
    return '从儿局'; // 从食伤
  } else if (strongestWuXing === shengke.bei_sheng) {
    return '从印局'; // 从印
  }

  return '从局';
};

/**
 * 计算命局强弱评分
 */
const calculateStrengthScore = (
  bazi: Partial<BaziChart>,
  patternType: '强局' | '弱局' | '从局',
  relationship: string
): number => {
  // 基础分数
  let score = 50;

  if (patternType === '强局') {
    score = 75;
    if (relationship === '同我') {
      score += 10; // 命旺局加分
    } else if (relationship === '月令生日干') {
      score += 5; // 印重局加分
    }
  } else if (patternType === '弱局') {
    score = 45;
    if (relationship === '月令克日干') {
      score -= 5; // 官杀弱局减分
    }
  } else if (patternType === '从局') {
    score = 60; // 从局中等
  }

  // 限制在0-100之间
  return Math.max(0, Math.min(100, score));
};

/**
 * 确定喜用五行和忌神五行
 */
const determineFavorableUnfavorable = (
  patternType: '强局' | '弱局' | '从局',
  pattern: string,
  dayElement: string,
  bazi: Partial<BaziChart>
): { favorableWuXings: string[], unfavorableWuXings: string[] } => {
  const shengke = WUXING_SHENGKE[dayElement];
  const favorable: string[] = [];
  const unfavorable: string[] = [];

  if (patternType === '强局') {
    // 强局：喜财官食伤以抑强
    favorable.push(shengke.ke, shengke.sheng); // 克我的（官杀）和日干生的（食伤）
    unfavorable.push(shengke.bei_sheng, shengke.bei_ke); // 生日干的（印）和同我（比劫）
  } else if (patternType === '弱局') {
    // 弱局：喜印枭比劫以扶弱
    favorable.push(shengke.bei_sheng, shengke.bei_ke); // 生日干的（印）和同我（比劫）
    unfavorable.push(shengke.ke, shengke.sheng); // 克我的（官杀）和日干生的（食伤）
  } else if (patternType === '从局') {
    // 从局：从势
    if (pattern === '从杀局') {
      favorable.push(shengke.bei_ke); // 从杀，喜官杀
      unfavorable.push(shengke.bei_sheng); // 忌印
    } else if (pattern === '从财局') {
      favorable.push(shengke.ke); // 从财，喜财
      unfavorable.push(shengke.bei_ke); // 忌官杀
    } else if (pattern === '从儿局') {
      favorable.push(shengke.sheng); // 从儿，喜食伤
      unfavorable.push(shengke.bei_sheng); // 忌印
    } else if (pattern === '从印局') {
      favorable.push(shengke.bei_sheng); // 从印，喜印
      unfavorable.push(shengke.sheng); // 忌食伤
    }
  }

  return {
    favorableWuXings: favorable,
    unfavorableWuXings: unfavorable
  };
};

/**
 * 生成建议
 */
const generateRecommendations = (
  pattern: string,
  patternType: '强局' | '弱局' | '从局',
  dayElement: string,
  favorableWuXings: string[],
  unfavorableWuXings: string[]
): string[] => {
  const recommendations: string[] = [];

  if (patternType === '强局') {
    recommendations.push(
      '命局身旺，日主有力，宜积极进取，把握机遇',
      `喜用五行：${favorableWuXings.join('、')}，宜多接触相应行业和颜色`,
      `忌神五行：${unfavorableWuXings.join('、')}，宜避开相应元素`,
      '适合从事压力大、竞争激烈的工作，能激发潜能'
    );
  } else if (patternType === '弱局') {
    recommendations.push(
      '命局身弱，日主无力，宜稳重行事，寻求助力',
      `喜用五行：${favorableWuXings.join('、')}，宜多接触相应行业和颜色`,
      `忌神五行：${unfavorableWuXings.join('、')}，宜避开相应元素`,
      '适合从事团队合作、稳定发展的工作，不宜冒险'
    );
  } else if (patternType === '从局') {
    recommendations.push(
      '命局从局，日元无根，顺势而为，切勿逆势',
      `从${pattern}，喜用五行：${favorableWuXings.join('、')}`,
      `忌神五行：${unfavorableWuXings.join('、')}，避免违背命局`,
      '适合从事顺应命局的工作，发挥最大潜能'
    );
  }

  return recommendations;
};

/**
 * 生成描述
 */
const generateDescription = (
  pattern: string,
  patternType: '强局' | '弱局' | '从局',
  relationship: string,
  hasRoot: boolean,
  dayMaster: string,
  dayMasterElement: string,
  monthBranch: string,
  monthBranchElement: string
): string => {
  let desc = '';

  desc += `日主为${dayMaster}（${dayMasterElement}），月令为${monthBranch}（${monthBranchElement}）。`;
  desc += `日干与月令的关系是：${relationship}。`;
  desc += `日元${hasRoot ? '有根' : '无根'}。`;
  
  if (patternType === '强局') {
    desc += '命局身旺，日主有力，能量充足。';
    if (relationship === '同我') {
      desc += '命旺局，同我者旺，喜财官食伤以抑强，成就大业。';
    } else if (relationship === '月令生日干') {
      desc += '印重局，印枭生扶，喜财星破印，才华得以施展。';
    }
  } else if (patternType === '弱局') {
    desc += '命局身弱，日主无力，能量不足。';
    if (relationship === '月令克日干') {
      desc += '官杀弱局，官杀克身，压力较大，需印枭化解。';
    } else if (relationship === '日干克月令') {
      desc += '财星弱局，财多身弱，需比劫帮身。';
    } else if (relationship === '日干生月令') {
      desc += '食伤弱局，食伤泄秀，需印枭回护。';
    }
  } else if (patternType === '从局') {
    desc += '命局从局，日元无根，非扶抑局。';
    desc += `从${pattern}，顺势而为，切勿逆势，方能成功。`;
  }

  return desc;
};

// ==========================================
// 导出
// ==========================================
