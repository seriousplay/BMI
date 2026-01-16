import { Solar, Lunar } from 'lunar-javascript';
import { UserProfile, BaziChart, DaYunInfo } from '../types';

const GAN_WUXING: Record<string, string> = {
  '甲': '木', '乙': '木', '丙': '火', '丁': '火', '戊': '土', '己': '土', '庚': '金', '辛': '金', '壬': '水', '癸': '水'
};

const ZHI_WUXING: Record<string, string> = {
  '子': '水', '亥': '水', '寅': '木', '卯': '木', '巳': '火', '午': '火', '申': '金', '酉': '金', '辰': '土', '戌': '土', '丑': '土', '未': '土'
};

const WUXING_RELATION: Record<string, Record<string, { type: string, label: string, desc: string }>> = {
  '木': {
    '木': { type: 'companion', label: '比劫·同袍', desc: '自我确立，竞争与合作并存' },
    '火': { type: 'output', label: '食伤·才华', desc: '激情燃烧，创造与表达流露' },
    '土': { type: 'wealth', label: '财星·征服', desc: '掌控资源，目标达成与现实构建' },
    '金': { type: 'power', label: '官杀·磨砺', desc: '责任加身，自我克制与权威挑战' },
    '水': { type: 'resource', label: '印枭·滋养', desc: '内省沉淀，学习与贵人扶持' }
  },
  '火': {
    '火': { type: 'companion', label: '比劫·同袍', desc: '自我确立，竞争与合作并存' },
    '土': { type: 'output', label: '食伤·才华', desc: '激情燃烧，创造与表达流露' },
    '金': { type: 'wealth', label: '财星·征服', desc: '掌控资源，目标达成与现实构建' },
    '水': { type: 'power', label: '官杀·磨砺', desc: '责任加身，自我克制与权威挑战' },
    '木': { type: 'resource', label: '印枭·滋养', desc: '内省沉淀，学习与贵人扶持' }
  },
  '土': {
    '土': { type: 'companion', label: '比劫·同袍', desc: '自我确立，竞争与合作并存' },
    '金': { type: 'output', label: '食伤·才华', desc: '激情燃烧，创造与表达流露' },
    '水': { type: 'wealth', label: '财星·征服', desc: '掌控资源，目标达成与现实构建' },
    '木': { type: 'power', label: '官杀·磨砺', desc: '责任加身，自我克制与权威挑战' },
    '火': { type: 'resource', label: '印枭·滋养', desc: '内省沉淀，学习与贵人扶持' }
  },
  '金': {
    '金': { type: 'companion', label: '比劫·同袍', desc: '自我确立，竞争与合作并存' },
    '水': { type: 'output', label: '食伤·才华', desc: '激情燃烧，创造与表达流露' },
    '木': { type: 'wealth', label: '财星·征服', desc: '掌控资源，目标达成与现实构建' },
    '火': { type: 'power', label: '官杀·磨砺', desc: '责任加身，自我克制与权威挑战' },
    '土': { type: 'resource', label: '印枭·滋养', desc: '内省沉淀，学习与贵人扶持' }
  },
  '水': {
    '水': { type: 'companion', label: '比劫·同袍', desc: '自我确立，竞争与合作并存' },
    '木': { type: 'output', label: '食伤·才华', desc: '激情燃烧，创造与表达流露' },
    '火': { type: 'wealth', label: '财星·征服', desc: '掌控资源，目标达成与现实构建' },
    '土': { type: 'power', label: '官杀·磨砺', desc: '责任加身，自我克制与权威挑战' },
    '金': { type: 'resource', label: '印枭·滋养', desc: '内省沉淀，学习与贵人扶持' }
  }
};

const getWuXing = (char: string): string => {
  return GAN_WUXING[char] || ZHI_WUXING[char] || '';
};

function getEquationOfTime(date: Date): number {
  const startOfYear = new Date(date.getFullYear(), 0, 1);
  const dayOfYear = Math.floor((date.getTime() - startOfYear.getTime()) / (1000 * 60 * 60 * 24)) + 1;
  const b = (2 * Math.PI * (dayOfYear - 81)) / 365;
  return 9.87 * Math.sin(2 * b) - 7.53 * Math.cos(b) - 1.5 * Math.sin(b);
};

