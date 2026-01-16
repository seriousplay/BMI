
import { LineValue, HistoricalRef } from '../types';

// Trigram Binary (Bottom to Top)
const TRIGRAMS: Record<string, { name: string; nature: string; attribute: string }> = {
  '111': { name: '乾', nature: '天', attribute: '健' },
  '000': { name: '坤', nature: '地', attribute: '顺' },
  '100': { name: '震', nature: '雷', attribute: '动' },
  '011': { name: '巽', nature: '风', attribute: '入' },
  '010': { name: '坎', nature: '水', attribute: '陷' },
  '101': { name: '离', nature: '火', attribute: '丽' },
  '001': { name: '艮', nature: '山', attribute: '止' },
  '110': { name: '兑', nature: '泽', attribute: '悦' }
};

// Map of Binary string to the 64 hexagrams (Bottom to Top)
const HEX_IDENTIFIERS: Record<string, string> = {
  '111111': '乾', '000000': '坤', '100010': '屯', '010001': '蒙', '111010': '需', '010111': '讼',
  '000010': '师', '010000': '比', '111011': '小畜', '110111': '履', '111000': '泰', '000111': '否',
  '101111': '同人', '111101': '大有', '001000': '谦', '000100': '豫', '100110': '随', '011001': '蛊',
  '110000': '临', '000011': '观', '100101': '噬嗑', '101001': '贲', '000001': '剥', '100000': '复',
  '100111': '无妄', '111001': '大畜', '100001': '颐', '011110': '大过', '010010': '坎', '101101': '离',
  '001110': '咸', '011100': '恒', '001111': '遁', '111100': '大壮', '000101': '晋', '101000': '明夷',
  '101011': '家人', '110101': '睽', '001010': '蹇', '010100': '解', '110001': '损', '100011': '益',
  '111110': '夬', '011111': '姤', '000110': '萃', '011000': '升', '010110': '困', '011010': '井',
  '101110': '革', '011101': '鼎', '100100': '震', '001001': '艮', '001011': '渐', '110100': '归妹',
  '101100': '丰', '001101': '旅', '011011': '巽', '110110': '兑', '010011': '涣', '110010': '节',
  '110011': '中孚', '001100': '小过', '101010': '既济', '010101': '未济'
};

const HISTORICAL_STORIES: Record<string, Omit<HistoricalRef, 'hexagramName'>> = {
  '乾': {
    originalText: '天行健，君子以自强不息。',
    story: '周文王被囚羑里时，在逆境中潜心演易，终开周朝八百年基业。',
    moral: '处于积累期，需具备潜龙在渊的韧性。'
  },
  '坤': {
    originalText: '地势坤，君子以厚德载物。',
    story: '张良为黄石公拾鞋受书，以极大的隐忍与包容换来帝王之师的资本。',
    moral: '柔能克刚，厚德方能承载当前的重任。'
  },
  '屯': {
    originalText: '云雷屯，君子以经纶。',
    story: '汉高祖刘邦起于草莽，初期颠沛流离，正是万事开头难的屯难之象。',
    moral: '初创期阻力大是常态，应积极寻求助力，而非孤军奋战。'
  },
  '需': {
    originalText: '需，须也；险在前也。',
    story: '诸葛亮躬耕陇亩，静待天下有变。刘备三顾茅庐，方是出山之时。',
    moral: '等待不是无所事事，而是为了在最佳时机蓄势待发。'
  },
  '师': {
    originalText: '地中有水，师；君子以容民畜众。',
    story: '长平之战中，赵括纸上谈兵。此卦警示统帅需有实战经验与厚重之德。',
    moral: '现在需要严密的组织和强有力的领导，忌讳轻率行动。'
  },
  '泰': {
    originalText: '天地交，泰；后以财成天地之道。',
    story: '文景之治，天下太平。君臣一心，阴阳调和，乃是大吉之兆。',
    moral: '目前正是合作的最佳时期，沟通顺畅，事半功倍。'
  },
  '否': {
    originalText: '天地不交，否；君子以俭德辟难。',
    story: '南宋偏安一隅，奸臣当道，正直之士纷纷归隐以保全自身。',
    moral: '大环境不利，此时宜守不宜进，保护好核心利益。'
  },
  '谦': {
    originalText: '地中有山，谦；君子以裒多益寡。',
    story: '周公旦一沐三握发，一饭三吐哺，礼贤下士，故能定天下周礼。',
    moral: '功成不居，越是处于高位越要保持低调。'
  }
};

