// ==========================================
// 核心类型定义
// ==========================================

export type AppStep = 'onboarding' | 'input-profile' | 'select-scenario' | 'input-question' | 'meditation' | 'divination' | 'result';
export type AppView = 'divination' | 'journal' | 'timeline' | 'profile' | 'spiritual' | 'followup';

export type ScenarioType = 'career' | 'wealth' | 'relationship' | 'health' | 'general';

export type LineValue = 6 | 7 | 8 | 9;

export const LineValue = {
  OldYin: 6,
  YoungYang: 7,
  YoungYin: 8,
  OldYang: 9,
} as const;

export type AIProvider = 'tongyi' | 'zhipu' | 'deepseek' | 'wenxin' | 'gemini';

export interface AIProviderConfig {
  provider: AIProvider;
  apiKey: string;
  model: string;
  capabilities: {
    maxTokens: number;
    supportJsonMode: boolean;
    supportSystemInstruction: boolean;
    supportThinkingMode: boolean;
  };
}

export interface GenerateOptions {
  temperature?: number;
  maxTokens?: number;
  topP?: number;
  topK?: number;
  responseFormat?: JSONSchema | string;
}

export interface JSONSchema<T = any> {
  type: string;
  properties: Record<string, any>;
  required?: string[];
}

export interface DivinationAIResponse {
  markdownAnalysis: string;
  summary: string;
  missionInsight: MissionInsight;
  elementAnalysis?: {
    [key: string]: {
      count: number;
      strength: string;
      description: string;
    };
  };
}

export interface TimelineAIResponse {
  summary: string;
  socialContext: string;
  energyField: string;
  consciousness: string;
}

export interface MissionInsight {
  alignmentScore: number;
  mission: string;
  reasoning: string;
}

export interface DivinationState {
  scenario: ScenarioType;
  question: string;
  lines: number[];
  isComplete: boolean;
  interpretation: string | null;
  missionInsight: { alignmentScore: number; mission: string } | null;
  isLoading: boolean;
  baziJson: BaziChart | null;
  error: string | null;
  historicalRef: { hexagramName: string; hexagramNumber: number } | null;
  recordId?: string;
}

export interface UserProfile {
  name: string;
  birthDate: string;
  birthTime: string;
  gender: 'male' | 'female';
  locationName: string;
  longitude: number;
  latitude: number;
  timezoneOffset: number;
}

export interface BaziChart {
  year: { gan: string; zhi: string; wuXing: string };
  month: { gan: string; zhi: string; wuXing: string };
  day: { gan: string; zhi: string; wuXing: string };
  hour: { gan: string; zhi: string; wuXing: string };
  dayMaster: string;
  dayMasterElement: string;
  elements: {
    [key: string]: number;
  };
  elementStrength: string;
  shenSha: string[];
  usefulGods: string[];
  yearColumn?: string;
  monthColumn?: string;
  dayColumn?: string;
  timeColumn?: string;
}

export interface DivinationRecord {
  id: string;
  timestamp: number;
  dateStr: string;
  question: string;
  scenario: ScenarioType;
  hexagramName: string;
  lines: number[];
  interpretationSummary: string;
  fullInterpretation: string;
  alignmentScore?: number;
  userNote?: string;
  pdfUrl?: string;
}

export interface DecisionFollowUp {
  id: string;
  divinationId: string;
  userId: string;
  reminderDates?: {
    day7: number;
    day30: number;
    quarter: number;
  };
  actualOutcome?: 'positive' | 'negative' | 'pending';
  outcomeDate?: number;
  userReflection?: {
    rating: number;
    helpfulAspects: string[];
    unhelpfulAspects: string[];
    personalNotes: string;
  };
  aiEvaluation?: any;
  relatedAlert?: any;
  createdAt: number;
}

export interface SpiritualProfile {
  id: string;
  userId: string;
  decisionPatterns: {
    totalDecisions: number;
    riskTolerance: number;
    decisionSpeed: 'impulsive' | 'cautious' | 'deliberate';
    decisionHistory: Array<{
      date: number;
      scenario: ScenarioType;
      actionTaken: string;
      outcome: 'positive' | 'negative' | 'pending';
    }>;
    successRate: number;
  };
  destinyCycles: {
    currentPhase: 'accumulation' | 'breakthrough' | 'stabilization' | 'transformation';
    phaseStartDate: number;
    phaseProgress: number;
    keyLessons: string[];
    nextPhaseTransition: number;
  };
  aiPersonality: {
    responseStyle: 'traditional' | 'modern' | 'hybrid';
    detailLevel: number;
    actionOrientation: 'balanced' | 'cautious' | 'aggressive';
    preferredMetaphors: string[];
    languageStyle: string;
  };
  lastUpdated: number;
  learningScore: number;
}