export function getTrueSolarTime(date: Date, birthLongitude: number, timezoneOffset: number): Date {
  const standardMeridian = timezoneOffset * 15;
  const longitudeDiff = birthLongitude - standardMeridian;
  const longitudeCorrectionMinutes = longitudeDiff * 4;
  const eotCorrectionMinutes = getEquationOfTime(date);
  const totalCorrectionMs = (longitudeCorrectionMinutes + eotCorrectionMinutes) * 60 * 1000;
  return new Date(date.getTime() + totalCorrectionMs);
}

const getBirthSolar = (user: UserProfile): Solar | null => {
  if (!user.birthDate) {
    return null;
  }
  const [year, month, day] = user.birthDate.split('-').map(Number);
  let hour = 12, minute = 0;
  if (user.birthTime) {
    [hour, minute] = user.birthTime.split(':').map(Number);
  }
  
  let birthDate = new Date(year, month - 1, day, hour, minute);
  if (user.longitude !== undefined && user.timezoneOffset !== undefined) {
    birthDate = getTrueSolarTime(birthDate, user.longitude, user.timezoneOffset);
  }
  return Solar.fromYmdHms(birthDate.getFullYear(), birthDate.getMonth() + 1, birthDate.getDate(), birthDate.getHours(), birthDate.getMinutes(), 0);
};

export const calculateBazi = (user: UserProfile): BaziChart => {
  try {
    const solar = getBirthSolar(user);
    if (!solar) {
      return {
        year: { gan: '未知', zhi: '未知', wuXing: '未知' },
        month: { gan: '未知', zhi: '未知', wuXing: '未知' },
        day: { gan: '未知', zhi: '未知', wuXing: '未知' },
        hour: { gan: '未知', zhi: '未知', wuXing: '未知' },
        dayMaster: '未知',
        dayMasterElement: '未知',
        elements: {},
        elementStrength: '未知',
        shenSha: [],
        usefulGods: []
      };
    }

    const lunar = solar.getLunar();
    const eightChar = lunar.getEightChar();

    const yearCol = eightChar.getYear();
    const monthCol = eightChar.getMonth();
    const dayCol = eightChar.getDay();
    const timeCol = user.birthTime ? eightChar.getTime() : '未知';

    const counts: Record<string, number> = { '金': 0, '木': 0, '水': 0, '火': 0, '土': 0 };
    const pillars = [yearCol, monthCol, dayCol];
    if (user.birthTime) {
      pillars.push(timeCol);
    }

    pillars.forEach(p => {
      if (!p || p.length < 2) return;
      const wxG = getWuXing(p[0]), wxZ = getWuXing(p[1]);
      if (wxG) counts[wxG]++;
      if (wxZ) counts[wxZ]++;
    });

    const dayMaster = dayCol[0];
    const dayMasterElement = getWuXing(dayMaster);
    
    let elementStrength = '平';
    const selfStrength = counts[dayMasterElement] || 0;
    const totalCount = Object.values(counts).reduce((sum, v) => sum + v, 0);
    if (selfStrength >= totalCount / 3) {
      elementStrength = '旺';
    } else if (selfStrength <= totalCount / 5) {
      elementStrength = '休';
    }

    return {
      year: { gan: yearCol[0], zhi: yearCol[1], wuXing: getWuXing(yearCol[0]) },
      month: { gan: monthCol[0], zhi: monthCol[1], wuXing: getWuXing(monthCol[0]) },
      day: { gan: dayCol[0], zhi: dayCol[1], wuXing: getWuXing(dayCol[0]) },
      hour: { gan: timeCol[0] || '未知', zhi: timeCol[1] || '未知', wuXing: getWuXing(timeCol[0] || '未知') },
      dayMaster: dayMaster,
      dayMasterElement: dayMasterElement,
      elements: counts,
      elementStrength: elementStrength,
      shenSha: [],
      usefulGods: [],
      yearColumn: yearCol,
      monthColumn: monthCol,
      dayColumn: dayCol,
      timeColumn: timeCol
    };
  } catch (e) {
    console.error("Bazi Calculation Error:", e);
    return {
      year: { gan: '未知', zhi: '未知', wuXing: '未知' },
      month: { gan: '未知', zhi: '未知', wuXing: '未知' },
      day: { gan: '未知', zhi: '未知', wuXing: '未知' },
      hour: { gan: '未知', zhi: '未知', wuXing: '未知' },
      dayMaster: '未知',
      dayMasterElement: '未知',
      elements: {},
      elementStrength: '未知',
      shenSha: [],
      usefulGods: []
    };
  }
};

