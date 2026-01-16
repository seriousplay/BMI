/**
 * 命理吉凶判断服务
 * 基于传统命理学标准（滴天髓、穷通宝鉴、三命通会）
 * 核心功能：大运吉凶判断、流年吉凶判断、特殊年份标记、化解建议
 */

import { BaziChart, DaYunInfo, WuXing, FatePatternAnalysis } from '../types';

export type DaYunLuck = '上吉' | '中吉' | '下吉' | '平' | '下凶' | '中凶' | '大凶';
export type LiuNianLuck = DaYunLuck;

export interface DaYunInfluence {
  startYear: number;
  endYear: number;
  startAge: number;
  endAge: number;
  ganZhi: string;
  luckLevel: DaYunLuck;
  luckScore: number;
  isImportant: boolean;
  structuralImpact: {
    isFavorable: boolean;
    relationship: string;
    relationshipDetail: string;
    clashes: string[];
    combinations: string[];
    specialCases: string[];
    temperatureEffect: 'favorable' | 'neutral' | 'unfavorable';
    temperatureAdjustment: string;
    overallImpact: string;
    advice: string[];
    remedies: string[];
  };
}

export interface LiuNianInfluence {
  year: number;
  age: number;
  ganZhi: string;
  luckLevel: LiuNianLuck;
  luckScore: number;
  isImportant: boolean;
  structuralImpact: {
    isFavorable: boolean;
    relationship: string;
    relationshipDetail: string;
    daYunInteraction: string;
    daYunLuckLevel: DaYunLuck;
    clashes: string[];
    combinations: string[];
    specialCases: string[];
    temperatureEffect: 'favorable' | 'neutral' | 'unfavorable';
    overallImpact: string;
    advice: string[];
    criticalWarnings?: string[];
    remedies: string[];
  };
}

// ==========================================
// 核心算法：大运吉凶判断
// ==========================================

export const calculateDaYunLuck = (
  bazi: BaziChart,
  daYun: DaYunInfo,
  fatePattern: FatePatternAnalysis
): DaYunInfluence => {
  let luckScore = 0;
  const isFavorable = fatePattern.favorableWuXings.includes(daYun.ganWuXing as WuXing);
  const isUnfavorable = fatePattern.unfavorableWuXings.includes(daYun.ganWuXing as WuXing);
  
  if (isFavorable) luckScore += 40;
  else if (isUnfavorable) luckScore -= 40;
  
  const daYunZhi = daYun.ganZhi[1];
  const clashes = checkClashes(bazi, daYunZhi);
  const combinations = checkCombinations(bazi, daYunZhi);
  
  luckScore -= clashes.length * 15;
  luckScore += combinations.length * 10;
  
  const monthZhi = bazi.monthColumn ? bazi.monthColumn[1] : '';
  const tempValue = getMonthTemp(monthZhi);
  const daYunWuXingTyped = daYun.ganWuXing as WuXing;
  const tempEffect = getTemperatureEffectForWuXing(tempValue, daYunWuXingTyped);
  
  if (tempEffect === 'favorable') luckScore += 20;
  else if (tempEffect === 'unfavorable') luckScore -= 20;
  
  let luckLevel: DaYunLuck;
  if (luckScore >= 60) luckLevel = '上吉';
  else if (luckScore >= 30) luckLevel = '中吉';
  else if (luckScore >= 10) luckLevel = '下吉';
  else if (luckScore >= -10) luckLevel = '平';
  else if (luckScore >= -30) luckLevel = '下凶';
  else if (luckScore >= -60) luckLevel = '中凶';
  else luckLevel = '大凶';
  
  const isImportant = Math.abs(luckScore) >= 30 || 
                    clashes.length > 0 ||
                    combinations.length > 0;
  
  return {
    startYear: daYun.startYear,
    endYear: daYun.endYear,
    startAge: daYun.startYear,
    endAge: daYun.endYear,
    ganZhi: daYun.ganZhi,
    luckLevel,
    luckScore,
    isImportant,
    structuralImpact: {
      isFavorable,
      relationship: getRelationship(bazi, daYun),
      relationshipDetail: getRelationshipDetail(bazi, daYun),
      clashes,
      combinations,
      specialCases: [],
      temperatureEffect: tempEffect,
      temperatureAdjustment: getTempAdjustmentForWuXing(tempValue, daYunWuXingTyped),
      overallImpact: getOverallImpact(luckLevel, isFavorable),
      advice: getAdvice(luckLevel, isFavorable),
      remedies: getRemediesForWuXing(luckLevel, daYunWuXingTyped)
    }
  };
};