export interface DaYunInfo {
  startYear: number;
  endYear: number;
  ganZhi: string;
  ganWuXing: string;
  zhiWuXing: string;
  relationLabel: string;
  relationDesc?: string;
}

export interface DecadeAnalysisRecord {
  startYear: number;
  summary: string;
  socialContext: string;
  energyField: string;
  consciousness: string;
}

export interface LifeEvent {
  id: string;
  year: number;
  title: string;
  description: string;
  impact: string;
  type: 'peak' | 'valley' | 'milestone';
  category: ScenarioType;
  energyScore?: number;
  createdAt?: number;
  updatedAt?: number;
}

export interface SmartAlert {
  id: string;
  userId: string;
  type: 'da_yun' | 'energy_mismatch' | 'remedy' | 'opportunity';
  title: string;
  description: string;
  severity: 'low' | 'medium' | 'high';
  relatedYear?: number;
  createdAt: number;
  isRead: boolean;
  actionUrl?: string;
}

export interface HistoricalRef {
  hexagramName: string;
  hexagramNumber: number;
  transformedName?: string;
}

export interface EnergyNode {
  id: string;
  year: number;
  age: number;
  title: string;
  description: string;
  energyScore: number;
  category: ScenarioType;
  createdAt: number;
  updatedAt: number;
}

export interface DestinyEnergyPoint {
  year: number;
  age: number;
  baseEnergy: number;
  daYunInfluence: number;
  liuNianFactor: number;
  totalEnergy: number;
  daYunGanZhi: string;
  liuNianGanZhi: string;
  breakPoints?: EnergyBreakPoint[];
  temperature?: number;
  medicine?: string[];
}

export interface EnergyBreakPoint {
  year: number;
  type: '冲' | '合' | '化' | '刑' | '害' | '破';
  severity: 'high' | 'medium' | 'low';
  description: string;
  elements: string[];
  impact: number;
}

export interface EnergyComparisonAnalysis {
  overallConsistency: number;
  avgDeviation: number;
  deviations: Array<{
    period: string;
    type: 'over_perceived' | 'under_perceived' | 'aligned';
    magnitude: number;
    insight: string;
  }>;
  pattern: string;
  recommendations: string[];
  destinyInsights: string;
}

export interface TemperatureAnalysis {
  value: number;
  label: string;
  season: string;
  description: string;
}

export interface MedicineAnalysis {
  medicine: WuXing[];
  type: 'primary' | 'secondary' | 'both';
  description: string;
}

export interface LifecycleSeason {
  season: string;
  phase: string;
  characteristics: string[];
  recommendations: string[];
}

export type WuXing = '木' | '火' | '土' | '金' | '水';

export interface WuXingRelation {
  source: WuXing;
  target: WuXing;
  type: '生' | '克' | '被生' | '被克' | '同' | '冲' | '合';
  strength: number;
}

export type FatePatternType = 
  | 'strong_body'
  | 'weak_body'
  | 'shang_guan'
  | 'cai_wang'
  | 'sha_zhong'
  | 'yin_zhong'
  | 'cong_ge'
  | 'zhuan_ge'
  | 'sui_ge'
  | 'zheng_yuan'
  | 'fan_ge';

export interface FatePatternAnalysis {
  pattern: FatePatternType;
  strengthScore: number;
  favorableWuXings: WuXing[];
  unfavorableWuXings: WuXing[];
  description: string;
  recommendations: string[];
  specialCharacteristics: string[];
}

/**
 * 命盘详细分析结果
 */
export interface FortuneAnalysisResult {
  userProfile: UserProfile;
  bazi: Partial<BaziChart>;
  fatePattern: {
    pattern: string;
    patternType: '强局' | '弱局' | '从局';
    description: string;
    strengthScore: number;
    favorableWuXings: string[];
    unfavorableWuXings: string[];
    recommendations: string[];
  };
  daYunList: DaYunInfo[];
  energyCurve: DestinyEnergyPoint[];
  keyInsights: {
    lifeOverview: string;
    bestPeriods: Array<{ age: number; year: number; daYun: string; energy: number }>;
    challengingPeriods: Array<{ age: number; year: number; daYun: string; energy: number }>;
    overallTrend: string;
  };
}