export const calculateDaYunList = (user: UserProfile): DaYunInfo[] => {
  try {
    const solar = getBirthSolar(user);
    if (!solar) {
      return [];
    }

    const lunar = solar.getLunar();
    const eightChar = lunar.getEightChar();
    const genderNum = user.gender === 'male' ? 1 : 0;
    const yun = eightChar.getYun(genderNum);
    const daYunArr = yun.getDaYun();
    
    const dayMaster = eightChar.getDay()[0];
    const dmElement = getWuXing(dayMaster);
    const result: DaYunInfo[] = [];

    for (let i = 1; i < daYunArr.length; i++) {
       const dy = daYunArr[i];
       const startYear = dy.getStartYear();
       const endYear = dy.getEndYear();
       const ganZhi = dy.getGanZhi();
       
       if (startYear > new Date().getFullYear() + 60) break;
       if (endYear < startYear) continue;

       const gan = ganZhi[0];
       const zhi = ganZhi[1];
       const ganWuXing = getWuXing(gan);
       const zhiWuXing = getWuXing(zhi);
       
       let relationLabel = '大运';
       let relationDesc = '气场流转';
       
       if (dmElement && ganWuXing) {
         const rel = WUXING_RELATION[dmElement]?.[ganWuXing];
         if (rel) {
           relationLabel = rel.label;
           relationDesc = rel.desc;
         }
       }

       result.push({
         startYear,
         endYear,
         ganZhi,
         ganWuXing,
         zhiWuXing,
         relationLabel,
         relationDesc
       });
    }

    return result;
  } catch (e) {
    console.error("DaYun Calc Error", e);
    return [];
  }
};

export const calculateCurrentBazi = (): BaziChart => {
  const now = new Date();
  const solar = Solar.fromDate(now);
  const eightChar = solar.getLunar().getEightChar();
  return {
    year: { gan: eightChar.getYear()[0], zhi: eightChar.getYear()[1], wuXing: getWuXing(eightChar.getYear()[0]) },
    month: { gan: eightChar.getMonth()[0], zhi: eightChar.getMonth()[1], wuXing: getWuXing(eightChar.getMonth()[0]) },
    day: { gan: eightChar.getDay()[0], zhi: eightChar.getDay()[1], wuXing: getWuXing(eightChar.getDay()[0]) },
    hour: { gan: eightChar.getTime()[0], zhi: eightChar.getTime()[1], wuXing: getWuXing(eightChar.getTime()[0]) },
    dayMaster: eightChar.getDay()[0],
    dayMasterElement: getWuXing(eightChar.getDay()[0]),
    elements: {},
    elementStrength: '平',
    shenSha: [],
    usefulGods: []
  };
};

export const getYearGanZhi = (year: number): string => {
  try {
    const lunar = Lunar.fromYmd(year, 6, 1);
    return lunar.getYearInGanZhi();
  } catch (e) {
    return '';
  }
};

export const calculateDailyInsight = (userDayColumn: string | undefined): {
  todayGanZhi: string;
  relationLabel: string;
  relationDesc: string;
  todayWuXing: string;
} | null => {
  if (!userDayColumn || userDayColumn.length < 1) return null;
  try {
    const today = new Date();
    const solar = Solar.fromDate(today);
    const lunar = solar.getLunar();
    const todayGanZhi = lunar.getDayInGanZhi();
    const todayStem = todayGanZhi[0];
    const userStem = userDayColumn[0];
    const userElement = getWuXing(userStem);
    const dayElement = getWuXing(todayStem);
    if (!userElement || !dayElement) return null;
    const rel = WUXING_RELATION[userElement]?.[dayElement];
    return {
      todayGanZhi,
      todayWuXing: dayElement,
      relationLabel: rel?.label || '平运',
      relationDesc: rel?.desc || '气场平和，顺其自然'
    };
  } catch (e) {
    console.error("Daily insight error", e);
    return null;
  }
};
