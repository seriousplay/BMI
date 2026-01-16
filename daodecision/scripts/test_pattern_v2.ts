/**
 * 测试格局判断逻辑 v2.0
 */

import { analyzeFatePatternV2 } from '../services/fatePatternService_v2';

// 测试用例：1975-11-12 19:45 安庆
function test1975Pattern() {
  console.log('========================================');
  console.log('测试格局判断 v2.0');
  console.log('========================================\n');

  const bazi = {
    year: { gan: '乙', zhi: '卯', wuXing: '木' },
    month: { gan: '丁', zhi: '亥', wuXing: '火' },
    day: { gan: '壬', zhi: '戌', wuXing: '水' },
    hour: { gan: '庚', zhi: '戌', wuXing: '金' },
    dayMaster: '壬',
    dayMasterElement: '水',
    monthBranch: '亥',
    monthBranchElement: '水',
    yearColumn: '乙卯',
    monthColumn: '丁亥',
    dayColumn: '壬戌',
    timeColumn: '庚戌',
    elements: { 木: 2, 火: 2, 土: 2, 金: 1, 水: 1 },
    elementStrength: '旺',
    shenSha: [],
    usefulGods: []
  };

  console.log('八字排盘：');
  console.log(`  年柱：${bazi.yearColumn}`);
  console.log(`  月柱：${bazi.monthColumn}`);
  console.log(`  日柱：${bazi.dayColumn}`);
  console.log(`  时柱：${bazi.timeColumn}\n`);

  console.log('预期格局分析：');
  console.log(`  日主：壬水`);
  console.log(`  月令：亥水`);
  console.log(`  关系：同我（水生水）`);
  console.log(`  日元有根：需要检查`);
  console.log(`  预期格局：命旺局（同我者旺）\n`);

  const pattern = analyzeFatePatternV2(bazi);

  console.log('实际格局分析：\n');
  console.log(`格局类型：${pattern.pattern}`);
  console.log(`格局分类：${pattern.patternType}`);
  console.log(`日干与月令关系：${pattern.relationship}`);
  console.log(`日元有根：${pattern.hasRoot}`);
  console.log(`强弱评分：${pattern.strengthScore}/100\n`);

  console.log('喜忌五行：');
  console.log(`  喜用五行：${pattern.favorableWuXings.join('、')}`);
  console.log(`  忌神五行：${pattern.unfavorableWuXings.join('、')}\n`);

  console.log('格局描述：');
  console.log(pattern.description);

  console.log('\n建议：');
  pattern.recommendations.forEach(rec => {
    console.log(`  - ${rec}`);
  });

  console.log('\n========================================');
  console.log('测试完成');
  console.log('========================================');
}

// 运行测试
test1975Pattern();
