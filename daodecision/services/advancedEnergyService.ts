/**
 * 高级能量计算服务 - 融合传统八字核心理论
 * 包含：寒热调候、病药识别、能量断点、命局格局、生命季节等
 * 核心算法：格局分析 × 寒热调候 × 病药识别 × 断点识别 = 综合生命能量
 */

import { UserProfile, BaziChart, DaYunInfo, WuXing, DestinyEnergyPoint } from '../types';
import { 
  analyzeFatePattern,
  calculateDaYunPatternInfluence,
  calculateLiuNianPatternInfluence,
  calculateLifeEnergyByPattern,
  FatePatternType
} from './fatePatternService';

// ==========================================
// 核心理论：寒热调候系统
// ==========================================

/**
 * 五行寒热属性
 * 火：热、土：暖、木：温、金：凉、水：寒
 */
const WUXING_TEMPERATURE: Record<WuXing, { value: number; label: string; season: string }> = {
  '火': { value: 100, label: '极热', season: '夏季' },
  '土': { value: 60, label: '温暖', season: '四季末月' },
  '木': { value: 40, label: '温和', season: '春季' },
  '金': { value: 20, label: '凉爽', season: '秋季' },
  '水': { value: 0, label: '极寒', season: '冬季' }
};

/**
 * 月支寒热属性（更精确的季节判断）
 */
const MONTH_ZHI_TEMPERATURE: Record<string, { value: number; season: string }> = {
  '寅': { value: 35, season: '早春' },   // 立春后，渐暖
  '卯': { value: 50, season: '仲春' },   // 春分，气温适中
  '辰': { value: 60, season: '晚春' },   // 谷雨，温暖
  '巳': { value: 70, season: '初夏' },   // 立夏，渐热
  '午': { value: 85, season: '仲夏' },   // 夏至，最热
  '未': { value: 80, season: '晚夏' },   // 大暑，炎热
  '申': { value: 65, season: '初秋' },   // 立秋，转凉
  '酉': { value: 50, season: '仲秋' },   // 秋分，凉爽
  '戌': { value: 40, season: '晚秋' },   // 霜降，寒冷
  '亥': { value: 25, season: '初冬' },   // 立冬，寒冷
  '子': { value: 10, season: '仲冬' },   // 冬至，最冷
  '丑': { value: 15, season: '晚冬' }    // 大寒，严寒
};

/**
 * 计算命局总寒热值（0-100）
 * 基于月支季节、日主五行、其他柱的寒热影响
 */