// ==========================================
// 核心算法：流年吉凶判断
// ==========================================

export const calculateLiuNianLuck = (
  bazi: BaziChart,
  daYun: DaYunInfluence,
  year: number,
  fatePattern: FatePatternAnalysis
): LiuNianInfluence => {
  let luckScore = 0;
  const yearGanZhiStr = getYearGanZhi(year);
  const yearWuXing = getWuXingFromChar(yearGanZhiStr[1]);
  const isYearFavorable = yearWuXing ? fatePattern.favorableWuXings.includes(yearWuXing) : false;
  const isYearUnfavorable = yearWuXing ? fatePattern.unfavorableWuXings.includes(yearWuXing) : false;
  const daYunLuckScore = daYun.luckScore;
  
  if (daYun.luckLevel.includes('吉') && isYearFavorable) luckScore += 50;
  else if (daYun.luckLevel.includes('凶') && isYearUnfavorable) luckScore -= 50;
  else if (daYun.luckLevel.includes('吉') && isYearUnfavorable) luckScore = daYunLuckScore - 20;
  else if (daYun.luckLevel.includes('凶') && isYearFavorable) luckScore = daYunLuckScore + 20;
  
  const yearZhi = yearGanZhiStr[1];
  const dayZhi = bazi.dayColumn ? bazi.dayColumn[1] : '';
  
  if (yearZhi === dayZhi) luckScore -= 30;
  if (checkZhiHai(yearZhi, dayZhi)) luckScore -= 15;
  if (checkZhiHe(yearZhi, dayZhi)) luckScore += 10;
  
  const daYunZhi = daYun.ganZhi[1];
  if (checkZhiChong(yearZhi, daYunZhi)) luckScore -= 10;
  if (checkZhiHe(yearZhi, daYunZhi)) luckScore += 8;
  
  let luckLevel: LiuNianLuck;
  if (luckScore >= 60) luckLevel = '上吉';
  else if (luckScore >= 30) luckLevel = '中吉';
  else if (luckScore >= 10) luckLevel = '下吉';
  else if (luckScore >= -10) luckLevel = '平';
  else if (luckScore >= -30) luckLevel = '下凶';
  else if (luckScore >= -60) luckLevel = '中凶';
  else luckLevel = '大凶';
  
  const isImportant = Math.abs(luckScore) >= 30 || 
                    yearZhi === dayZhi ||
                    checkZhiHai(yearZhi, dayZhi);
  
  const birthYear = bazi.year ? new Date(bazi.year.gan + bazi.year.zhi).getFullYear() : 2000;
  
  return {
    year,
    age: year - birthYear,
    ganZhi: yearGanZhiStr,
    luckLevel,
    luckScore,
    isImportant,
    structuralImpact: {
      isFavorable: !!isYearFavorable,
      relationship: getYearRelationship(bazi, yearWuXing, fatePattern),
      relationshipDetail: getYearRelationshipDetail(bazi, yearWuXing, fatePattern),
      daYunInteraction: getDaYunInteraction(daYun.luckLevel, luckLevel),
      daYunLuckLevel: daYun.luckLevel,
      clashes: checkYearClashes(bazi, daYun, yearGanZhiStr),
      combinations: checkYearCombinations(bazi, daYun, yearGanZhiStr),
      specialCases: checkYearSpecialCases(bazi, daYun, yearGanZhiStr),
      temperatureEffect: getYearTemperatureEffect(bazi, yearWuXing),
      overallImpact: getYearOverallImpact(luckLevel, !!isYearFavorable),
      advice: getYearAdvice(luckLevel, yearGanZhiStr, !!isYearFavorable),
      criticalWarnings: getYearCriticalWarnings(luckLevel, yearGanZhiStr, dayZhi),
      remedies: getYearRemedies(luckLevel, yearGanZhiStr)
    }
  };
};

