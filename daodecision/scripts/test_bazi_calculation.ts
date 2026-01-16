/**
 * 测试八字计算准确性
 */

import { Solar } from 'lunar-javascript';

// 测试1975-11-12 19:45 安庆
function test1975Bazi() {
  console.log('========================================');
  console.log('测试八字计算：1975-11-12 19:45 安庆');
  console.log('========================================\n');

  const birthDate = new Date(1975, 10, 12, 19, 45, 0); // 11月是10（0-indexed）
  const solar = Solar.fromYmdHms(1975, 11, 12, 19, 45, 0);
  const lunar = solar.getLunar();
  const eightChar = lunar.getEightChar();

  console.log('出生时间：');
  console.log(`  公历：${solar.toYmdHms()}`);
  console.log(`  农历：${lunar.toString()}\n`);

  console.log('八字排盘：');
  console.log(`  年柱：${eightChar.getYear()}`);
  console.log(`  月柱：${eightChar.getMonth()}`);
  console.log(`  日柱：${eightChar.getDay()}`);
  console.log(`  时柱：${eightChar.getTime()}\n`);

  console.log('预期正确八字：');
  console.log(`  年柱：乙卯`);
  console.log(`  月柱：丁亥`);
  console.log(`  日柱：壬戌`);
  console.log(`  时柱：辛亥\n`);

  const isYearCorrect = eightChar.getYear() === '乙卯';
  const isMonthCorrect = eightChar.getMonth() === '丁亥';
  const isDayCorrect = eightChar.getDay() === '壬戌';
  const isTimeCorrect = eightChar.getTime() === '辛亥';

  console.log('计算结果：');
  console.log(`  年柱：${isYearCorrect ? '✅ 正确' : '❌ 错误'}`);
  console.log(`  月柱：${isMonthCorrect ? '✅ 正确' : '❌ 错误'}`);
  console.log(`  日柱：${isDayCorrect ? '✅ 正确' : '❌ 错误'}`);
  console.log(`  时柱：${isTimeCorrect ? '✅ 正确' : '❌ 错误'}\n`);

  if (isYearCorrect && isMonthCorrect && isDayCorrect && isTimeCorrect) {
    console.log('✅ 八字计算完全正确！');
  } else {
    console.log('❌ 八字计算存在错误！');
  }
}

// 测试大运计算
function testDaYun() {
  console.log('\n========================================');
  console.log('测试大运计算');
  console.log('========================================\n');

  const solar = Solar.fromYmdHms(1975, 11, 12, 19, 45, 0);
  const lunar = solar.getLunar();
  const eightChar = lunar.getEightChar();
  
  // 男命
  const yun = eightChar.getYun(1);
  const daYunArr = yun.getDaYun();

  console.log('大运排布（男命，顺行）：\n');
  
  for (let i = 1; i < daYunArr.length && i <= 10; i++) {
    const dy = daYunArr[i];
    const startYear = dy.getStartYear();
    const endYear = dy.getEndYear();
    const ganZhi = dy.getGanZhi();
    
    console.log(`${i}. ${startYear}-${endYear}年（${startYear - 1975}-${endYear - 1975}岁）：${ganZhi}`);
  }
}

// 运行测试
test1975Bazi();
testDaYun();

console.log('\n========================================');
console.log('测试完成');
console.log('========================================');