export const calculateTemperature = (bazi: BaziChart): {
  value: number;
  label: string;
  season: string;
  description: string;
} => {
  const dayMaster = bazi.dayMaster as string;
  const monthZhi = bazi.monthColumn?.[1] || '';
  
  if (!monthZhi) {
    return { value: 50, label: '适中', season: '未知', description: '无法判断季节' };
  }
  
  // 获取月支寒热基准值
  const monthTemp = MONTH_ZHI_TEMPERATURE[monthZhi] || { value: 50, season: '未知' };
  let totalTemp = monthTemp.value;
  
  // 日主五行影响（权重较小，因为主要看月令）
  const dayMasterWuXing = bazi.dayMasterElement as WuXing;
  const dayMasterTemp = WUXING_TEMPERATURE[dayMasterWuXing]?.value || 50;
  totalTemp = totalTemp * 0.7 + dayMasterTemp * 0.3; // 月令权重70%，日主30%
  
  // 四柱五行寒热加权
  const pillars = [bazi.yearColumn, bazi.monthColumn, bazi.dayColumn, bazi.timeColumn];
  const wuXingTemp: Record<string, number> = {
    '金': 20, '木': 40, '水': 0, '火': 100, '土': 60
  };
  
  let pillarTempSum = 0;
  let pillarCount = 0;
  
  pillars.forEach(col => {
    if (!col || col.length < 2) return;
    const gan = col[0];
    const zhi = col[1];
    
    // 天干寒热
    const ganWuXing = getWuXingFromChar(gan);
    if (ganWuXing && wuXingTemp[ganWuXing] !== undefined) {
      pillarTempSum += wuXingTemp[ganWuXing] * 0.6; // 天干权重60%
      pillarCount++;
    }
    
    // 地支寒热
    const zhiWuXing = getWuXingFromChar(zhi);
    if (zhiWuXing && wuXingTemp[zhiWuXing] !== undefined) {
      pillarTempSum += wuXingTemp[zhiWuXing] * 0.4; // 地支权重40%
      pillarCount++;
    }
  });
  
  if (pillarCount > 0) {
    const avgPillarTemp = pillarTempSum / pillarCount;
    totalTemp = totalTemp * 0.6 + avgPillarTemp * 0.4; // 综合月令和四柱
  }
  
  // 限制在0-100范围
  const finalTemp = Math.max(0, Math.min(100, Math.round(totalTemp)));
  
  // 判断寒热标签
  let label = '适中';
  let description = '五行寒热平衡，无需特殊调候';
  
  if (finalTemp >= 80) {
    label = '极热';
    description = '火土过旺，需水金调候降火，宜在冬天出生或属金水之人相助';
  } else if (finalTemp >= 65) {
    label = '偏热';
    description = '火土偏旺，需适量水金调候，喜湿润凉爽之气';
  } else if (finalTemp >= 55) {
    label = '稍热';
    description = '火土略旺，可用少量水金调节';
  } else if (finalTemp <= 20) {
    label = '极寒';
    description = '金水过旺，需火土调候暖局，宜在夏天出生或属火土之人相助';
  } else if (finalTemp <= 35) {
    label = '偏寒';
    description = '金水偏旺，需适量火土调候，喜温暖燥热之气';
  } else if (finalTemp <= 45) {
    label = '稍寒';
    description = '金水略旺，可用少量火土调节';
  }
  
  return {
    value: finalTemp,
    label,
    season: monthTemp.season,
    description
  };
};

// ==========================================
// 病药识别系统
// ==========================================

/**
 * 五行生克关系
 */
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

/**
 * 识别命局的"病"（最弱的五行或被克最重的五行）
 */
export const identifyDisease = (bazi: BaziChart): {
  disease: WuXing | null;
  severity: 'mild' | 'moderate' | 'severe';
  description: string;
} => {
  const elements = bazi.elements || {};
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  
  // 找到最弱的五行
  const elementsList: Array<{ wuXing: WuXing; count: number }> = [
    { wuXing: '金', count: elements['金'] || 0 },
    { wuXing: '木', count: elements['木'] || 0 },
    { wuXing: '水', count: elements['水'] || 0 },
    { wuXing: '火', count: elements['火'] || 0 },
    { wuXing: '土', count: elements['土'] || 0 }
  ];
  
  // 按数量排序
  elementsList.sort((a, b) => a.count - b.count);
  
  const weakest = elementsList[0];
  
  if (!weakest || weakest.count === 0) {
    return {
      disease: null,
      severity: 'mild',
      description: '五行平衡，无明显缺陷'
    };
  }
  
  // 判断严重程度
  let severity: 'mild' | 'moderate' | 'severe' = 'mild';
  const totalCount = elementsList.reduce((sum, e) => sum + e.count, 0);
  
  if (weakest.count === 0) {
    severity = 'severe';
  } else if (weakest.count === 1 && totalCount >= 8) {
    severity = 'moderate';
  }
  
  const descriptions: Record<WuXing, string> = {
    '金': '金缺，则果断不足，难以决断，缺乏执行力',
    '木': '木缺，则仁德不厚，缺乏生机，难以生长发展',
    '水': '水缺，则智慧不足，难以沉淀，缺乏灵性',
    '火': '火缺，则热情不够，缺乏动力，难以温暖他人',
    '土': '土缺，则信义不立，缺乏稳定性，难以承载万物'
  };
  
  return {
    disease: weakest.wuXing,
    severity,
    description: descriptions[weakest.wuXing] || '五行有缺，需注意平衡'
  };
};