const calculateHexName = (binary: string): string => {
  const lowerBinary = binary.slice(0, 3);
  const upperBinary = binary.slice(3, 6);
  const lower = TRIGRAMS[lowerBinary];
  const upper = TRIGRAMS[upperBinary];
  const identifier = HEX_IDENTIFIERS[binary];

  if (!lower || !upper || !identifier) return '未知卦';

  if (lowerBinary === upperBinary) {
    return `${lower.name}为${lower.nature}`;
  }

  return `${upper.nature}${lower.nature}${identifier}`;
};

const getFallbackStory = (binary: string, name: string, hasMoving: boolean): Omit<HistoricalRef, 'hexagramName'> => {
  const lower = TRIGRAMS[binary.slice(0, 3)];
  const upper = TRIGRAMS[binary.slice(3, 6)];
  
  if (upper?.nature === '天' || lower?.nature === '天') {
    return {
      originalText: '刚健中正，自天佑之。',
      story: `在古代，《${name}》多用于占断重大决策。史书记载，这种卦象出现时，往往预示着上天对坚毅者的奖赏。`,
      moral: `贵在坚持原则，像苍天一样运行不息。${hasMoving ? '变动之处预示着新的法则正在形成。' : '目前宜保持定力。'}`
    };
  }
  
  if (upper?.nature === '地' || lower?.nature === '地') {
    return {
      originalText: '顺应天时，承载万物。',
      story: `《${name}》在汉代焦氏易林中，常被比作农耕之理。如同大地的春夏秋冬，自有其节奏。`,
      moral: `现在的关键在于"包容"与"承载"。不要急于求成，顺应事物的自然周期。`
    };
  }

  return {
    originalText: '变通趋时，谓之神。',
    story: `在易学传承中，《${name}》象征着阴阳能量的独特博弈。古人以此卦指导复杂的利益分配。`,
    moral: `局势正在发生质变。"${name}"提示您要关注底层逻辑的变动，顺势而为。`
  };
};

export const interpretWithRAG = async (lines: LineValue[], question: string): Promise<HistoricalRef & { transformedName: string }> => {
  // Ensure numeric values for safe comparison
  const numericLines = lines.map(l => Number(l));
  
  await new Promise(resolve => setTimeout(resolve, 800));

  // originalBinary: 1 for Yang (7, 9), 0 for Yin (6, 8)
  const originalBinary = numericLines.map(l => (l === 7 || l === 9) ? '1' : '0').join('');
  const originalName = calculateHexName(originalBinary);
  const coreIdentifier = HEX_IDENTIFIERS[originalBinary];

  // Moving lines check (6: Old Yin, 9: Old Yang)
  const hasMovingLines = numericLines.some(l => l === 6 || l === 9);

  // transformedLines: 
  // 6 (Old Yin) moves to 7 (Young Yang)
  // 9 (Old Yang) moves to 8 (Young Yin)
  // Others stay the same
  const transformedBinary = numericLines.map(l => {
    if (l === 6) return '1'; // changed to Yang
    if (l === 9) return '0'; // changed to Yin
    return (l === 7) ? '1' : '0';
  }).join('');

  const transformedName = hasMovingLines ? calculateHexName(transformedBinary) : '归于不动';

  const storyData = HISTORICAL_STORIES[coreIdentifier] || getFallbackStory(originalBinary, originalName, hasMovingLines);

  return {
    hexagramName: originalName,
    transformedName: transformedName,
    originalText: storyData.originalText,
    story: storyData.story,
    moral: storyData.moral
  };
};
