/**
 * 测试时柱计算
 */

import { Solar } from 'lunar-javascript';

// 测试19:45分的时柱
function testTimePillar() {
  console.log('========================================');
  console.log('测试时柱计算');
  console.log('========================================\n');

  const testCases = [
    { hour: 19, minute: 45, description: '19:45' },
    { hour: 19, minute: 30, description: '19:30' },
    { hour: 19, minute: 0, description: '19:00' },
    { hour: 18, minute: 45, description: '18:45' },
    { hour: 20, minute: 0, description: '20:00' },
  ];

  testCases.forEach(({ hour, minute, description }) => {
    const solar = Solar.fromYmdHms(1975, 11, 12, hour, minute, 0);
    const lunar = solar.getLunar();
    const eightChar = lunar.getEightChar();
    const timePillar = eightChar.getTime();

    console.log(`${description}:`);
    console.log(`  时柱：${timePillar}`);
    console.log(`  天干：${timePillar[0]}`);
    console.log(`  地支：${timePillar[1]}`);
    console.log();
  });

  console.log('时辰对照表：\n');
  console.log('23:00-00:59 - 子时');
  console.log('01:00-02:59 - 丑时');
  console.log('03:00-04:59 - 寅时');
  console.log('05:00-06:59 - 卯时');
  console.log('07:00-08:59 - 辰时');
  console.log('09:00-10:59 - 巳时');
  console.log('11:00-12:59 - 午时');
  console.log('13:00-14:59 - 未时');
  console.log('15:00-16:59 - 申时');
  console.log('17:00-18:59 - 酉时');
  console.log('19:00-20:59 - 戌时');
  console.log('21:00-22:59 - 亥时');
  console.log('23:00-00:59 - 子时\n');

  console.log('19:45分析：\n');
  console.log('  时辰：戌时（19:00-20:59）');
  console.log('  日干：壬水');
  console.log('  日支：戌土');
  console.log('  月干：丁火');
  console.log('  月支：亥水');
  console.log();
  console.log('  丁壬合化木：丁壬相合，化木');
  console.log('  时干起法：甲己之年丙作首，乙庚之岁戊为头');
  console.log('                丙辛之岁寻庚上，丁壬壬寅顺水流');
  console.log('                若问戊癸何方发，甲寅好不用求');
  console.log();
  console.log('  1975年：乙卯年');
  console.log('  时干计算：丁壬壬寅 → 从壬寅开始顺推');
  console.log('  子月：壬子，丑月：癸丑，寅月：甲寅...');
  console.log('  11月（子月）：壬子 → 子时：壬戌');
  console.log();
  console.log('  19:45时柱应为：壬戌（而非庚戌）\n');
}

// 运行测试
testTimePillar();