// ==========================================
// 辅助函数
// ==========================================

function checkZhiChong(zhi1: string, zhi2: string): boolean {
  const CHONG: Record<string, string> = {
    '子': '午', '午': '子', '丑': '未', '未': '丑',
    '寅': '申', '申': '寅', '卯': '酉', '酉': '卯',
    '辰': '戌', '戌': '辰', '巳': '亥', '亥': '巳'
  };
  return CHONG[zhi1] === zhi2;
}

function checkZhiHai(zhi1: string, zhi2: string): boolean {
  const HAI: Record<string, string> = {
    '子': '未', '未': '子', '丑': '午', '午': '丑',
    '寅': '巳', '巳': '寅', '卯': '辰', '辰': '卯',
    '申': '亥', '亥': '申', '酉': '戌', '戌': '酉'
  };
  return HAI[zhi1] === zhi2;
}

function checkZhiHe(zhi1: string, zhi2: string): boolean {
  const HE: Record<string, string> = {
    '子': '丑', '丑': '子', '寅': '亥', '亥': '寅',
    '卯': '戌', '戌': '卯', '辰': '酉', '酉': '辰',
    '巳': '申', '申': '巳', '午': '未', '未': '午'
  };
  return HE[zhi1] === zhi2;
}

function checkClashes(bazi: BaziChart, zhi: string): string[] {
  const clashes: string[] = [];
  ['year', 'month', 'day', 'hour'].forEach((pillar, index) => {
    const pillarZhi = bazi[pillar]?.zhi || '';
    if (checkZhiChong(zhi, pillarZhi)) {
      const pillarNames = ['年柱', '月柱', '日柱', '时柱'];
      clashes.push('冲' + pillarNames[index] + pillarZhi);
    }
  });
  return clashes;
}

function checkCombinations(bazi: BaziChart, zhi: string): string[] {
  const combinations: string[] = [];
  ['year', 'month', 'day', 'hour'].forEach(pillar => {
    const pillarZhi = bazi[pillar]?.zhi || '';
    if (checkZhiHe(zhi, pillarZhi)) {
      combinations.push('地支合化');
    }
  });
  return combinations;
}

function getMonthTemp(monthZhi: string): number {
  const MONTH_TEMP: Record<string, number> = {
    '寅': 35, '卯': 50, '辰': 60, '巳': 70, '午': 85, '未': 80,
    '申': 65, '酉': 50, '戌': 40, '亥': 25, '子': 10, '丑': 15
  };
  return MONTH_TEMP[monthZhi] || 50;
}

function getTemperatureEffectForWuXing(tempValue: number, wuXing: WuXing): 'favorable' | 'neutral' | 'unfavorable' {
  if (tempValue <= 20 && wuXing === '火') return 'favorable';
  if (tempValue >= 80 && wuXing === '水') return 'favorable';
  if (tempValue <= 35 && wuXing === '水') return 'unfavorable';
  if (tempValue >= 65 && wuXing === '火') return 'unfavorable';
  return 'neutral';
}

function getTempAdjustmentForWuXing(tempValue: number, wuXing: WuXing): string {
  if (tempValue <= 20 && wuXing === '火') return '极寒命局遇火暖局，调候得当';
  if (tempValue >= 80 && wuXing === '水') return '极热命局遇水降温，调候得当';
  if (tempValue <= 35 && wuXing === '水') return '偏寒命局遇水更寒，寒上加寒';
  if (tempValue >= 65 && wuXing === '火') return '偏热命局遇火更热，火上加火';
  return '寒热适中，无需特别调候';
}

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

