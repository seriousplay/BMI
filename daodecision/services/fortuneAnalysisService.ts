/**
 * 命盘详细分析服务
 * 核心功能：分析特定出生日期的命局格局和大运趋势
 */

import { UserProfile, BaziChart, DaYunInfo, DestinyEnergyPoint } from '../types.ts';
import { calculateBazi } from './baziService.ts';
import { calculateDaYunList } from './baziService.ts';
import { calculateFullLifecycleEnergyCurve } from './advancedEnergyService.ts';
import { analyzeFatePatternV2 } from './fatePatternService_v2.ts';

/**
 * 命盘详细分析结果
 */
export interface FortuneAnalysisResult {
  userProfile: UserProfile;
  bazi: Partial<BaziChart>;
  fatePattern: {
    pattern: string;
    patternType: '强局' | '弱局' | '从局';
    description: string;
    strengthScore: number;
    favorableWuXings: string[];
    unfavorableWuXings: string[];
    recommendations: string[];
  };
  daYunList: DaYunInfo[];
  energyCurve: DestinyEnergyPoint[];
  keyInsights: {
    lifeOverview: string;
    bestPeriods: Array<{ age: number; year: number; daYun: string; energy: number }>;
    challengingPeriods: Array<{ age: number; year: number; daYun: string; energy: number }>;
    overallTrend: string;
  };
}

/**
 * 分析特定出生日期的命盘
 */
export const analyzeFortune = async (
  birthYear: number,
  birthMonth: number,
  birthDay: number,
  birthHour: number,
  gender: 'male' | 'female',
  location: string = '安庆'
): Promise<FortuneAnalysisResult> => {
  // 1. 构建用户档案
  const userProfile: UserProfile = {
    name: '分析对象',
    birthDate: `${birthYear}-${String(birthMonth).padStart(2, '0')}-${String(birthDay).padStart(2, '0')}`,
    birthTime: `${String(birthHour).padStart(2, '0')}:45`,
    gender,
    locationName: location,
    longitude: 117.0447, // 安庆经度
    latitude: 30.5394,   // 安庆纬度
    timezoneOffset: 480
  };

  // 2. 计算八字
  const bazi = calculateBazi(userProfile);
  
  // 3. 计算大运
  const daYunList = calculateDaYunList(userProfile);
  
  // 4. 分析命局格局（使用v2.0新算法）
  const pattern = analyzeFatePatternV2(bazi);
  
  // 5. 计算全生命周期能量曲线
  const energyCurve = calculateFullLifecycleEnergyCurve(
    userProfile,
    bazi,
    daYunList,
    0,
    80  // 分析到80岁
  );
  
  // 6. 生成关键洞察
  const keyInsights = generateKeyInsights(daYunList, energyCurve, pattern);
  
  return {
    userProfile,
    bazi,
    fatePattern: {
      pattern: pattern.pattern,
      patternType: pattern.patternType,
      description: pattern.description,
      strengthScore: pattern.strengthScore,
      favorableWuXings: pattern.favorableWuXings,
      unfavorableWuXings: pattern.unfavorableWuXings,
      recommendations: pattern.recommendations
    },
    daYunList,
    energyCurve,
    keyInsights
  };
};

/**
 * 生成关键洞察
 */
const generateKeyInsights = (
  daYunList: DaYunInfo[],
  energyCurve: DestinyEnergyPoint[],
  pattern: any
) => {
  // 找出最佳时期
  const bestPeriods = daYunList
    .map(dy => {
      const avgEnergy = energyCurve
        .filter(ep => ep.age >= dy.startYear && ep.age <= dy.endYear)
        .reduce((sum, ep) => sum + ep.totalEnergy, 0) / 
        (energyCurve.filter(ep => ep.age >= dy.startYear && ep.age <= dy.endYear).length || 1);
      
      return {
        age: dy.startYear,
        year: dy.startYear + 1975,
        daYun: dy.ganZhi,
        energy: Math.round(avgEnergy)
      };
    })
    .sort((a, b) => b.energy - a.energy)
    .slice(0, 3);
  
  // 找出挑战时期
  const challengingPeriods = daYunList
    .map(dy => {
      const avgEnergy = energyCurve
        .filter(ep => ep.age >= dy.startYear && ep.age <= dy.endYear)
        .reduce((sum, ep) => sum + ep.totalEnergy, 0) / 
        (energyCurve.filter(ep => ep.age >= dy.startYear && ep.age <= dy.endYear).length || 1);
      
      return {
        age: dy.startYear,
        year: dy.startYear + 1975,
        daYun: dy.ganZhi,
        energy: Math.round(avgEnergy)
      };
    })
    .sort((a, b) => a.energy - b.energy)
    .slice(0, 3);
  
  // 整体趋势分析
  const avgEnergy = energyCurve.reduce((sum, ep) => sum + ep.totalEnergy, 0) / energyCurve.length;
  let overallTrend = '';
  
  if (avgEnergy >= 60) {
    overallTrend = '命局整体运势强劲，生命力旺盛，适合积极进取，把握机遇';
  } else if (avgEnergy >= 50) {
    overallTrend = '命局整体运势平稳，生命力适中，宜稳中求进，积累实力';
  } else if (avgEnergy >= 40) {
    overallTrend = '命局整体运势偏低，生命力偏弱，需谨慎行事，寻求助力';
  } else {
    overallTrend = '命局整体运势较弱，生命力不足，需低调谨慎，韬光养晦';
  }
  
  // 生命阶段分析
  const earlyLife = energyCurve.filter(ep => ep.age >= 0 && ep.age <= 30);
  const middleLife = energyCurve.filter(ep => ep.age >= 31 && ep.age <= 60);
  const lateLife = energyCurve.filter(ep => ep.age >= 61);
  
  const earlyAvg = earlyLife.reduce((sum, ep) => sum + ep.totalEnergy, 0) / earlyLife.length;
  const middleAvg = middleLife.reduce((sum, ep) => sum + ep.totalEnergy, 0) / middleLife.length;
  const lateAvg = lateLife.reduce((sum, ep) => sum + ep.totalEnergy, 0) / lateLife.length;
  
  let lifeOverview = '';
  
  if (earlyAvg > middleAvg && earlyAvg > lateAvg) {
    lifeOverview = '早年运势最佳，青年时期机遇最多，应把握机会；中年运势平稳，需稳扎稳打；晚年运势趋于平和，宜享受生活。';
  } else if (middleAvg > earlyAvg && middleAvg > lateAvg) {
    lifeOverview = '早年运势平缓，青年时期需积累实力；中年运势最佳，事业黄金期，应全力发展；晚年运势收敛，宜保守稳健。';
  } else if (lateAvg > earlyAvg && lateAvg > middleAvg) {
    lifeOverview = '早年运势波折，青年时期需艰苦奋斗；中年运势上升，事业稳步发展；晚年运势最佳，宜大展宏图。';
  } else {
    lifeOverview = '生命运势整体平稳，各个阶段能量均衡，适合长期规划，稳步发展。';
  }
  
  return {
    lifeOverview,
    bestPeriods,
    challengingPeriods,
    overallTrend
  };
};

// ==========================================
// 导出
// ==========================================
