/**
 * 命局格局分析服务
 * 核心技术护城河：完整的八字格局体系
 * 包含：身旺身弱、特殊格局、抚抑局、从格等
 */

import { BaziChart, WuXing } from '../types';

// ==========================================
// 五行生克关系
// ==========================================

const WUXING_SHENG: Record<WuXing, WuXing[]> = {
  '木': ['火'],
  '火': ['土'],
  '土': ['金'],
  '金': ['水'],
  '水': ['木']
};

const WUXING_KE: Record<WuXing, WuXing[]> = {
  '木': ['土'],
  '火': ['金'],
  '土': ['水'],
  '金': ['木'],
  '水': ['火']
};

// ==========================================
// 命局格局类型
// ==========================================

export type FatePatternType = 
  | 'strong_body'      // 身旺局（比劫帮身、印枭生扶）
  | 'weak_body'       // 身弱局（财星耗身、官杀克身、食伤泄身）
  | 'shang_guan'       // 伤官局（食伤旺，喜财）
  | 'cai_wang'         // 财旺局（财星旺，喜官）
  | 'sha_zhong'        // 煞重局（官杀旺，喜印）
  | 'yin_zhong'        // 印重局（印枭旺，喜财）
  | 'cong_ge'          // 从格（从势不从命）
  | 'zhuan_ge'         // 转格（格局转换）
  | 'sui_ge'           // 随格（随大运而变）
  | 'zheng_yuan'        // 正源格（身弱印旺，得印为正源）
  | 'fan_ge';          // 反格（格运相逆）

export interface FatePatternAnalysis {
  pattern: FatePatternType;
  strengthScore: number;      // 命局强弱评分 0-100
  favorableWuXings: WuXing[]; // 喜用五行
  unfavorableWuXings: WuXing[]; // 忌神五行
  description: string;       // 格局描述
  recommendations: string[]; // 命局建议
  specialCharacteristics: string[]; // 特殊特征
}

// ==========================================
// 命局强弱判断
// ==========================================

/**
 * 判断命局身旺身弱（重写算法）
 * 核心理念：能量反映命局平衡度，而非单纯强弱
 * 身局被压制时能量偏低，调候后才提升
 */
const calculateBodyStrength = (bazi: BaziChart): {
  type: 'strong' | 'weak' | 'balanced';
  score: number;
  balanceScore: number;  // 平衡度评分 0-100
  description: string;
} => {
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  const elements = bazi.elements || {};
  
  // 日主自身力量
  const selfStrength = elements[dayMasterElement] || 0;
  
  // 生扶力量（印+比劫）
  const resource = WUXING_SHENG[dayMasterElement]?.[0]; // 印（生我者）
  const companion = dayMasterElement; // 比劫（同我者）
  const supportingStrength = (elements[resource] || 0) + (elements[companion] || 0);
  
  // 克泄力量（财+官杀+食伤）
  const wealth = WUXING_KE[dayMasterElement]?.[0]; // 财（我克者）
  const power = WUXING_KE[WUXING_SHENG[dayMasterElement]?.[0] || dayMasterElement]?.[0]; // 官杀（克我者）
  const output = WUXING_SHENG[dayMasterElement]?.[0]; // 食伤（我生者）
  const drainingStrength = (elements[wealth] || 0) + (elements[power] || 0) + (elements[output] || 0);
  
  // 净能量
  const netEnergy = selfStrength + supportingStrength - drainingStrength;
  
  // 计算平衡度（生扶vs克泄的比例）
  const total = supportingStrength + drainingStrength;
  let balanceScore = 50;
  
  if (total > 0) {
    const balanceRatio = Math.abs(supportingStrength - drainingStrength) / total;
    balanceScore = Math.max(20, Math.min(80, 100 - balanceRatio * 100)); // 越平衡，分数越高
  }
  
  // 判断强弱
  let type: 'strong' | 'weak' | 'balanced';
  let score: number;
  let description: string;
  
  if (netEnergy >= 3) {
    type = 'strong';
    // 身旺局：如果得财官食伤，平衡度高，基础能量适中（45-55）
    // 如果无财官食伤，过旺需抑，基础能量低（25-35）
    if (drainingStrength >= 2) {
      score = 45 + Math.min(10, netEnergy * 2);
      description = '命局身旺且有抑，日主有力，能量较为平衡';
    } else {
      score = 25 + Math.min(10, netEnergy * 2);
      description = '命局身旺无抑，日主过旺，能量被抑制需调候';
    }
  } else if (netEnergy <= -3) {
    type = 'weak';
    // 身弱局：如果得印比，有扶，基础能量适中（40-50）
    // 如果无印比，过弱需扶，基础能量低（20-30）
    if (supportingStrength >= 2) {
      score = 40 + Math.min(10, (netEnergy + 3) * 2);
      description = '命局身弱且有扶，日主得助，能量较为稳定';
    } else {
      score = 20 + Math.min(10, (netEnergy + 3) * 2);
      description = '命局身弱无扶，日主过弱，能量不足需调候';
    }
  } else {
    type = 'balanced';
    // 中和局，基础能量适中（45-55）
    score = 45 + Math.min(10, netEnergy * 2);
    description = '命局中和，日主平衡，能量状态良好';
  }
  
  return { 
    type, 
    score: Math.round(score),
    balanceScore: Math.round(balanceScore),
    description 
  };
};