function getRelationship(bazi: BaziChart, daYun: DaYunInfo): string {
  const dayMaster = bazi.dayMaster;
  const daYunGan = daYun.ganZhi[0];
  const dayMasterElement = bazi.dayMasterElement;
  const daYunWuXing = daYun.ganWuXing as WuXing;
  
  if (dayMaster === daYunGan) return '比肩帮身';
  
  const SHENGKE: Record<WuXing, { sheng: WuXing; ke: WuXing; bei_sheng: WuXing; bei_ke: WuXing }> = {
    '木': { sheng: '火', ke: '土', bei_sheng: '水', bei_ke: '金' },
    '火': { sheng: '土', ke: '金', bei_sheng: '木', bei_ke: '水' },
    '土': { sheng: '金', ke: '水', bei_sheng: '火', bei_ke: '木' },
    '金': { sheng: '水', ke: '木', bei_sheng: '土', bei_ke: '火' },
    '水': { sheng: '木', ke: '火', bei_sheng: '金', bei_ke: '土' }
  };
  
  const rel = SHENGKE[dayMasterElement];
  if (rel.sheng === daYunWuXing) return '印星生身';
  if (rel.ke === daYunWuXing) return '食伤泄秀';
  if (rel.bei_sheng === daYunWuXing) return '财星耗身';
  if (rel.bei_ke === daYunWuXing) return '官杀攻身';
  return '平神';
}

function getRelationshipDetail(bazi: BaziChart, daYun: DaYunInfo): string {
  const rel = getRelationship(bazi, daYun);
  const details: Record<string, string> = {
    '比肩帮身': '大运天干与日主相同，同我者为比肩，能增强日主力量',
    '印星生身': '大运五行生扶日主，如慈母育儿，得贵人相助',
    '食伤泄秀': '大运五行泄耗日主，才华得以展现',
    '财星耗身': '大运五行耗损日主，需努力拼搏',
    '官杀攻身': '大运五行克制日主，压力较大',
    '平神': '大运五行与日主无特殊关系'
  };
  return details[rel] || '';
}

function getOverallImpact(luckLevel: DaYunLuck, isFavorable: boolean): string {
  const impacts: Record<DaYunLuck, string> = {
    '上吉': `${isFavorable ? '比肩帮身' : '平神'}，用神到位，运势极佳，可大展宏图`,
    '中吉': `${isFavorable ? '比肩帮身' : '平神'}，运势良好，事业学业顺利`,
    '下吉': `${isFavorable ? '比肩帮身' : '平神'}，小有吉运，把握机会`,
    '平': '平神，运势平稳，顺其自然',
    '下凶': `${isFavorable ? '比肩帮身' : '平神'}，运势偏弱，需谨慎行事`,
    '中凶': `${isFavorable ? '比肩帮身' : '平神'}，压力较大，需化解小人`,
    '大凶': `${isFavorable ? '比肩帮身' : '平神'}，严重不利，需格外谨慎，化解小人`
  };
  return impacts[luckLevel];
}

function getAdvice(luckLevel: DaYunLuck, isFavorable: boolean): string[] {
  const advice: string[] = [];
  if (luckLevel.includes('吉')) {
    if (isFavorable) {
      advice.push('把握机遇，积极进取，事业学业可有大成');
      advice.push('贵人相助，可寻求合作或贵人引荐');
      advice.push('财运旺盛，可适当投资理财');
    }
    advice.push('宜动不宜静，可搬家、旅行、开业');
    advice.push('人际关系和谐，可拓展人脉');
  } else if (luckLevel === '平') {
    advice.push('稳中求进，不宜冒险');
    advice.push('保持现状，积蓄力量');
    advice.push('注意健康，劳逸结合');
  } else if (luckLevel.includes('凶')) {
    advice.push('谨慎行事，避免重大决策');
    advice.push('低调做人，减少应酬');
    advice.push('注意健康，特别是心脑血管');
    advice.push('化解小人，远离是非');
  }
  return advice;
}