/**
 * 识别命局的"药"（用神）
 * 基于日主旺衰、寒热调候、病药理论
 */
export const identifyMedicine = (
  bazi: BaziChart,
  temperature: { value: number; label: string }
): {
  medicine: WuXing[];
  type: 'primary' | 'secondary' | 'both';
  description: string;
} => {
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  const elements = bazi.elements || {};
  
  // 日主旺衰判断
  const selfStrength = elements[dayMasterElement] || 0;
  let isWeak = selfStrength < 2;
  
  // 寒热调候用药
  const tempMedicines: WuXing[] = [];
  
  if (temperature.value >= 65) {
    // 偏热，用水降温，用金生水
    tempMedicines.push('水', '金');
  } else if (temperature.value <= 35) {
    // 偏寒，用火取暖，用木生火
    tempMedicines.push('火', '木');
  }
  
  // 旺衰用药
  const strengthMedicines: WuXing[] = [];
  
  if (isWeak) {
    // 身弱，用印枭生扶，用比劫帮扶
    const resource = WUXING_SHENG[dayMasterElement]?.[0];
    if (resource) strengthMedicines.push(resource);
    strengthMedicines.push(dayMasterElement);
  } else {
    // 身旺，用食伤泄秀，用财星耗身
    const output = WUXING_SHENG[dayMasterElement]?.[0];
    if (output) strengthMedicines.push(output);
    const wealth = WUXING_KE[dayMasterElement]?.[0];
    if (wealth) strengthMedicines.push(wealth);
  }
  
  // 综合用药（优先考虑调候，其次考虑旺衰）
  let finalMedicines: WuXing[] = [];
  let type: 'primary' | 'secondary' | 'both' = 'primary';
  
  if (tempMedicines.length > 0 && strengthMedicines.length > 0) {
    // 寒热和旺衰都需调节
    const intersection = tempMedicines.filter(m => strengthMedicines.includes(m));
    if (intersection.length > 0) {
      finalMedicines = intersection; // 有共同药，优先使用
    } else {
      finalMedicines = [...new Set([...tempMedicines, ...strengthMedicines])];
      type = 'both';
    }
  } else if (tempMedicines.length > 0) {
    finalMedicines = tempMedicines;
    type = 'primary';
  } else if (strengthMedicines.length > 0) {
    finalMedicines = strengthMedicines;
    type = 'primary';
  } else {
    finalMedicines = [dayMasterElement];
  }
  
  // 生成描述
  const wuXingNames: Record<WuXing, string> = {
    '金': '金（果断、执行力）',
    '木': '木（仁德、生机）',
    '水': '水（智慧、灵性）',
    '火': '火（热情、动力）',
    '土': '土（信义、稳定）'
  };
  
  const medicineNames = finalMedicines.map(m => wuXingNames[m]).join('、');
  
  let description = '';
  if (type === 'both') {
    description = `需综合调节：寒热调候用${tempMedicines.join('、')}，旺衰平衡用${strengthMedicines.join('、')}。最理想是用${medicineNames}。`;
  } else {
    description = `主要用神为：${medicineNames}${type === 'primary' ? '，此五行能平衡命局，带来好运' : ''}`;
  }
  
  return {
    medicine: finalMedicines,
    type,
    description
  };
};

// ==========================================
// 能量断点识别系统
// ==========================================

/**
 * 能量断点类型
 */
export interface EnergyBreakPoint {
  year: number;
  type: '冲' | '合' | '化' | '刑' | '害' | '破';
  severity: 'high' | 'medium' | 'low';
  description: string;
  elements: string[];
  impact: number; // 对能量的影响值
}

/**
 * 识别大运与流年、命局的冲合关系（能量断点）
 */