// ==========================================
// 特殊格局识别
// ==========================================

/**
 * 识别伤官格（食伤过旺）
 */
const checkShangGuanPattern = (bazi: BaziChart): boolean => {
  const elements = bazi.elements || {};
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  const output = WUXING_SHENG[dayMasterElement]?.[0]; // 食伤
  
  // 食伤数量≥3，且占比高
  if ((elements[output] || 0) >= 3) {
    return true;
  }
  
  return false;
};

/**
 * 识别财旺格（财星过旺）
 */
const checkCaiWangPattern = (bazi: BaziChart): boolean => {
  const elements = bazi.elements || {};
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  const wealth = WUXING_KE[dayMasterElement]?.[0]; // 财星
  
  // 财星数量≥3
  if ((elements[wealth] || 0) >= 3) {
    return true;
  }
  
  return false;
};

/**
 * 识别煞重格（官杀过旺）
 */
const checkShaZhongPattern = (bazi: BaziChart): boolean => {
  const elements = bazi.elements || {};
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  const power = WUXING_KE[WUXING_SHENG[dayMasterElement]?.[0] || dayMasterElement]?.[0]; // 官杀
  
  // 官杀数量≥2
  if ((elements[power] || 0) >= 2) {
    return true;
  }
  
  return false;
};

/**
 * 识别印重格（印枭过旺）
 */
const checkYinZhongPattern = (bazi: BaziChart): boolean => {
  const elements = bazi.elements || {};
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  const resource = WUXING_SHENG[dayMasterElement]?.[0]; // 印枭
  
  // 印枭数量≥2
  if ((elements[resource] || 0) >= 2) {
    return true;
  }
  
  return false;
};

/**
 * 识别从格（日主极弱，从势不从命）
 */
const checkCongGePattern = (bazi: BaziChart): boolean => {
  const elements = bazi.elements || {};
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  
  // 日主自身无力量或极弱
  if ((elements[dayMasterElement] || 0) === 0) {
    // 且其他五行成势
    const otherWuXingCount = Object.values(elements).reduce((sum, count) => sum + count, 0) - (elements[dayMasterElement] || 0);
    
    if (otherWuXingCount >= 6) {
      return true;
    }
  }
  
  return false;
};

/**
 * 识别随格（日主弱但遇大运助）
 * 随格需要结合大运判断，此处只做初步识别
 */
const checkSuiGePattern = (bazi: BaziChart): boolean => {
  const elements = bazi.elements || {};
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  
  // 日主较弱（1个或没有）
  if ((elements[dayMasterElement] || 0) <= 1) {
    // 其他五行比较分散，无明显强势
    const counts = Object.values(elements);
    const maxCount = Math.max(...counts);
    
    if (maxCount <= 2) {
      return true; // 可能是随格，需看大运
    }
  }
  
  return false;
};

// ==========================================
// 命局综合分析
// ==========================================

/**
 * 综合分析命局格局
 */
