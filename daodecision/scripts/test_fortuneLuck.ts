/**
 * 吉凶判断服务测试脚本
 */

import { calculateDaYunLuck, calculateLiuNianLuck, DaYunLuck, LiuNianLuck } from '../services/fortuneLuckService';
import { BaziChart, DaYunInfo, WuXing, FatePatternAnalysis, FatePatternType } from '../types';

// 创建测试用八字
function createTestBazi(): BaziChart {
  return {
    year: { gan: '乙', zhi: '亥', wuXing: '水' },
    month: { gan: '己', zhi: '亥', wuXing: '土' },
    day: { gan: '甲', zhi: '午', wuXing: '火' },
    hour: { gan: '庚', zhi: '子', wuXing: '金' },
    yearColumn: '乙亥',
    monthColumn: '己亥',
    dayColumn: '甲午',
    hourColumn: '庚子',
    dayMaster: '甲',
    dayMasterElement: '木',
    elements: { '木': 3, '火': 2, '土': 5, '金': 4, '水': 1 },
    elementStrength: '旺',
    shenSha: [],
    usefulGods: []
  };
}

// 创建测试用大运
function createTestDaYun(index: number): DaYunInfo {
  const daYunGanZhi = [
    '甲子', '乙丑', '丙寅', '丁卯', '戊辰', '己巳', '庚午', '辛未', '壬申', '癸酉',
    '甲戌', '乙亥', '丙子', '丁丑', '戊寅', '己卯', '庚辰', '辛巳', '壬午', '癸未'
  ];
  
  const daYunWuXing: WuXing[] = [
    '木', '木', '火', '火', '土', '土',
    '木', '木', '火', '火', '土', '土',
    '金', '金', '水', '水', '木', '木',
    '金', '金', '水', '水', '木', '木'
  ];
  
  return {
    ganZhi: daYunGanZhi[index],
    ganWuXing: daYunWuXing[index],
    zhiWuXing: daYunWuXing[index],
    startYear: 1975 + (index * 10),
    endYear: 1975 + (index * 10) + 9,
    relationLabel: '大运',
    isCurrent: false
  };
}

// 创建测试用命局分析
function createTestFatePattern(): FatePatternAnalysis {
  return {
    pattern: 'strong_body' as FatePatternType,
    patternName: '身旺格 - 比劫帮身，身强用财' as string,
    dayMasterStrength: '偏强',
    overallStrength: '偏强',
    favorableWuXings: ['火', '土', '木'],
    unfavorableWuXings: ['金', '水'],
    dayMasterElement: '木',
    balanceScore: 65,
    mainCharacteristics: ['比劫帮身', '身强用财'],
    keyPoints: [
      '日主甲木，生于午月',
      '比劫帮身，身强用财',
      '喜用火土，忌金水'
    ],
    recommendations: ['宜用火土', '忌金水'],
    description: '此格为身旺格'
  };
}

// 测试大运吉凶
function testDaYunLuck() {
  console.log('========== 测试大运吉凶 =========');
  
  const bazi = createTestBazi();
  const fatePattern = createTestFatePattern();
  
  for (let i = 0; i < 4; i++) {
    const daYun = createTestDaYun(i);
    const result = calculateDaYunLuck(bazi, daYun, fatePattern);
    
    console.log(`\n大运${i + 1} (${daYun.ganZhi}) ${daYun.startYear}-${daYun.endYear}年`);
    console.log(`  吉凶等级: ${result.luckLevel}`);
    console.log(`  运势分数: ${result.luckScore}`);
    console.log(`  是否重要: ${result.isImportant ? '是' : '否'}`);
    console.log(`  五行关系: ${result.structuralImpact.relationship}`);
    console.log(`  是否用神: ${result.structuralImpact.isFavorable ? '是' : '否'}`);
    console.log(`  冲合关系: ${result.structuralImpact.clashes.join(', ') || '无'}`);
    console.log(`  寒热影响: ${result.structuralImpact.temperatureEffect}`);
    console.log(`  整体影响: ${result.structuralImpact.overallImpact}`);
    console.log(`  建议: ${result.structuralImpact.advice.join('; ')}`);
    
    if (result.luckLevel.includes('凶')) {
      console.log(`  化解: ${result.structuralImpact.remedies.join('; ')}`);
    }
  }
}