export const identifyEnergyBreakPoints = (
  bazi: BaziChart,
  daYun: DaYunInfo,
  year: number
): EnergyBreakPoint[] => {
  const breakPoints: EnergyBreakPoint[] = [];
  
  // 获取流年干支
  const yearGanZhi = getYearGanZhi(year);
  const yearGan = yearGanZhi[0];
  const yearZhi = yearGanZhi[1];
  
  // 1. 大运与流年的冲合关系
  const daYunGan = daYun.ganZhi[0];
  const daYunZhi = daYun.ganZhi[1];
  
  // 大运与流年天干合
  const ganHe = checkGanHe(daYunGan, yearGan);
  if (ganHe) {
    breakPoints.push({
      year,
      type: '合',
      severity: 'medium',
      description: `大运${daYunGan}与流年${yearGan}天干相合，合化${ganHe.result}，运势趋于稳定`,
      elements: [daYunGan, yearGan],
      impact: 5
    });
  }
  
  // 大运与流年地支冲
  const zhiChong = checkZhiChong(daYunZhi, yearZhi);
  if (zhiChong) {
    breakPoints.push({
      year,
      type: '冲',
      severity: 'high',
      description: `大运${daYunZhi}与流年${yearZhi}地支相冲，能量波动剧烈，需谨慎行事`,
      elements: [daYunZhi, yearZhi],
      impact: -15
    });
  }
  
  // 大运与流年地支合
  const zhiHe = checkZhiHe(daYunZhi, yearZhi);
  if (zhiHe) {
    breakPoints.push({
      year,
      type: '合',
      severity: 'medium',
      description: `大运${daYunZhi}与流年${yearZhi}地支相合，合化${zhiHe.result}，运势和谐`,
      elements: [daYunZhi, yearZhi],
      impact: 8
    });
  }
  
  // 2. 流年与命局日柱的冲合关系
  const dayGan = bazi.dayColumn?.[0] || '';
  const dayZhi = bazi.dayColumn?.[1] || '';
  
  // 流年冲日柱（岁冲日主）
  if (yearZhi === dayZhi) {
    breakPoints.push({
      year,
      type: '冲',
      severity: 'high',
      description: `流年${yearZhi}与日柱${dayZhi}相冲（岁冲日主），冲击核心命局，重大转折`,
      elements: [yearZhi, dayZhi],
      impact: -20
    });
  }
  
  // 流年合日柱
  const dayZhiHe = checkZhiHe(yearZhi, dayZhi);
  if (dayZhiHe) {
    breakPoints.push({
      year,
      type: '合',
      severity: 'medium',
      description: `流年${yearZhi}与日柱${dayZhi}相合，合化${dayZhiHe.result}，贵人相助`,
      elements: [yearZhi, dayZhi],
      impact: 10
    });
  }
  
  return breakPoints;
};

// ==========================================
// 高级能量计算
// ==========================================

/**
 * 计算综合能量（融合格局、寒热、病药、断点）
 * 核心算法：格局分析 × 寒热调候 × 病药识别 × 断点识别 = 综合生命能量
 */
export const calculateAdvancedEnergy = (
  user: UserProfile,
  bazi: BaziChart,
  daYunList: DaYunInfo[],
  year: number
): DestinyEnergyPoint | null => {
  const birthYear = new Date(user.birthDate).getFullYear();
  const age = year - birthYear;
  
  // 找到该年份对应的大运
  const daYun = daYunList.find(dy => year >= dy.startYear && year <= dy.endYear);
  if (!daYun) return null;
  
  // ==========================================
  // 方法1：基于格局分析（推荐使用）
  // ==========================================
  
  // 获取流年地支五行
  const yearGanZhi = getYearGanZhi(year);
  const yearZhi = yearGanZhi[1];
  const yearWuXing = getWuXingFromChar(yearZhi) as WuXing;
  
  // 计算寒热值
  const temperature = calculateTemperature(bazi);
  
  // 使用格局分析计算综合能量
  const lifeEnergyResult = calculateLifeEnergyByPattern(
    bazi,
    bazi.dayMasterElement as WuXing,
    daYun.ganWuXing as WuXing,
    daYun.zhiWuXing as WuXing,
    yearWuXing,
    temperature.value
  );
  
  // 能量断点影响
  const breakPoints = identifyEnergyBreakPoints(bazi, daYun, year);
  const breakPointInfluence = breakPoints.reduce((sum, bp) => sum + bp.impact, 0);
  
  // 最终能量 = 格局分析能量 + 能量断点影响
  const totalEnergy = Math.max(0, Math.min(100,
    lifeEnergyResult.totalEnergy + breakPointInfluence
  ));
  
  return {
    year,
    age,
    baseEnergy: lifeEnergyResult.breakdown.baseEnergy,
    daYunInfluence: lifeEnergyResult.breakdown.daYunInfluence,
    liuNianFactor: lifeEnergyResult.breakdown.liuNianInfluence,
    totalEnergy: Math.round(totalEnergy),
    daYunGanZhi: daYun.ganZhi,
    liuNianGanZhi: yearGanZhi,
    breakPoints,
    temperature: Math.round(temperature.value),
    medicine: analyzeFatePattern(bazi).favorableWuXings
  };
};

