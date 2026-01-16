/**
 * 能量对比分析服务
 * 使用AI分析用户感知与命理结构的差异
 */

import { UserProfile, BaziChart, DaYunInfo, EnergyNode, DestinyEnergyPoint, EnergyComparisonAnalysis, LifeEvent } from '../types';
import { interpretDivinationWithAI, AIModelFactory } from './aiModelService';

/**
 * 分析能量对比
 * 对比用户感知曲线与命理能量曲线
 */
export const analyzeEnergyComparison = async (
  user: UserProfile,
  bazi: BaziChart,
  daYunList: DaYunInfo[],
  energyNodes: EnergyNode[],
  destinyEnergyCurve: DestinyEnergyPoint[]
): Promise<EnergyComparisonAnalysis | null> => {
  try {
    // 准备数据
    const perceivedData = energyNodes.map(node => ({
      year: node.year,
      energy: node.energyScore,
      event: node.title
    }));

    const destinyData = destinyEnergyCurve.map(point => ({
      year: point.year,
      energy: point.totalEnergy,
      base: point.baseEnergy,
      dayun: point.daYunInfluence,
      liuNian: point.liuNianFactor,
      dayunGanZhi: point.daYunGanZhi,
      liuNianGanZhi: point.liuNianGanZhi
    }));

    // 找出重叠年份
    const overlappingYears = perceivedData
      .map(p => p.year)
      .filter(year => destinyData.some(d => d.year === year));

    if (overlappingYears.length === 0) {
      return null;
    }

    // 计算偏差
    const deviations: Array<{
      year: number;
      perceived: number;
      destiny: number;
      deviation: number;
      type: 'over' | 'under' | 'aligned';
    }> = [];

    overlappingYears.forEach(year => {
      const perceived = perceivedData.find(p => p.year === year)!;
      const destiny = destinyData.find(d => d.year === year)!;
      const deviation = perceived.energy - destiny.energy;

      if (Math.abs(deviation) > 15) {
        deviations.push({
          year,
          perceived: perceived.energy,
          destiny: destiny.energy,
          deviation,
          type: deviation > 0 ? 'over' : 'under'
        });
      }
    });

    // 获取AI服务实例（使用安全配置管理器）
    const { secureConfig } = await import('../utils/secureConfig');
    const provider = secureConfig.getCurrentProvider();
    const apiKey = secureConfig.getAPIKey(provider);
    const model = secureConfig.getModelName(provider);

    const aiService = AIModelFactory.getInstance({
      provider,
      apiKey,
      model,
      capabilities: {
        maxTokens: 4000,
        supportJsonMode: true,
        supportSystemInstruction: false,
        supportThinkingMode: false
      }
    });

    // 构建分析提示词
    const prompt = buildAnalysisPrompt(
      user,
      bazi,
      perceivedData,
      destinyData,
      deviations
    );

    // 调用AI分析
    const responseJson = await aiService.generate(prompt);
    const result = JSON.parse(responseJson);

    return {
      overallConsistency: result.overallConsistency || 50,
      avgDeviation: result.avgDeviation || 0,
      deviations: result.deviations || [],
      pattern: result.pattern || '',
      recommendations: result.recommendations || [],
      destinyInsights: result.destinyInsights || ''
    };
  } catch (e) {
    console.error('Analyze energy comparison error', e);
    return null;
  }
};

/**
 * 构建分析提示词
 */
const buildAnalysisPrompt = (
  user: UserProfile,
  bazi: BaziChart,
  perceivedData: any[],
  destinyData: any[],
  deviations: any[]
): string => {
  return `你是一位精通命理与心理学的能量分析师。请分析用户的两条能量曲线：

【用户信息】
姓名：${user.name}
生辰：${user.birthDate} ${user.birthTime}
日主：${bazi.dayMaster}（${bazi.dayMasterElement}命）
命局元素：${JSON.stringify(bazi.elements)}
五行状态：${bazi.elementStrength}

【用户感知能量曲线】（主观体验）
${perceivedData.map(d => `${d.year}年: ${d.energy}分 - ${d.event}`).join('\n')}

【命理能量曲线】（客观结构）
${destinyData.map(d => `${d.year}年: ${d.energy}分 (基础${d.base} + 大运${d.dayun > 0 ? '+' : ''}${d.dayun} + 流年${d.liuNian > 0 ? '+' : ''}${d.liuNian}) - ${d.dayunGanZhi}运 ${d.liuNianGanZhi}年`).join('\n')}

【显著偏差时期】
${deviations.map(d => `${d.year}年: 用户感知${d.perceived}分 vs 命理${d.destiny}分，偏差${d.deviation > 0 ? '+' : ''}${d.deviation}分 (${d.type === 'over' ? '感知高于命理' : '感知低于命理'})`).join('\n')}

【分析维度】
1. 【一致性】：整体来看，用户的感知与命理结构一致性如何？（0-100分）
2. 【平均偏差】：计算感知与命理的平均偏差值
3. 【显著偏差时期】：找出偏差超过15分的时期，分析原因
4. 【整体模式】：用户能量波动呈现什么模式？与命理暗示的关系？
5. 【调整建议】：基于命理结构，给用户3-5条能量调整建议
6. 【命理启示】：这种差异说明了什么命理层面的真理？

请以JSON格式输出：
{
  "overallConsistency": 0-100的数字,
  "avgDeviation": 数字,
  "deviations": [
    {
      "period": "2018-2020",
      "type": "over_perceived" | "under_perceived" | "aligned",
      "magnitude": 数字,
      "insight": "详细洞察"
    }
  ],
  "pattern": "整体模式描述",
  "recommendations": ["建议1", "建议2", "建议3"],
  "destinyInsights": "命理结构启示"
}`;
};