function getRemediesForWuXing(luckLevel: DaYunLuck, wuXing: WuXing): string[] {
  const remedies: string[] = [];
  if (luckLevel.includes('凶')) {
    if (wuXing === '木') {
      remedies.push('佩戴金饰，如金戒指、金项链');
      remedies.push('朝西方发展，多去金旺之地');
      remedies.push('穿白色、金色衣物');
      remedies.push('多接触属金之人，如属猴、鸡');
    } else if (wuXing === '火') {
      remedies.push('多用水晶、珍珠饰品');
      remedies.push('朝北方发展，多去水旺之地');
      remedies.push('穿黑色、蓝色衣物');
      remedies.push('多接触属水之人，如属鼠、猪');
    } else if (wuXing === '土') {
      remedies.push('多植树造林，接触大自然');
      remedies.push('朝东方发展，多去木旺之地');
      remedies.push('穿绿色、青色衣物');
      remedies.push('多接触属木之人，如属虎、兔');
    } else if (wuXing === '金') {
      remedies.push('多穿红色、橙色衣物');
      remedies.push('朝南方发展，多去火旺之地');
      remedies.push('多接触属火之人，如属蛇、马');
    } else if (wuXing === '水') {
      remedies.push('佩戴玉器、宝石饰品');
      remedies.push('多晒太阳，增加阳光照射');
      remedies.push('穿黄色、棕色衣物');
      remedies.push('多接触属土之人，如属龙、狗、牛、羊');
    }
  }
  return remedies;
}

// 流年辅助函数
function checkYearClashes(bazi: BaziChart, daYun: DaYunInfluence, yearGanZhiStr: string): string[] {
  const clashes: string[] = [];
  const yearZhi = yearGanZhiStr[1];
  const dayZhi = bazi.dayColumn ? bazi.dayColumn[1] : '';
  if (yearZhi === dayZhi) clashes.push('岁冲日主');
  return clashes;
}

function checkYearCombinations(bazi: BaziChart, daYun: DaYunInfluence, yearGanZhiStr: string): string[] {
  const combinations: string[] = [];
  const yearZhi = yearGanZhiStr[1];
  const dayZhi = bazi.dayColumn ? bazi.dayColumn[1] : '';
  if (checkZhiHe(yearZhi, dayZhi)) combinations.push('岁合日主');
  return combinations;
}

function checkYearSpecialCases(bazi: BaziChart, daYun: DaYunInfluence, yearGanZhiStr: string): string[] {
  const specialCases: string[] = [];
  const dayZhi = bazi.dayColumn ? bazi.dayColumn[1] : '';
  const yearZhi = yearGanZhiStr[1];
  const yearGan = yearGanZhiStr[0];
  const dayColumnStr = bazi.dayColumn || '';
  if (yearZhi === dayZhi) specialCases.push('岁冲日主');
  if (yearGan === dayColumnStr) specialCases.push('日柱伏吟');
  return specialCases;
}

function getYearRelationship(bazi: BaziChart, yearWuXing: WuXing | null, fatePattern: FatePatternAnalysis): string {
  if (!yearWuXing) return '流年平神';
  if (fatePattern.favorableWuXings.includes(yearWuXing)) return '流年用神';
  if (fatePattern.unfavorableWuXings.includes(yearWuXing)) return '流年忌神';
  return '流年平神';
}

function getYearRelationshipDetail(bazi: BaziChart, yearWuXing: WuXing | null, fatePattern: FatePatternAnalysis): string {
  if (!yearWuXing) return '流年五行既非用神也非忌神，影响平平';
  if (fatePattern.favorableWuXings.includes(yearWuXing)) return '流年五行为喜用神，能平衡命局，带来好运';
  if (fatePattern.unfavorableWuXings.includes(yearWuXing)) return '流年五行为忌神，会失衡命局，需谨慎';
  return '流年五行既非用神也非忌神，影响平平';
}

function getDaYunInteraction(daYunLuckLevel: DaYunLuck, liuNianLuckLevel: LiuNianLuck): string {
  if (daYunLuckLevel.includes('吉') && liuNianLuckLevel.includes('吉')) return '大运流年皆吉，岁运并临，运势极佳';
  if (daYunLuckLevel.includes('凶') && liuNianLuckLevel.includes('凶')) return '大运流年皆凶，岁运并临，运势严重不利';
  if (daYunLuckLevel.includes('吉') && liuNianLuckLevel.includes('凶')) return '大运吉流年凶，吉凶相抵，运势平平';
  if (daYunLuckLevel.includes('凶') && liuNianLuckLevel.includes('吉')) return '大运凶流年吉，吉凶相抵，稍有转机';
  return '运势平稳';
}