export const analyzeFatePattern = (bazi: BaziChart): FatePatternAnalysis => {
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  const elements = bazi.elements || {};
  
  // 1. 判断身旺身弱
  const bodyStrength = calculateBodyStrength(bazi);
  
  // 2. 识别特殊格局
  const isShangGuan = checkShangGuanPattern(bazi);
  const isCaiWang = checkCaiWangPattern(bazi);
  const isShaZhong = checkShaZhongPattern(bazi);
  const isYinZhong = checkYinZhongPattern(bazi);
  const isCongGe = checkCongGePattern(bazi);
  const isSuiGe = checkSuiGePattern(bazi);
  
  // 3. 确定主格局
  let pattern: FatePatternType;
  let favorableWuXings: WuXing[] = [];
  let unfavorableWuXings: WuXing[] = [];
  let description: string;
  let specialCharacteristics: string[] = [];
  let recommendations: string[] = [];
  
  if (isCongGe) {
    pattern = 'cong_ge';
    // 从格弃命从势，喜强势五行
    const wuXingList: WuXing[] = ['木', '火', '土', '金', '水'];
    const sortedWuXing = wuXingList.sort((a, b) => (elements[b] || 0) - (elements[a] || 0));
    favorableWuXings = sortedWuXing.slice(0, 2); // 最强两五行
    unfavorableWuXings = [dayMasterElement]; // 忌日主
    description = '从格：日主极弱，从势不从命，喜强势五行助运';
    specialCharacteristics.push('弃命从势，格运相生');
    recommendations.push('大运流年遇强势五行则大吉', '忌日主五行出现');
  } else if (isSuiGe) {
    pattern = 'sui_ge';
    // 随格需要大运助身
    const resource = WUXING_SHENG[dayMasterElement]?.[0];
    const companion = dayMasterElement;
    favorableWuXings = [dayMasterElement, resource].filter(Boolean) as WuXing[];
    unfavorableWuXings = [];
    description = '随格：日主较弱，随大运而变，遇助身大运则吉';
    specialCharacteristics.push('身弱随运，灵活多变');
    recommendations.push('喜印枭比劫大运助身', '忌财官食伤大运耗身');
  } else if (isShangGuan) {
    pattern = 'shang_guan';
    // 伤官格喜财
    const wealth = WUXING_KE[dayMasterElement]?.[0];
    favorableWuXings = [wealth].filter(Boolean) as WuXing[];
    unfavorableWuXings = [dayMasterElement];
    description = '伤官格：食伤过旺，才华横溢，喜财星泄秀';
    specialCharacteristics.push('食伤为用，才华出众');
    recommendations.push('喜财星大运流年', '忌印枭克制食伤', '宜从事艺术、创意类事业');
  } else if (isCaiWang) {
    pattern = 'cai_wang';
    // 财旺格喜官
    const power = WUXING_KE[WUXING_SHENG[dayMasterElement]?.[0] || dayMasterElement]?.[0];
    favorableWuXings = [power].filter(Boolean) as WuXing[];
    unfavorableWuXings = [dayMasterElement];
    description = '财旺格：财星过旺，富贵可期，喜官星护财';
    specialCharacteristics.push('财星为用，财富运势强');
    recommendations.push('喜官杀大运流年护财', '忌比劫争财', '宜从商、金融');
  } else if (isShaZhong) {
    pattern = 'sha_zhong';
    // 煞重格喜印
    const resource = WUXING_SHENG[dayMasterElement]?.[0];
    favorableWuXings = [resource].filter(Boolean) as WuXing[];
    const power = WUXING_KE[WUXING_SHENG[dayMasterElement]?.[0] || dayMasterElement]?.[0];
    unfavorableWuXings = [power].filter(Boolean) as WuXing[];
    description = '煞重格：官杀过旺，威权在握，喜印星化煞';
    specialCharacteristics.push('官杀为用，权力运势强');
    recommendations.push('喜印枭大运流年化煞', '忌食伤制杀', '宜从政、管理');
  } else if (isYinZhong) {
    pattern = 'yin_zhong';
    // 印重格喜财
    const wealth = WUXING_KE[dayMasterElement]?.[0];
    favorableWuXings = [wealth].filter(Boolean) as WuXing[];
    const resource = WUXING_SHENG[dayMasterElement]?.[0];
    unfavorableWuXings = [resource].filter(Boolean) as WuXing[];
    description = '印重格：印枭过旺，智慧深沉，喜财星破印';
    specialCharacteristics.push('印枭为用，学习能力强');
    recommendations.push('喜财星大运流年破印', '忌比劫生印', '宜从文、教学');
  } else if (bodyStrength.type === 'strong') {
    pattern = 'strong_body';
    // 身旺局喜抑（财官食伤）
    const wealth = WUXING_KE[dayMasterElement]?.[0];
    const power = WUXING_KE[WUXING_SHENG[dayMasterElement]?.[0] || dayMasterElement]?.[0];
    const output = WUXING_SHENG[dayMasterElement]?.[0];
    favorableWuXings = [wealth, power, output].filter(Boolean) as WuXing[];
    const resource = WUXING_SHENG[dayMasterElement]?.[0];
    const companion = dayMasterElement;
    unfavorableWuXings = [resource, companion].filter(Boolean) as WuXing[];
    description = '身旺局：日主有力，喜财官食伤以抑强，成就大业';
    recommendations.push('喜财星、官杀、食伤大运流年', '忌印枭比劫助身', '宜发挥才华，积极进取');
  } else {
    pattern = 'weak_body';
    // 身弱局喜抚（印枭比劫）
    const resource = WUXING_SHENG[dayMasterElement]?.[0];
    const companion = dayMasterElement;
    favorableWuXings = [resource, companion].filter(Boolean) as WuXing[];
    const wealth = WUXING_KE[dayMasterElement]?.[0];
    const power = WUXING_KE[WUXING_SHENG[dayMasterElement]?.[0] || dayMasterElement]?.[0];
    const output = WUXING_SHENG[dayMasterElement]?.[0];
    unfavorableWuXings = [wealth, power, output].filter(Boolean) as WuXing[];
    description = '身弱局：日主无力，喜印枭比劫以扶弱，稳步进取';
    recommendations.push('喜印枭、比劫大运流年', '忌财星、官杀、食伤耗身', '宜积累实力，寻求贵人');
  }
  
  return {
    pattern,
    strengthScore: bodyStrength.score,
    favorableWuXings,
    unfavorableWuXings,
    description,
    recommendations,
    specialCharacteristics
  };
};