/**
 * 计算全生命周期能量曲线
 */
export const calculateFullLifecycleEnergyCurve = (
  user: UserProfile,
  bazi: BaziChart,
  daYunList: DaYunInfo[],
  startAge: number = 0,
  endAge: number = 100
): DestinyEnergyPoint[] => {
  const curve: DestinyEnergyPoint[] = [];
  const birthYear = new Date(user.birthDate).getFullYear();
  
  for (let age = startAge; age <= endAge; age++) {
    const year = birthYear + age;
    const point = calculateAdvancedEnergy(user, bazi, daYunList, year);
    if (point) {
      curve.push(point);
    }
  }
  
  return curve;
};

// ==========================================
// 辅助函数
// ==========================================

function getWuXingFromChar(char: string): WuXing | null {
  const mapping: Record<string, WuXing> = {
    '甲': '木', '乙': '木', '丙': '火', '丁': '火', '戊': '土', '己': '土',
    '庚': '金', '辛': '金', '壬': '水', '癸': '水',
    '寅': '木', '卯': '木', '巳': '火', '午': '火', '申': '金', '酉': '金',
    '亥': '水', '子': '水', '辰': '土', '戌': '土', '丑': '土', '未': '土'
  };
  return mapping[char] || null;
}

function getYearGanZhi(year: number): string {
  const GAN = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸'];
  const ZHI = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥'];
  const ganIndex = (year - 4) % 10;
  const zhiIndex = (year - 4) % 12;
  return GAN[ganIndex] + ZHI[zhiIndex];
}

function checkGanHe(gan1: string, gan2: string): { result: string } | null {
  const GAN_HE: Record<string, { target: string; result: string }> = {
    '甲': { target: '己', result: '土' },
    '乙': { target: '庚', result: '金' },
    '丙': { target: '辛', result: '水' },
    '丁': { target: '壬', result: '木' },
    '戊': { target: '癸', result: '火' },
    '己': { target: '甲', result: '土' },
    '庚': { target: '乙', result: '金' },
    '辛': { target: '丙', result: '水' },
    '壬': { target: '丁', result: '木' },
    '癸': { target: '戊', result: '火' }
  };
  
  const he1 = GAN_HE[gan1];
  const he2 = GAN_HE[gan2];
  
  if (he1 && he1.target === gan2) {
    return he1;
  }
  if (he2 && he2.target === gan1) {
    return he2;
  }
  
  return null;
}

function checkZhiChong(zhi1: string, zhi2: string): boolean {
  const ZHI_CHONG: Record<string, string> = {
    '子': '午', '午': '子',
    '丑': '未', '未': '丑',
    '寅': '申', '申': '寅',
    '卯': '酉', '酉': '卯',
    '辰': '戌', '戌': '辰',
    '巳': '亥', '亥': '巳'
  };
  return ZHI_CHONG[zhi1] === zhi2;
}

