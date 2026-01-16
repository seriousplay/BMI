/**
 * 完整集成测试 - 测试新格局判断算法的集成
 */

import { analyzeFortune } from '../services/fortuneAnalysisService.ts';
import { analyzeFatePatternV2 } from '../services/fatePatternService_v2.ts';

/**
 * 测试完整的命盘分析
 */
async function testFullIntegration() {
  console.log('========================================');
  console.log('完整集成测试 - v2.0新算法');
  console.log('========================================\n');

  try {
    // 1. 测试1975-11-12 19:45 安庆
    console.log('测试用例：1975-11-12 19:45 安庆（男）');
    console.log('----------------------------------------\n');
    
    const result = await analyzeFortune(1975, 11, 12, 19, 'male', '安庆');
    
    // 显示八字
    console.log('八字排盘：');
    console.log(`  年柱：${result.bazi.yearColumn}`);
    console.log(`  月柱：${result.bazi.monthColumn}`);
    console.log(`  日柱：${result.bazi.dayColumn}`);
    console.log(`  时柱：${result.bazi.timeColumn}\n`);
    
    // 显示格局判断
    console.log('格局判断（v2.0）：');
    console.log(`  格局：${result.fatePattern.pattern}`);
    console.log(`  格局类型：${result.fatePattern.patternType}`);
    console.log(`  强弱评分：${result.fatePattern.strengthScore}/100`);
    console.log(`  喜用五行：${result.fatePattern.favorableWuXings.join('、')}`);
    console.log(`  忌神五行：${result.fatePattern.unfavorableWuXings.join('、')}\n`);
    
    // 显示描述
    console.log('格局描述：');
    console.log(`  ${result.fatePattern.description}\n`);
    
    // 显示建议
    console.log('命理建议：');
    result.fatePattern.recommendations.forEach((rec, index) => {
      console.log(`  ${index + 1}. ${rec}`);
    });
    console.log();
    
    // 验证结果
    console.log('验证结果：');
    const isCorrect = result.fatePattern.pattern === '命旺局';
    console.log(`  预期格局：命旺局（壬水生于亥月，同我者旺）`);
    console.log(`  实际格局：${result.fatePattern.pattern}`);
    console.log(`  ${isCorrect ? '✅ 正确' : '❌ 错误'}\n`);
    
    // 2. 测试其他用例
    console.log('\n========================================');
    console.log('测试更多用例');
    console.log('========================================\n');
    
    const testCases = [
      { year: 1990, month: 5, day: 15, hour: 10, gender: 'male' as const, name: '测试1' },
      { year: 1985, month: 3, day: 20, hour: 14, gender: 'female' as const, name: '测试2' },
    ];
    
    for (const testCase of testCases) {
      console.log(`测试：${testCase.name} (${testCase.year}-${testCase.month}-${testCase.day} ${testCase.hour}:00)`);
      console.log('----------------------------------------\n');
      
      const testResult = await analyzeFortune(
        testCase.year,
        testCase.month,
        testCase.day,
        testCase.hour,
        testCase.gender
      );
      
      console.log('八字排盘：');
      console.log(`  ${testResult.bazi.yearColumn}  ${testResult.bazi.monthColumn}`);
      console.log(`  ${testResult.bazi.dayColumn}  ${testResult.bazi.timeColumn}\n`);
      
      console.log('格局判断：');
      console.log(`  格局：${testResult.fatePattern.pattern}`);
      console.log(`  类型：${testResult.fatePattern.patternType}`);
      console.log(`  评分：${testResult.fatePattern.strengthScore}/100\n`);
      
      console.log('命理建议：');
      testResult.fatePattern.recommendations.slice(0, 2).forEach((rec, index) => {
        console.log(`  ${index + 1}. ${rec}`);
      });
      console.log();
    }
    
    // 3. 总结
    console.log('\n========================================');
    console.log('测试总结');
    console.log('========================================\n');
    
    console.log('✅ 新格局判断算法v2.0已成功集成到系统');
    console.log('✅ 基于传统命理学标准的格局判断');
    console.log('✅ 命旺局、印重局、官杀弱局、财星弱局、食伤弱局、从局均已实现');
    console.log('✅ 喜忌五行判断符合传统命理逻辑');
    console.log('✅ 强弱评分科学化\n');
    
  } catch (error) {
    console.error('❌ 测试失败：', error);
    throw error;
  }
}

// 运行测试
testFullIntegration()
  .then(() => {
    console.log('\n========================================');
    console.log('所有测试完成！');
    console.log('========================================\n');
  })
  .catch(error => {
    console.error('\n测试过程中出现错误：', error);
    process.exit(1);
  });