function getYearTemperatureEffect(bazi: BaziChart, yearWuXing: WuXing | null): 'favorable' | 'neutral' | 'unfavorable' {
  if (!yearWuXing) return 'neutral';
  const monthZhi = bazi.monthColumn ? bazi.monthColumn[1] : '';
  const tempValue = getMonthTemp(monthZhi);
  if (tempValue <= 20 && yearWuXing === '火') return 'favorable';
  if (tempValue >= 80 && yearWuXing === '水') return 'favorable';
  if (tempValue <= 35 && yearWuXing === '水') return 'unfavorable';
  if (tempValue >= 65 && yearWuXing === '火') return 'unfavorable';
  return 'neutral';
}

function getYearOverallImpact(luckLevel: LiuNianLuck, isYearFavorable: boolean): string {
  const impacts: Record<LiuNianLuck, string> = {
    '上吉': '流年用神到位，运势极佳，可大展宏图',
    '中吉': '流年用神到位，运势良好，事业学业顺利',
    '下吉': '流年用神到位，小有吉运，把握机会',
    '平': '流年平神，运势平稳，顺其自然',
    '下凶': '流年忌神得势，运势偏弱，需谨慎行事',
    '中凶': '流年忌神得势，压力较大，需化解小人',
    '大凶': '流年忌神得势，严重不利，需格外谨慎'
  };
  return impacts[luckLevel];
}

function getYearAdvice(luckLevel: LiuNianLuck, yearGanZhiStr: string, isYearFavorable: boolean): string[] {
  const advice: string[] = [];
  if (luckLevel.includes('吉')) {
    if (isYearFavorable) {
      advice.push('把握机遇，积极进取，可大展宏图');
      advice.push('贵人相助，可寻求合作或贵人引荐');
      advice.push('财运旺盛，可适当投资理财');
    }
    advice.push('宜动不宜静，可搬家、旅行、开业');
    advice.push('人际关系和谐，可拓展人脉');
  } else if (luckLevel === '平') {
    advice.push('稳中求进，不宜冒险');
    advice.push('保持现状，积蓄力量');
    advice.push('注意健康，劳逸结合');
  } else if (luckLevel.includes('凶')) {
    advice.push('谨慎行事，避免重大决策');
    advice.push('低调做人，减少应酬');
    advice.push('注意健康，特别是心脑血管');
    advice.push('化解小人，远离是非');
  }
  return advice;
}

function getYearCriticalWarnings(luckLevel: LiuNianLuck, yearGanZhiStr: string, dayZhi: string): string[] {
  const warnings: string[] = [];
  if (luckLevel.includes('凶')) {
    if (yearGanZhiStr[1] === dayZhi) warnings.push('岁冲日主，冲击核心命局，需格外谨慎');
    warnings.push('忌神得势，避免重大决策，化解小人');
    warnings.push('注意健康，特别是心脑血管疾病');
    warnings.push('人际关系紧张，低调做人，远离是非');
  }
  return warnings;
}

function getYearRemedies(luckLevel: LiuNianLuck, yearGanZhiStr: string): string[] {
  const remedies: string[] = [];
  const yearWuXing = getWuXingFromChar(yearGanZhiStr[1]);
  if (luckLevel.includes('凶') && yearWuXing) {
    if (yearWuXing === '木') {
      remedies.push('佩戴金饰，如金戒指、金项链');
      remedies.push('朝西方发展，多去金旺之地');
      remedies.push('穿白色、金色衣物');
    } else if (yearWuXing === '火') {
      remedies.push('多用水晶、珍珠饰品');
      remedies.push('朝北方发展，多去水旺之地');
      remedies.push('穿黑色、蓝色衣物');
    } else if (yearWuXing === '土') {
      remedies.push('多植树造林，接触大自然');
      remedies.push('朝东方发展，多去木旺之地');
      remedies.push('穿绿色、青色衣物');
    } else if (yearWuXing === '金') {
      remedies.push('多穿红色、橙色衣物');
      remedies.push('朝南方发展，多去火旺之地');
    } else if (yearWuXing === '水') {
      remedies.push('佩戴玉器、宝石饰品');
      remedies.push('多晒太阳，增加阳光照射');
      remedies.push('穿黄色、棕色衣物');
    }
  }
  return remedies;
}

export default {
  calculateDaYunLuck,
  calculateLiuNianLuck
};