function checkZhiHe(zhi1: string, zhi2: string): { result: string } | null {
  const ZHI_HE: Record<string, { target: string; result: string }> = {
    '子': { target: '丑', result: '土' },
    '丑': { target: '子', result: '土' },
    '寅': { target: '亥', result: '木' },
    '亥': { target: '寅', result: '木' },
    '卯': { target: '戌', result: '火' },
    '戌': { target: '卯', result: '火' },
    '辰': { target: '酉', result: '金' },
    '酉': { target: '辰', result: '金' },
    '巳': { target: '申', result: '水' },
    '申': { target: '巳', result: '水' },
    '午': { target: '未', result: '土' },
    '未': { target: '午', result: '土' }
  };
  
  const he1 = ZHI_HE[zhi1];
  const he2 = ZHI_HE[zhi2];
  
  if (he1 && he1.target === zhi2) {
    return he1;
  }
  if (he2 && he2.target === zhi1) {
    return he2;
  }
  
  return null;
}

function calculateBaseEnergy(bazi: BaziChart): number {
  const elements = bazi.elements || {};
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  
  if (!elements[dayMasterElement]) return 50;
  
  const selfStrength = elements[dayMasterElement];
  
  // 计算生助日主的五行
  const resource = WUXING_SHENG[dayMasterElement]?.[0];
  const companion = dayMasterElement;
  
  const supportingStrength = (elements[resource] || 0) + (elements[companion] || 0);
  
  // 计算克泄日主的五行
  const output = WUXING_SHENG[dayMasterElement]?.[0];
  const wealth = WUXING_KE[dayMasterElement]?.[0];
  
  const drainingStrength = (elements[output] || 0) + (elements[wealth] || 0);
  
  const totalStrength = supportingStrength - drainingStrength;
  return Math.max(0, Math.min(100, 50 + totalStrength * 10));
}

function calculateMedicineInfluence(daYun: DaYunInfo, medicines: WuXing[]): number {
  let influence = 0;
  
  medicines.forEach(med => {
    // 如果大运五行是用神，加分
    if (daYun.ganWuXing === med) {
      influence += 8;
    }
    if (daYun.zhiWuXing === med) {
      influence += 12;
    }
  });
  
  return influence;
}

function calculateDaYunAdvancedInfluence(bazi: BaziChart, daYun: DaYunInfo): number {
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  const daYunGan = daYun.ganWuXing as WuXing;
  const daYunZhi = daYun.zhiWuXing as WuXing;
  
  let influence = 0;
  
  // 天干影响
  if (WUXING_SHENG[daYunGan]?.includes(dayMasterElement)) {
    influence += 10; // 被生
  } else if (WUXING_KE[daYunGan]?.includes(dayMasterElement)) {
    influence -= 8; // 被克
  }
  
  // 地支影响
  if (WUXING_SHENG[daYunZhi]?.includes(dayMasterElement)) {
    influence += 8; // 被生
  } else if (WUXING_KE[daYunZhi]?.includes(dayMasterElement)) {
    influence -= 12; // 被克
  }
  
  return Math.max(-20, Math.min(20, influence));
}

function calculateLiuNianAdvancedFactor(bazi: BaziChart, daYun: DaYunInfo, year: number): number {
  const yearGanZhi = getYearGanZhi(year);
  const yearZhi = yearGanZhi[1];
  const yearWuXing = getWuXingFromChar(yearZhi);
  
  if (!yearWuXing) return 0;
  
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  
  let factor = 0;
  
  // 流年与日主关系
  if (WUXING_SHENG[yearWuXing]?.includes(dayMasterElement)) {
    factor += 6; // 被生
  } else if (WUXING_KE[yearWuXing]?.includes(dayMasterElement)) {
    factor -= 8; // 被克
  }
  
  return Math.max(-15, Math.min(15, factor));
}

// ==========================================
// 导出
// ==========================================

export {
  WUXING_TEMPERATURE,
  MONTH_ZHI_TEMPERATURE,
  WUXING_SHENG,
  WUXING_KE
};
