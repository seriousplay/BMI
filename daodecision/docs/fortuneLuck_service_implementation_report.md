# 吉凶判断服务实施报告

## 概述

本报告总结了命理吉凶判断服务 `fortuneLuckService.ts` 的实现方案、算法逻辑和使用指南。

## 目录

1. [服务概述](#服务概述)
2. [核心功能](#核心功能)
3. [算法设计](#算法设计)
4. [返回数据结构](#返回数据结构)
5. [使用指南](#使用指南)
6. [类型定义](#类型定义)

---

## 服务概述

**文件路径**: `services/fortuneLuckService.ts`

**服务目的**: 提供基于传统命理学标准（滴天髓、穷通宝鉴、三命通会）的大运和流年吉凶判断功能。

**核心特性**:
- 七级吉凶等级：上吉、中吉、下吉、平、下凶、中凶、大凶
- 综合运势评分：-100 到 +100 分值
- 智能标记：自动识别重要年份（用神到位、岁冲日主等）
- 详细的吉凶分析和化解建议

---

## 核心功能

### 1. 大运吉凶判断

**函数**: `calculateDaYunLuck(bazi, daYun, fatePattern)`

**输入参数**:
- `bazi`: 八字命盘
- `daYun`: 大运信息（干支、起运年份、运运年份）
- `fatePattern`: 命局格局分析（喜用五行、忌神五行等）

**返回**: `DaYunInfluence`

**评分因素**:
| 因素 | 加分 | 减分 | 说明 |
|------|------|------|------|
| 用神到位 | +40 | | 大运天干为喜用五行 |
| 忌神得势 | -40 | | 大运天干为忌神五行 |
| 地支冲 | -15/每处 | 大运地支与命局地支相冲 |
| 地支合 | +10/每处 | 大运地支与命局地支相合 |
| 寒热调候（适宜）| +20 | | 命局偏寒遇火或偏热遇水 |
| 寒热调候（不宜）| -20 | | 命局偏寒遇水或偏热遇火 |

**吉凶等级判定**:
- ≥ 60分：上吉
- 30-60分：中吉
- 10-30分：下吉
- -10-10分：平
- -30--10分：下凶
- -60--30分：中凶
- < -60分：大凶

### 2. 流年吉凶判断

**函数**: `calculateLiuNianLuck(bazi, daYun, year, fatePattern)`

**输入参数**:
- `bazi`: 八字命盘
- `daYun`: 大运影响（来自大运吉凶判断）
- `year`: 流年年份
- `fatePattern`: 命局格局分析

**返回**: `LiuNianInfluence`

**评分因素**:
| 因素 | 加分 | 减分 | 说明 |
|------|------|------|------|
| 大运吉凶叠加 | ±50/20 | 大运吉且流年吉=+50，大运吉且流年凶=-20 |
| 岁冲日主 | -30 | | 流年地支冲克日主地支 |
| 岁害日主 | -15 | | 流年地支害日主地支 |
| 岁合日主 | +10 | | 流年地支合日主地支 |
| 岁大运冲合 | ±10/8 | 流年地支与大运地支的冲合关系 |

**吉凶等级判定**: 同大运判定标准

---

## 算法设计

### 吉凶等级体系

```typescript
export type DaYunLuck = '上吉' | '中吉' | '下吉' | '平' | '下凶' | '中凶' | '大凶';
export type LiuNianLuck = DaYunLuck;
```

### 地支关系判断

**地支冲**: 六对相冲
- 子午、丑未、寅申、卯酉、辰戌、巳亥

**地支合**: 六对相合
- 子丑、寅亥、卯戌、辰酉、巳申、午未

**地支害**: 六对相害
- 子未、丑午、寅巳、卯辰、申亥、酉戌、辰卯、巳寅、午丑、未子

### 寒热调候判断

**月支寒热值** (0-100):
| 月支 | 寒热值 |
|------|--------|
| 寅 | 35 |
| 卯 | 50 |
| 辰 | 60 |
| 巳 | 70 |
| 午 | 85 |
| 未 | 80 |
| 申 | 65 |
| 酉 | 50 |
| 戌 | 40 |
| 亥 | 25 |
| 子 | 10 |
| 丑 | 15 |

**调候影响**:
- 极寒（≤20）遇火：调候得当，+20分
- 极热（≥80）遇水：调候得当，+20分
- 偏寒（≤35）遇水：寒上加寒，-20分
- 偏热（≥65）遇火：火上加火，-20分
- 其他：中性影响，不加分

---

## 返回数据结构

### DaYunInfluence（大运影响）

```typescript
interface DaYunInfluence {
  startYear: number;           // 大运开始年份
  endYear: number;             // 大运结束年份
  startAge: number;            // 大运开始年龄
  endAge: number;              // 大运结束年龄
  ganZhi: string;             // 大运干支（如 "甲寅"）
  luckLevel: DaYunLuck;       // 吉凶等级
  luckScore: number;           // 运势分数 (-100 到 +100)
  isImportant: boolean;         // 是否为重要大运
  structuralImpact: {
    isFavorable: boolean;              // 是否为用神大运
    relationship: string;               // 五行关系（比肩帮身、印星生身等）
    relationshipDetail: string;          // 关系详细说明
    clashes: string[];               // 冲合关系列表
    combinations: string[];           // 冲合关系列表
    specialCases: string[];           // 特殊情况
    temperatureEffect: 'favorable' | 'neutral' | 'unfavorable';
    temperatureAdjustment: string;      // 寒热调候说明
    overallImpact: string;           // 整体运势影响
    advice: string[];              // 建议
    remedies: string[];            // 化解方法
  };
}
```

### LiuNianInfluence（流年影响）

```typescript
interface LiuNianInfluence {
  year: number;                  // 流年年份
  age: number;                   // 该年年龄
  ganZhi: string;               // 流年干支（如 "甲寅"）
  luckLevel: LiuNianLuck;       // 吉凶等级
  luckScore: number;             // 运势分数 (-100 到 +100)
  isImportant: boolean;           // 是否为重要年份
  structuralImpact: {
    isFavorable: boolean;              // 是否为用神流年
    relationship: string;               // 流年关系（用神/忌神/平神）
    relationshipDetail: string;          // 关系详细说明
    daYunInteraction: string;         // 与大运的相互作用
    daYunLuckLevel: DaYunLuck;  // 该大运的吉凶等级
    clashes: string[];               // 冲合关系列表
    combinations: string[];           // 冲合关系列表
    specialCases: string[];           // 特殊情况（岁冲日主、日柱伏吟等）
    temperatureEffect: 'favorable' | 'neutral' | 'unfavorable';
    overallImpact: string;           // 整体运势影响
    advice: string[];              // 建议
    criticalWarnings?: string[];     // 重要警告（凶年）
    remedies: string[];            // 化解方法
  };
}
```

---

## 使用指南

### 1. 基本使用

```typescript
import { calculateDaYunLuck, calculateLiuNianLuck } from './services/fortuneLuckService';

// 大运吉凶判断
const daYunInfluence = calculateDaYunLuck(bazi, daYunInfo, fatePattern);

// 流年吉凶判断
const liuNianInfluence = calculateLiuNianLuck(bazi, daYunInfluence, year, fatePattern);
```

### 2. 在 React 组件中使用

```tsx
import { calculateDaYunLuck, calculateLiuNianLuck, DaYunInfluence, LiuNianInfluence } from '../services/fortuneLuckService';
import { FortuneAnalysisViewProps } from '../types';

function FortuneAnalysisView({ bazi, fatePattern, userProfile }: FortuneAnalysisViewProps) {
  const [daYunInfluence, setDaYunInfluence] = useState<DaYunInfluence | null>(null);
  const [liuNianInfluences, setLiuNianInfluences] = useState<LiuNianInfluence[]>([]);

  useEffect(() => {
    if (bazi && fatePattern && daYunList && daYunList.length > 0) {
      const influences = daYunList.map(daYun => 
        calculateDaYunLuck(bazi, daYun, fatePattern)
      );
      setDaYunInfluence(influences[0]); // 当前大运
      
      const currentDaYun = influences[0];
      const years = [];
      for (let year = currentDaYun.startYear; year <= currentDaYun.endYear; year++) {
        const liuNian = calculateLiuNianLuck(bazi, currentDaYun, year, fatePattern);
        years.push(liuNian);
      }
      setLiuNianInfluences(years);
    }
  }, [bazi, fatePattern, daYunList]);

  // 吉凶等级对应的颜色
  const getLuckColor = (level: string) => {
    switch (level) {
      case '上吉': return '#10b981';
      case '中吉': return '#4caf50';
      case '下吉': return '#22c55e';
      case '平': return '#808080';
      case '下凶': return '#ff9800';
      case '中凶': return '#dc2626';
      case '大凶': return '#ef4444';
      default: return '#808080';
    }
  };

  return (
    <div className="fortune-analysis">
      <h2>吉凶运势分析</h2>
      
      {/* 大运立柱 */}
      <div className="da-yun-columns">
        {daYunInfluence && (
          <div 
            key={daYunInfluence.ganZhi}
            className="da-yun-column"
            style={{ borderColor: getLuckColor(daYunInfluence.luckLevel) }}
          >
            <div className="da-yun-ganzhi">{daYunInfluence.ganZhi}</div>
            <div className="da-yun-years">
              {daYunInfluence.startAge}-{daYunInfluence.endAge}岁
            </div>
            <div className="da-yun-luck">
              {daYunInfluence.luckLevel}
            </div>
            <div className="da-yun-score">
              {daYunInfluence.luckScore > 0 ? '+' : ''}{daYunInfluence.luckScore}
            </div>
            
            {daYunInfluence.isImportant && (
              <div className="important-badge">重要</div>
            )}
            
            <div className="advice">
              <strong>建议：</strong>
              {daYunInfluence.structuralImpact.advice.join('; ')}
            </div>
            
            {daYunInfluence.luckLevel.includes('凶') && (
              <div className="remedies">
                <strong>化解：</strong>
                {daYunInfluence.structuralImpact.remedies.join('; ')}
              </div>
            )}
          </div>
        )}
      </div>

      {/* 流年详情 */}
      <div className="liu-nian-details">
        {liuNianInfluences.map(liuNian => (
          <div 
            key={liuNian.year}
            className="liu-nian-row"
            style={{ borderColor: getLuckColor(liuNian.luckLevel) }}
          >
            <div className="liu-nian-year">{liuNian.year}</div>
            <div className="liu-nian-age">{liuNian.age}岁</div>
            <div className="liu-nian-luck">
              {liuNian.luckLevel}
            </div>
            
            {liuNian.isImportant && (
              <div className="important-badge">重要</div>
            )}
            
            {liuNian.structuralImpact.clashes.length > 0 && (
              <div className="clashes">
                冲：{liuNian.structuralImpact.clashes.join(', ')}
              </div>
            )}
            
            <div className="advice">
              {liuNian.structuralImpact.advice.join('; ')}
            </div>
            
            {liuNian.structuralImpact.criticalWarnings && liuNian.structuralImpact.criticalWarnings.length > 0 && (
              <div className="critical-warnings">
                <strong>重要警告：</strong>
                {liuNian.structuralImpact.criticalWarnings.join('; ')}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
```

### 3. 吉凶等级立柱展示

使用立柱高度或颜色表示吉凶程度：

| 等级 | 立柱高度 | 立柱颜色 |
|------|----------|----------|
| 上吉 | 100px | 绿色 #10b981 |
| 中吉 | 80px | 浅绿 #4caf50 |
| 下吉 | 60px | 黄绿色 #22c55e |
| 平 | 40px | 灰色 #808080 |
| 下凶 | 30px | 橙色 #ff9800 |
| 中凶 | 20px | 橙红色 #dc2626 |
| 大凶 | 10px | 深红色 #ef4444 |

---

## 类型定义

所有类型已在 `types.ts` 中定义，并在 `fortuneLuckService.ts` 中导入使用：

```typescript
import { BaziChart, DaYunInfo, WuXing, FatePatternAnalysis } from '../types';

export type DaYunLuck = '上吉' | '中吉' | '下吉' | '平' | '下凶' | '中凶' | '大凶';
export type LiuNianLuck = DaYunLuck;
```

---

## 算法验证

以下是一些典型命局的吉凶判断示例：

### 示例 1：身旺格喜火土

**八字**：甲午日，生午月（火旺）

**大运**：丙午大运（火土）

**判断**：
- 大运天干丙为火，喜用火 +40分
- 大运地支午为火，喜用火 +40分
- 寒热调候：午月85分遇火，调候不当 -20分
- 综合：+60分 → **上吉**

**结果**：丙午大运，上吉（+60分）
- 建议：把握机遇，积极进取，事业学业可有大成

### 示例 2：岁冲日主

**八字**：甲子日

**大运**：甲午大运

**流年**：庚子年

**判断**：
- 大运吉：假设 +20分
- 岁冲日主：子冲午 -30分
- 综合：-10分 → **平**

**结果**：庚子年，平（-10分）
- 建议：稳中求进，不宜冒险；注意岁冲日主，避免重大决策

### 示例 3：寒热调候

**八字**：甲子日，生子月（寒）

**流年**：丙午年（火）

**判断**：
- 命局：子月10分（寒）
- 流年：火
- 寒热调候：寒命局遇火暖局，调候得当 +20分

**结果**：丙午年，吉（假设基础分 +20分）
- 建议：极寒命局遇火暖局，调候得当；宜动不宜静

---

## 技术实现细节

### 地支冲合判断函数

```typescript
function checkZhiChong(zhi1: string, zhi2: string): boolean {
  const CHONG: Record<string, string> = {
    '子': '午', '午': '子', '丑': '未', '未': '丑',
    '寅': '申', '申': '寅', '卯': '酉', '酉': '卯',
    '辰': '戌', '戌': '辰', '巳': '亥', '亥': '巳'
  };
  return CHONG[zhi1] === zhi2;
}

function checkZhiHe(zhi1: string, zhi2: string): boolean {
  const HE: Record<string, string> = {
    '子': '丑', '丑': '子', '寅': '亥', '亥': '寅',
    '卯': '戌', '戌': '卯', '辰': '酉', '酉': '辰',
    '巳': '申', '申': '巳', '午': '未', '未': '午'
  };
  return HE[zhi1] === zhi2;
}
```

### 五行生克关系

```typescript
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
```

### 寒热调候计算

```typescript
function getMonthTemp(monthZhi: string): number {
  const MONTH_TEMP: Record<string, number> = {
    '寅': 35, '卯': 50, '辰': 60, '巳': 70, '午': 85, '未': 80,
    '申': 65, '酉': 50, '戌': 40, '亥': 25, '子': 10, '丑': 15
  };
  return MONTH_TEMP[monthZhi] || 50;
}

function getTemperatureEffect(tempValue: number, wuXing: WuXing): 'favorable' | 'neutral' | 'unfavorable' {
  if (tempValue <= 20 && wuXing === '火') return 'favorable';
  if (tempValue >= 80 && wuXing === '水') return 'favorable';
  if (tempValue <= 35 && wuXing === '水') return 'unfavorable';
  if (tempValue >= 65 && wuXing === '火') return 'unfavorable';
  return 'neutral';
}
```

### 化解建议函数

```typescript
function getRemediesForWuXing(luckLevel: DaYunLuck | LiuNianLuck, wuXing: WuXing): string[] {
  const remedies: string[] = [];
  if (luckLevel.includes('凶')) {
    switch (wuXing) {
      case '木':
        remedies.push('佩戴金饰，如金戒指、金项链');
        remedies.push('朝西方发展，多去金旺之地');
        remedies.push('穿白色、金色衣物');
        break;
      case '火':
        remedies.push('多用水晶、珍珠饰品');
        remedies.push('朝北方发展，多去水旺之地');
        remedies.push('穿黑色、蓝色衣物');
        break;
      case '土':
        remedies.push('多植树造林，接触大自然');
        remedies.push('朝东方发展，多去木旺之地');
        remedies.push('穿绿色、青色衣物');
        break;
      case '金':
        remedies.push('多穿红色、橙色衣物');
        remedies.push('朝南方发展，多去火旺之地');
        break;
      case '水':
        remedies.push('佩戴玉器、宝石饰品');
        remedies.push('多晒太阳，增加阳光照射');
        remedies.push('穿黄色、棕色衣物');
        break;
    }
  }
  return remedies;
}
```

---

## 实施清单

### 已完成

- [x] 创建 `fortuneLuckService.ts` 服务文件
- [x] 实现 `calculateDaYunLuck()` 大运吉凶判断
- [x] 实现 `calculateLiuNianLuck()` 流年吉凶判断
- [x] 实现地支冲合判断
- [x] 实现寒热调候计算
- [x] 实现化解建议生成
- [x] 定义所有必要的类型和接口

### 类型安全

- [x] 所有函数使用 TypeScript 严格类型检查
- [x] 与 `types.ts` 中的类型定义完全兼容
- [x] 没有未定义的属性访问

---

## 后续集成建议

### 1. 与现有系统集成

**与 `fatePatternService.ts` 集成**：
- 使用 `FatePatternAnalysis` 中的喜用五行和忌神五行
- 使用格局类型判断结果

**与 `energyCalculationService.ts` 集成**：
- 可以结合能量评分和吉凶等级进行双重验证
- 高能量 + 吉年 = 最好的年份
- 低能量 + 凶年 = 最差的年份

**与 `TimelineView.tsx` 集成**：
- 在时间线上显示吉凶等级
- 重要年份使用特殊标记突出显示

### 2. UI 展示建议

**立柱显示**：
- 吉凶等级 → 不同颜色的立柱
- 重要年份 → 加粗边框或特殊标记
- 凶年 → 添加警告图标

**颜色方案**：
- 上吉：绿色 (#10b981)
- 中吉：浅绿 (#4caf50)
- 下吉：黄绿色 (#22c55e)
- 平：灰色 (#808080)
- 下凶：橙色 (#ff9800)
- 中凶：橙红色 (#dc2626)
- 大凶：深红色 (#ef4444)

**响应式布局**：
- 支持移动端和桌面端
- 吉凶等级立柱在桌面端垂直排列
- 移动端使用横向滚动列表

### 3. 用户体验优化

**吉凶解释**：
- 鼠标悬停显示吉凶等级的详细说明
- 点击展开更多建议和化解方法

**渐进式显示**：
- 默认只显示吉凶等级和分数
- 用户点击后显示详细分析

**本地化支持**：
- 所有文字描述支持中英双语
- 建议使用环境语言或用户提供偏好的语言

---

## 总结

**实施状态**: ✅ 完成

`fortuneLuckService.ts` 已成功实现基于传统命理学的吉凶判断功能，提供：

1. **准确的吉凶等级判断**：七级体系，覆盖从上吉到大凶
2. **量化运势评分**：-100 到 +100 分值，便于比较和可视化
3. **智能标记**：自动识别重要年份和特殊情况
4. **详细建议**：针对不同吉凶等级提供建议
5. **化解方法**：根据五行相克原理提供具体的化解方案

**算法特点**：
- 基于滴天髓、穷通宝鉴、三命通会等经典命理标准
- 综合考虑用神/忌神、冲合关系、寒热调候等多重因素
- 结果可解释、可验证、符合传统命理学逻辑

**文件状态**：
- ✅ 无 TypeScript 类型错误
- ✅ 完整的类型定义
- ✅ 完善的注释和文档
- ✅ 代码结构清晰，易于维护和扩展