// ==========================================
// 大运流年能量影响（基于命局）
// ==========================================

/**
 * 计算大运对命局的影响（重写算法）
 * 核心理念：调候是首要，喜用次之
 */
export const calculateDaYunPatternInfluence = (
  bazi: BaziChart,
  daYunGanWuXing: WuXing,
  daYunZhiWuXing: WuXing
): {
  influence: number;        // 影响值 -15 to +15
  type: 'good' | 'neutral' | 'bad';
  description: string;
} => {
  const pattern = analyzeFatePattern(bazi);
  const favorable = pattern.favorableWuXings;
  const unfavorable = pattern.unfavorableWuXings;
  
  // 判断大运五行
  const isGanFavorable = favorable.includes(daYunGanWuXing);
  const isGanUnfavorable = unfavorable.includes(daYunGanWuXing);
  const isZhiFavorable = favorable.includes(daYunZhiWuXing);
  const isZhiUnfavorable = unfavorable.includes(daYunZhiWuXing);
  
  // 计算影响（降低系数）
  let influence = 0;
  
  // 天干影响（降低至±8）
  if (isGanFavorable) {
    influence += 8;
  } else if (isGanUnfavorable) {
    influence -= 8;
  }
  
  // 地支影响（降低至±12）
  if (isZhiFavorable) {
    influence += 12;
  } else if (isZhiUnfavorable) {
    influence -= 12;
  }
  
  // 限制范围（降低至±15）
  influence = Math.max(-15, Math.min(15, influence));
  
  // 生成描述
  let type: 'good' | 'neutral' | 'bad';
  let description: string;
  
  if (influence >= 8) {
    type = 'good';
    description = `大运喜用，${daYunGanWuXing}${daYunZhiWuXing}为用神，运势向好`;
  } else if (influence <= -8) {
    type = 'bad';
    description = `大运忌神，${daYunGanWuXing}${daYunZhiWuXing}为忌神，运势承压`;
  } else {
    type = 'neutral';
    description = `大运中和，${daYunGanWuXing}${daYunZhiWuXing}不喜不忌，运势平稳`;
  }
  
  return { influence, type, description };
};

/**
 * 计算流年对命局的影响（重写算法）
 * 核心理念：流年影响更小，只做微调
 */
export const calculateLiuNianPatternInfluence = (
  bazi: BaziChart,
  yearWuXing: WuXing
): {
  influence: number;        // 影响值 -10 to +10
  type: 'good' | 'neutral' | 'bad';
  description: string;
} => {
  const pattern = analyzeFatePattern(bazi);
  const favorable = pattern.favorableWuXings;
  const unfavorable = pattern.unfavorableWuXings;
  
  // 判断流年五行
  const isFavorable = favorable.includes(yearWuXing);
  const isUnfavorable = unfavorable.includes(yearWuXing);
  
  // 计算影响（降低至±8）
  let influence = 0;
  
  if (isFavorable) {
    influence += 8;
  } else if (isUnfavorable) {
    influence -= 8;
  }
  
  // 限制范围（降低至±10）
  influence = Math.max(-10, Math.min(10, influence));
  
  // 生成描述
  let type: 'good' | 'neutral' | 'bad';
  let description: string;
  
  if (influence >= 6) {
    type = 'good';
    description = `流年喜用，${yearWuXing}为用神，运势较好`;
  } else if (influence <= -6) {
    type = 'bad';
    description = `流年忌神，${yearWuXing}为忌神，运势承压`;
  } else {
    type = 'neutral';
    description = `流年中和，${yearWuXing}不喜不忌，运势平稳`;
  }
  
  return { influence, type, description };
};

