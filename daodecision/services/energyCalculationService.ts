/**
 * 五行生克能量计算服务
 * 核心技术护城河：完整的五行生克体系
 */

import { UserProfile, BaziChart, DaYunInfo, WuXing, DestinyEnergyPoint, EnergyNode } from '../types';

// ==========================================
// 五行生克关系定义
// ==========================================

// 天干合化表
const GAN_HE_TABLE: Record<string, { target: string; result?: string }> = {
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

// 五行相生关系（谁生谁）
const WUXING_SHENG: Record<string, string[]> = {
  '木': ['火'],
  '火': ['土'],
  '土': ['金'],
  '金': ['水'],
  '水': ['木']
};

// 五行相克关系（谁克谁）
const WUXING_KE: Record<string, string[]> = {
  '木': ['土'],
  '火': ['金'],
  '土': ['水'],
  '金': ['木'],
  '水': ['火']
};

// 五行相生（被生关系）
const WUXING_BEI_SHENG: Record<string, string[]> = {
  '火': ['木'],
  '土': ['火'],
  '金': ['土'],
  '水': ['金'],
  '木': ['水']
};

// 五行相克（被克关系）
const WUXING_BEI_KE: Record<string, string[]> = {
  '土': ['木'],
  '金': ['火'],
  '水': ['土'],
  '木': ['金'],
  '火': ['水']
};

// 地支合化表
const ZHI_HE_TABLE: Record<string, { target: string; result: string }> = {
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

// 地支冲害表
const ZHI_CHONG_TABLE: Record<string, string> = {
  '子': '午',
  '午': '子',
  '丑': '未',
  '未': '丑',
  '寅': '申',
  '申': '寅',
  '卯': '酉',
  '酉': '卯',
  '辰': '戌',
  '戌': '辰',
  '巳': '亥',
  '亥': '巳'
};

// 地支藏干表
const ZHI_CANG_GAN: Record<string, { gans: string[]; mainWuXing: WuXing }> = {
  '子': { gans: ['癸'], mainWuXing: '水' },
  '丑': { gans: ['己', '癸', '辛'], mainWuXing: '土' },
  '寅': { gans: ['甲', '丙', '戊'], mainWuXing: '木' },
  '卯': { gans: ['乙'], mainWuXing: '木' },
  '辰': { gans: ['戊', '乙', '癸'], mainWuXing: '土' },
  '巳': { gans: ['丙', '戊', '庚'], mainWuXing: '火' },
  '午': { gans: ['丁', '己'], mainWuXing: '火' },
  '未': { gans: ['己', '丁', '乙'], mainWuXing: '土' },
  '申': { gans: ['庚', '壬', '戊'], mainWuXing: '金' },
  '酉': { gans: ['辛'], mainWuXing: '金' },
  '戌': { gans: ['戊', '辛', '丁'], mainWuXing: '土' },
  '亥': { gans: ['壬', '甲'], mainWuXing: '水' }
};

// ==========================================
// 五行关系判断函数
// ==========================================

/**
 * 判断两个五行之间的关系
 */
export const getWuXingRelation = (source: WuXing, target: WuXing): {
  type: '生' | '克' | '被生' | '被克' | '同' | '冲' | '合';
  strength: number;
} => {
  if (source === target) {
    return { type: '同', strength: 0.5 };
  }

  // 检查生关系
  if (WUXING_SHENG[source]?.includes(target)) {
    return { type: '生', strength: 0.8 };
  }
  if (WUXING_BEI_SHENG[source]?.includes(target)) {
    return { type: '被生', strength: 0.6 };
  }

  // 检查克关系
  if (WUXING_KE[source]?.includes(target)) {
    return { type: '克', strength: 1.0 };
  }
  if (WUXING_BEI_KE[source]?.includes(target)) {
    return { type: '被克', strength: 0.4 };
  }

  return { type: '同', strength: 0 };
};

/**
 * 计算五行组合的总能量影响
 */
const calculateWuXingEnergy = (
  source: WuXing,
  target: WuXing,
  baseStrength: number
): number => {
  const relation = getWuXingRelation(source, target);
  
  switch (relation.type) {
    case '生':
      // 生出，消耗能量
      return baseStrength * 0.7;
    case '克':
      // 克出，消耗能量
      return baseStrength * 0.6;
    case '被生':
      // 被生，增加能量
      return baseStrength * 1.3;
    case '被克':
      // 被克，减少能量
      return baseStrength * 0.5;
    case '同':
      // 同五行，能量叠加
      return baseStrength * 1.1;
    default:
      return baseStrength;
  }
};

// ==========================================
// 命局能量计算
// ==========================================

/**
 * 计算八字基础能量
 * 基于日主五行在命局中的旺衰
 */
export const calculateBaziBaseEnergy = (bazi: BaziChart): number => {
  if (!bazi || !bazi.dayMasterElement || !bazi.elements) {
    return 50; // 默认返回中间值
  }
  
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  const elements = bazi.elements;
  
  // 计算日主五行的力量
  const selfStrength = elements[dayMasterElement] || 0;
  
  // 计算生助日主的五行力量
  let supportingStrength = 0;
  WUXING_SHENG[dayMasterElement]?.forEach(element => {
    supportingStrength += elements[element] || 0;
  });
  
  // 计算克泄日主的五行力量
  let drainingStrength = 0;
  WUXING_KE[dayMasterElement]?.forEach(element => {
    drainingStrength += elements[element] || 0;
  });
  
  // 计算基础能量（0-100）
  const totalStrength = selfStrength + supportingStrength - drainingStrength;
  const normalizedStrength = Math.max(0, Math.min(100, 50 + totalStrength * 10));
  
  return normalizedStrength;
};

// ==========================================
// 大运影响计算
// ==========================================

/**
 * 计算大运对命局的影响
 * 基于大运五行与日主的关系
 */
export const calculateDaYunInfluence = (
  bazi: BaziChart,
  daYun: DaYunInfo
): { influence: number; description: string } => {
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  const daYunGan = daYun.ganWuXing as WuXing;
  const daYunZhi = daYun.zhiWuXing as WuXing;
  
  // 计算大运天干影响
  const ganRelation = getWuXingRelation(daYunGan, dayMasterElement);
  const ganInfluence = (ganRelation.type === '被生' ? 15 :
                       ganRelation.type === '生' ? -10 :
                       ganRelation.type === '被克' ? -15 :
                       ganRelation.type === '克' ? -20 :
                       ganRelation.type === '同' ? 10 : 0) * ganRelation.strength;
  
  // 计算大运地支影响
  const zhiRelation = getWuXingRelation(daYunZhi, dayMasterElement);
  const zhiInfluence = (zhiRelation.type === '被生' ? 12 :
                       zhiRelation.type === '生' ? -8 :
                       zhiRelation.type === '被克' ? -12 :
                       zhiRelation.type === '克' ? -18 :
                       zhiRelation.type === '同' ? 8 : 0) * zhiRelation.strength;
  
  // 检查地支冲害
  const zhiChong = ZHI_CHONG_TABLE[daYun.ganZhi[1]];
  let chongInfluence = 0;
  if (zhiChong) {
    chongInfluence = -8; // 冲克减能
  }
  
  const totalInfluence = ganInfluence + zhiInfluence + chongInfluence;
  
  // 限制在 -20 到 +20
  const clampedInfluence = Math.max(-20, Math.min(20, totalInfluence));
  
  return {
    influence: clampedInfluence,
    description: `${daYun.ganZhi}运，${ganRelation.type}${zhiRelation.type}日主${chongInfluence < 0 ? '且有冲' : ''}`
  };
};

// ==========================================
// 流年因子计算
// ==========================================

/**
 * 计算流年因子
 * 基于流年五行与大运、命局的叠加
 */
export const calculateLiuNianFactor = (
  bazi: BaziChart,
  daYun: DaYunInfo,
  year: number
): { factor: number; liuNianGanZhi: string } => {
  // 获取流年干支
  const yearGanZhi = getYearGanZhi(year);
  const yearGan = yearGanZhi[0];
  const yearZhi = yearGanZhi[1];
  
  // 获取流年五行
  const yearWuXing = ZHI_CANG_GAN[yearZhi]?.mainWuXing || '木';
  
  const dayMasterElement = bazi.dayMasterElement as WuXing;
  const daYunGan = daYun.ganWuXing as WuXing;
  const daYunZhi = daYun.zhiWuXing as WuXing;
  
  // 计算流年与日主的关系
  const yearRelation = getWuXingRelation(yearWuXing, dayMasterElement);
  const yearFactor = (yearRelation.type === '被生' ? 10 :
                     yearRelation.type === '生' ? -6 :
                     yearRelation.type === '被克' ? -10 :
                     yearRelation.type === '克' ? -15 :
                     yearRelation.type === '同' ? 5 : 0) * yearRelation.strength;
  
  // 计算流年与大运的相互作用
  const dayunRelation = getWuXingRelation(yearWuXing, daYunZhi);
  const dayunFactor = (dayunRelation.type === '被生' ? 5 :
                      dayunRelation.type === '生' ? -3 :
                      dayunRelation.type === '被克' ? -5 :
                      dayunRelation.type === '克' ? -8 :
                      dayunRelation.type === '同' ? 3 : 0) * dayunRelation.strength;
  
  // 检查流年与命局的冲害
  const zhiChong = ZHI_CHONG_TABLE[yearZhi];
  let chongFactor = 0;
  if (zhiChong) {
    chongFactor = -6;
  }
  
  const totalFactor = yearFactor + dayunFactor + chongFactor;
  
  // 限制在 -15 到 +15
  const clampedFactor = Math.max(-15, Math.min(15, totalFactor));
  
  return {
    factor: clampedFactor,
    liuNianGanZhi: yearGanZhi
  };
};

/**
 * 获取年份的干支
 */
const getYearGanZhi = (year: number): string => {
  const GAN = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸'];
  const ZHI = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥'];
  
  const ganIndex = (year - 4) % 10;
  const zhiIndex = (year - 4) % 12;
  
  return GAN[ganIndex] + ZHI[zhiIndex];
};

// ==========================================
// 综合能量计算
// ==========================================

/**
 * 计算某一年的命理能量
 * 整合八字、大运、流年的综合影响
 */
export const calculateDestinyEnergy = (
  user: UserProfile,
  bazi: BaziChart,
  daYunList: DaYunInfo[],
  year: number
): DestinyEnergyPoint | null => {
  // 计算年龄
  const birthYear = new Date(user.birthDate).getFullYear();
  const age = year - birthYear;
  
  // 找到该年份对应的大运
  const daYun = daYunList.find(dy => year >= dy.startYear && year <= dy.endYear);
  if (!daYun) return null;
  
  // 计算八字基础能量
  const baseEnergy = calculateBaziBaseEnergy(bazi);
  
  // 计算大运影响
  const { influence: daYunInfluence } = calculateDaYunInfluence(bazi, daYun);
  
  // 计算流年因子
  const { factor: liuNianFactor, liuNianGanZhi } = calculateLiuNianFactor(bazi, daYun, year);
  
  // 计算总能量
  const totalEnergy = Math.max(0, Math.min(100, baseEnergy + daYunInfluence + liuNianFactor));
  
  return {
    year,
    age,
    baseEnergy: Math.round(baseEnergy),
    daYunInfluence: Math.round(daYunInfluence),
    liuNianFactor: Math.round(liuNianFactor),
    totalEnergy: Math.round(totalEnergy),
    daYunGanZhi: daYun.ganZhi,
    liuNianGanZhi
  };
};

/**
 * 计算连续多年的命理能量曲线
 */
export const calculateDestinyEnergyCurve = (
  user: UserProfile,
  bazi: BaziChart,
  daYunList: DaYunInfo[],
  startYear: number,
  endYear: number
): DestinyEnergyPoint[] => {
  const curve: DestinyEnergyPoint[] = [];
  
  for (let year = startYear; year <= endYear; year++) {
    const point = calculateDestinyEnergy(user, bazi, daYunList, year);
    if (point) {
      curve.push(point);
    }
  }
  
  return curve;
};

// ==========================================
// 用户感知曲线处理
// ==========================================

/**
 * 将旧的 LifeEvent 转换为 EnergyNode
 * 自动映射能量评分
 */
export const convertLifeEventToEnergyNode = (
  event: any
): EnergyNode => {
  // 自动转换规则
  let energyScore = 50;
  if (event.type === 'peak') {
    energyScore = 85;
  } else if (event.type === 'valley') {
    energyScore = 15;
  } else if (event.type === 'milestone') {
    energyScore = 50;
  }
  
  const birthYear = new Date(event.createdAt || Date.now()).getFullYear();
  const age = event.year - birthYear;
  
  return {
    id: event.id,
    year: event.year,
    age: age >= 0 ? age : 0,
    title: event.title,
    description: event.description,
    energyScore,
    category: event.category,
    createdAt: event.createdAt || Date.now(),
    updatedAt: event.updatedAt || Date.now()
  };
};

// ==========================================
// 导出函数供其他模块使用
// ==========================================

export {
  GAN_HE_TABLE,
  WUXING_SHENG,
  WUXING_KE,
  WUXING_BEI_SHENG,
  WUXING_BEI_KE,
  ZHI_HE_TABLE,
  ZHI_CHONG_TABLE,
  ZHI_CANG_GAN
};