// 测试流年吉凶
function testLiuNianLuck() {
  console.log('\n========== 测试流年吉凶 =========');
  
  const bazi = createTestBazi();
  const fatePattern = createTestFatePattern();
  
  // 测试第一个大运的流年
  const firstDaYun = createTestDaYun(0);
  const daYunInfluence = calculateDaYunLuck(bazi, firstDaYun, fatePattern);
  
  for (let year = daYunInfluence.startYear; year <= daYunInfluence.endYear; year++) {
    const liuNianResult = calculateLiuNianLuck(bazi, daYunInfluence, year, fatePattern);
    
    console.log(`\n${year}年 (${liuNianResult.ganZhi}) - ${liuNianResult.age}岁`);
    console.log(`  吉凶等级: ${liuNianResult.luckLevel}`);
    console.log(`  运势分数: ${liuNianResult.luckScore}`);
    console.log(`  是否重要: ${liuNianResult.isImportant ? '是' : '否'}`);
    console.log(`  与大运关系: ${liuNianResult.structuralImpact.daYunInteraction}`);
    console.log(`  流年关系: ${liuNianResult.structuralImpact.relationship}`);
    
    if (liuNianResult.structuralImpact.clashes.length > 0) {
      console.log(`  冲合关系: ${liuNianResult.structuralImpact.clashes.join(', ')}`);
    }
    
    if (liuNianResult.structuralImpact.specialCases.length > 0) {
      console.log(`  特殊情况: ${liuNianResult.structuralImpact.specialCases.join(', ')}`);
    }
    
    if (liuNianResult.structuralImpact.criticalWarnings && liuNianResult.structuralImpact.criticalWarnings.length > 0) {
      console.log(`  重要警告: ${liuNianResult.structuralImpact.criticalWarnings.join('; ')}`);
    }
    
    if (liuNianResult.luckLevel.includes('凶')) {
      console.log(`  化解: ${liuNianResult.structuralImpact.remedies.join('; ')}`);
    }
  }
}

// 测试吉凶等级边界
function testLuckLevelBoundaries() {
  console.log('\n========== 测试吉凶等级边界 =========');
  
  const boundaries: { score: number; level: string }[] = [
    { score: 100, level: '上吉' },
    { score: 50, level: '中吉' },
    { score: 20, level: '下吉' },
    { score: 0, level: '平' },
    { score: -20, level: '下凶' },
    { score: -50, level: '中凶' },
    { score: -100, level: '大凶' }
  ];
  
  boundaries.forEach(b => {
    console.log(`分数 ${b.score}: ${b.level}`);
  });
}

// 测试用神/忌神判断
function testFavorableUnfavorable() {
  console.log('\n========== 测试用神/忌神判断 =========');
  
  const bazi = createTestBazi();
  const fatePattern = createTestFatePattern();
  
  const testWuXing: WuXing[] = ['木', '火', '土', '金', '水'];
  
  testWuXing.forEach(wuXing => {
    const isFavorable = fatePattern.favorableWuXings.includes(wuXing);
    const isUnfavorable = fatePattern.unfavorableWuXings.includes(wuXing);
    
    console.log(`${wuXing}: ${isFavorable ? '用神' : isUnfavorable ? '忌神' : '平神'}`);
  });
}

// 测试岁冲日主
function testYearDayMasterClash() {
  console.log('\n========== 测试岁冲日主 =========');
  
  const bazi = createTestBazi();
  const fatePattern = createTestFatePattern();
  const firstDaYun = createTestDaYun(0);
  const daYunInfluence = calculateDaYunLuck(bazi, firstDaYun, fatePattern);
  
  // 找出岁冲日主的年份
  for (let year = daYunInfluence.startYear; year <= daYunInfluence.endYear; year++) {
    const liuNianResult = calculateLiuNianLuck(bazi, daYunInfluence, year, fatePattern);
    
    if (liuNianResult.structuralImpact.clashes.includes('岁冲日主')) {
      console.log(`${year}年 (${liuNianResult.ganZhi}): 岁冲日主，吉凶等级: ${liuNianResult.luckLevel}`);
    }
  }
}

// 运行所有测试
export function runAllTests() {
  console.log('\n');
  console.log('========================================');
  console.log('  吉凶判断服务测试');
  console.log('========================================\n');
  
  testDaYunLuck();
  testLiuNianLuck();
  testLuckLevelBoundaries();
  testFavorableUnfavorable();
  testYearDayMasterClash();
  
  console.log('\n========================================');
  console.log('  测试完成');
  console.log('========================================\n');
}

// 如果直接运行此文件
if (require.main === module) {
  runAllTests();
}