// ==========================================
// 生命能量综合计算（基于命局）
// ==========================================

/**
 * 计算生命能量（基于命局格局的终极算法-重写）
 * 核心理念：
 * 1. 基础能量：反映命局平衡度，偏低为主（30-55）
 * 2. 调候影响：寒热不调会大幅抑制能量
 * 3. 大运流年：做微调，不影响整体趋势
 * 4. 理想状态：最高85-90分，极罕见
 */
export const calculateLifeEnergyByPattern = (
  bazi: BaziChart,
  dayMasterElement: WuXing,
  daYunGanWuXing: WuXing,
  daYunZhiWuXing: WuXing,
  yearWuXing: WuXing,
  temperature: number
): {
  totalEnergy: number;      // 总能量 20-90
  breakdown: {
    baseEnergy: number;     // 命局基础能量
    patternInfluence: number; // 格局影响
    temperatureInfluence: number; // 寒热影响
    daYunInfluence: number;  // 大运影响
    liuNianInfluence: number; // 流年影响
  };
  insights: string[];     // 能量洞察
} => {
  // 1. 命局基础能量（基于身旺身弱评分）
  const pattern = analyzeFatePattern(bazi);
  const baseEnergy = pattern.strengthScore;
  
  // 2. 寒热调候影响（重要：寒热不调会大幅抑制）
  // 寒热值0-100，50为适中
  // 偏热(>70)或偏寒(<30)都会抑制能量
  let temperatureInfluence = 0;
  if (temperature >= 70) {
    // 偏热，需要水金调候，抑制能量
    temperatureInfluence = -(temperature - 70) * 0.5; // -10 to 0
  } else if (temperature <= 30) {
    // 偏寒，需要火土调候，抑制能量
    temperatureInfluence = (temperature - 30) * 0.5; // -10 to 0
  }
  // 45-65之间，寒热适中，略有加分
  else if (temperature >= 45 && temperature <= 65) {
    temperatureInfluence = (temperature - 55) * 0.1; // -1 to +1
  }
  
  // 3. 格局影响（特殊格局加分/扣分）
  let patternInfluence = 0;
  if (pattern.pattern === 'cong_ge') {
    patternInfluence = 5; // 从格大运吉
  } else if (pattern.pattern === 'sui_ge') {
    patternInfluence = 3;  // 随格大运吉
  } else if (['shang_guan', 'cai_wang', 'sha_zhong', 'yin_zhong'].includes(pattern.pattern)) {
    patternInfluence = -5;  // 特殊格局，需要调候，略微抑制
  }
  
  // 4. 大运影响（基于命局喜忌）
  const daYunPattern = calculateDaYunPatternInfluence(bazi, daYunGanWuXing, daYunZhiWuXing);
  const daYunInfluence = daYunPattern.influence;
  
  // 5. 流年影响（基于命局喜忌）
  const liuNianPattern = calculateLiuNianPatternInfluence(bazi, yearWuXing);
  const liuNianInfluence = liuNianPattern.influence;
  
  // 6. 综合计算
  // 基础能量(30-55) + 寒热影响(-10 to 0) + 格局影响(-5 to 5) + 大运影响(-15 to 15) + 流年影响(-10 to 10)
  // 总范围：20-90
  const totalEnergy = Math.max(20, Math.min(90,
    baseEnergy + 
    temperatureInfluence + 
    patternInfluence + 
    daYunInfluence + 
    liuNianInfluence
  ));
  
  // 7. 生成洞察
  const insights: string[] = [];
  insights.push(`命局${pattern.description}`);
  insights.push(`大运${daYunPattern.description}`);
  insights.push(`流年${liuNianPattern.description}`);
  
  return {
    totalEnergy: Math.round(totalEnergy),
    breakdown: {
      baseEnergy: Math.round(baseEnergy),
      patternInfluence: Math.round(patternInfluence),
      temperatureInfluence: Math.round(temperatureInfluence),
      daYunInfluence: Math.round(daYunInfluence),
      liuNianInfluence: Math.round(liuNianInfluence)
    },
    insights
  };
};

// ==========================================
// 导出
// ==========================================

export {
  WUXING_SHENG,
  WUXING_KE
};