/**
 * 分析大运十年
 * 使用统一的AI服务分析流年运程
 */
export const analyzeTimelineDecade = async (
  user: UserProfile,
  daYun: DaYunInfo,
  events: LifeEvent[],
  bazi: any
): Promise<string> => {
  try {
    // 获取AI服务实例（使用安全配置管理器）
    const { secureConfig } = await import('../utils/secureConfig');
    const provider = secureConfig.getCurrentProvider();
    const apiKey = secureConfig.getAPIKey(provider);
    const model = secureConfig.getModelName(provider);

    const aiService = AIModelFactory.getInstance({
      provider,
      apiKey,
      model,
      capabilities: {
        maxTokens: 4000,
        supportJsonMode: true,
        supportSystemInstruction: false,
        supportThinkingMode: false
      }
    });

    // Helper to determine social life stage based on age
    const getLifeStageContext = (startAge: number, endAge: number): string => {
      const avg = (startAge + endAge) / 2;
      if (avg < 6) return "童蒙养正期 (学前)";
      if (avg < 12) return "启智少年期 (小学)";
      if (avg < 18) return "青春叛逆与求学期 (中学)";
      if (avg < 23) return "象牙塔与初涉世期 (大学/实习)";
      if (avg < 30) return "立身破局期 (职场探索/婚恋)";
      if (avg < 40) return "中流砥柱期 (事业爬坡/家庭责任)";
      if (avg < 50) return "知命沉淀期 (管理/转型/二度出发)";
      if (avg < 60) return "圆融传承期 (巅峰/退休准备)";
      return "归真颐养期 (晚年)";
    };

    const birthYear = user.birthDate ? new Date(user.birthDate).getFullYear() : new Date().getFullYear();
    const startAge = daYun.startYear - birthYear;
    const endAge = daYun.endYear - birthYear;
    const lifeStage = getLifeStageContext(startAge, endAge);

    const eventList = events.map(e => `[${e.year}年 | ${startAge + e.year - daYun.startYear}岁] ${e.title}: ${e.description} (影响: ${e.impact})`).join("\n");
    const hasEvents = events.length > 0;

    const prompt = `
你是一位能够洞察命运因果的"流年传记作家"和"五行能量分析师"。你的核心任务是**连接**：连接大运的抽象五行能量与用户真实发生的具体人生事件。

【核心档案】：
- 命主: ${user.name}
- 本命日元 (Core Self): ${bazi.dayColumn} (代表自己)

【时空背景】：
- 大运周期: ${daYun.ganZhi} (${daYun.startYear}-${daYun.endYear})
- 年龄阶段: ${startAge}-${endAge}岁 (${lifeStage})
- 能量关系: ${daYun.relationLabel} (${daYun.ganWuXing}${daYun.zhiWuXing})
- 意象描述: ${daYun.relationDesc}

【用户真实印记】：
${eventList || "用户暂未记录具体事件。"}

【深度分析指令】：
${hasEvents 
  ? `用户提供了上述真实发生的事件。请不要泛泛而谈！你必须**强行**分析这些事件为什么会发生在这个大运里？
     - 用五行生克解释因果。例如：如果大运是七杀（克身），用户记录了"离职"或"生病"，请指出这是金克木（或水克火等）的具体显化。
     - 用大运意象解释心境。例如：大运是食伤（泄秀），用户记录了"创作"或"创业"，请指出这是能量寻找出口的必然。
     - 将"社会情境"与"真实事件"结合。` 
  : `用户未提供具体事件。请基于【${lifeStage}】的普适规律与【${daYun.ganZhi}】的能量场，进行精准的预判与建议。`
}

请生成 JSON 响应：

1. **summary**: (string) 30字以内的核心判词。${hasEvents ? '必须结合用户真实发生的大事进行总结。' : '基于大运能量的预测。'}
2. **socialContext**: (string) 红尘羁绊分析 (120字)。${hasEvents ? '直接点评用户发生的这些事，指出它们背后的社会学意义（如：这是职场突围的代价，还是家庭责任的回归？）。' : '基于年龄段预测可能面临的社会压力。'}
3. **energyField**: (string) 五行能量分析 (100字)。${hasEvents ? '解释大运五行是如何"促成"或"阻碍"上述事件发生的？是相生之喜，还是相克之痛？' : '分析大运五行对日主的生克关系。'}
4. **consciousness**: (string) 灵性觉知 (80字)。${hasEvents ? '这些经历（无论好坏）是为了教会命主什么？' : '这十年灵魂渴望学习什么课题？'}
`;

    const responseJson = await aiService.generate(prompt);
    return responseJson;
  } catch (e) {
    console.error('Analyze timeline decade error', e);
    throw e;
  }
};
