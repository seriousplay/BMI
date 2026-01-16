import React, { useState, useEffect } from 'react';
import { Settings, Zap, Brain, ChevronRight, Check, AlertCircle } from 'lucide-react';
import { AIProvider, AIProviderConfig } from '../types';
import { AIModelFactory } from '../services/aiModelService';
import { useModal } from '../contexts/ModalContext';

const PROVIDER_INFO = {
  tongyi: {
    name: '通义千问',
    provider: 'tongyi',
    company: '阿里云',
    description: '中文理解能力强，适合复杂场景分析',
    icon: <Zap size={24} />,
    features: ['中文理解优化', '快速响应', '成本较低'],
    color: 'from-orange-500 to-red-500'
  },
  zhipu: {
    name: '智谱AI',
    provider: 'zhipu',
    company: '智谱AI',
    description: '深度推理能力强，适合精准分析',
    icon: <Brain size={24} />,
    features: ['深度推理', '逻辑严谨', '稳定性高'],
    color: 'from-blue-500 to-cyan-500'
  },
  deepseek: {
    name: 'DeepSeek',
    provider: 'deepseek',
    company: '深度求索',
    description: '高性能推理模型，中文理解优秀',
    icon: <Brain size={24} />,
    features: ['推理能力强', '中文优秀', '成本超低'],
    color: 'from-emerald-500 to-teal-500'
  },
  gemini: {
    name: 'Google Gemini',
    provider: 'gemini',
    company: 'Google',
    description: '多模态能力强，支持复杂推理',
    icon: <Brain size={24} />,
    features: ['多模态支持', '全球领先', '推理优秀'],
    color: 'from-violet-500 to-purple-500'
  },
  wenxin: {
    name: '文心一言',
    provider: 'wenxin',
    company: '百度',
    description: '中文生成能力强，适合文学表达',
    icon: <Settings size={24} />,
    features: ['即将推出', '敬请期待', '中文生成'],
    color: 'from-purple-500 to-pink-500'
  }
};

interface AIConfigViewProps {
  onClose?: () => void;
  onSave?: (provider: AIProvider) => void;
}

const AIConfigView: React.FC<AIConfigViewProps> = ({ onClose, onSave }) => {
  const [selectedProvider, setSelectedProvider] = useState<AIProvider>('tongyi');
  const [testingProvider, setTestingProvider] = useState<AIProvider | null>(null);
  const [testResult, setTestResult] = useState<{ success: boolean; message: string } | null>(null);
  const [hasApiKeys, setHasApiKeys] = useState<{ tongyi: boolean; zhipu: boolean; deepseek: boolean; gemini: boolean }>({ tongyi: false, zhipu: false, deepseek: false, gemini: false });
  const { alert } = useModal();

  useEffect(() => {
    // 从环境变量或本地存储读取当前配置
    const savedProvider = localStorage.getItem('ai_provider') as AIProvider;
    if (savedProvider) {
      setSelectedProvider(savedProvider);
    }

    // 检查API密钥是否存在
    const tongyiKey = import.meta.env.VITE_TONGYI_API_KEY || localStorage.getItem('tongyi_api_key');
    const zhipuKey = import.meta.env.VITE_ZHIPU_API_KEY || localStorage.getItem('zhipu_api_key');
    const deepseekKey = import.meta.env.VITE_DEEPSEEK_API_KEY || localStorage.getItem('deepseek_api_key');
    const geminiKey = import.meta.env.VITE_GEMINI_API_KEY || localStorage.getItem('gemini_api_key');
    setHasApiKeys({
      tongyi: !!tongyiKey && tongyiKey !== 'your_tongyi_api_key_here',
      zhipu: !!zhipuKey && zhipuKey !== 'your_zhipu_api_key_here',
      deepseek: !!deepseekKey && deepseekKey !== 'your_deepseek_api_key_here',
      gemini: !!geminiKey && geminiKey !== 'your_gemini_api_key_here'
    });
  }, []);

  const handleProviderChange = (provider: AIProvider) => {
    setSelectedProvider(provider);
    setTestResult(null);
  };

  const handleSave = () => {
    localStorage.setItem('ai_provider', selectedProvider);
    
    // 重置AI服务实例
    AIModelFactory.resetInstance();
    
    // 更新环境变量（通过vite.config的define）
    // 注意：这需要重新加载页面才能生效
    // 更好的方式是使用动态配置
    
    if (onSave) {
      onSave(selectedProvider);
    }
    
    alert(`已切换到${PROVIDER_INFO[selectedProvider].name}`, { 
      type: 'success',
      title: '配置已保存'
    });
    
    if (onClose) {
      onClose();
    }
  };

  const handleTestConnection = async () => {
    setTestingProvider(selectedProvider);
    setTestResult(null);

    try {
      let apiKey: string;
      let model: string;

      if (selectedProvider === 'tongyi') {
        apiKey = import.meta.env.VITE_TONGYI_API_KEY || localStorage.getItem('tongyi_api_key') || '';
        model = 'qwen-turbo';
      } else if (selectedProvider === 'zhipu') {
        apiKey = import.meta.env.VITE_ZHIPU_API_KEY || localStorage.getItem('zhipu_api_key') || '';
        model = 'glm-4';
      } else if (selectedProvider === 'gemini') {
        apiKey = import.meta.env.VITE_GEMINI_API_KEY || localStorage.getItem('gemini_api_key') || '';
        model = 'gemini-2.0-flash';
      } else {
        apiKey = import.meta.env.VITE_DEEPSEEK_API_KEY || localStorage.getItem('deepseek_api_key') || '';
        model = 'deepseek-chat';
      }

      if (!apiKey || apiKey.includes('your_') || apiKey === '') {
        throw new Error('请先配置API密钥');
      }

      const config: AIProviderConfig = {
        provider: selectedProvider,
        apiKey: apiKey,
        model: model,
        capabilities: {
          maxTokens: 4000,
          supportJsonMode: true,
          supportSystemInstruction: false,
          supportThinkingMode: false
        }
      };

      const service = AIModelFactory.createProvider(config);
      
      // 测试简单调用
      await service.generate('请用一句话介绍你自己', { maxTokens: 50 });
      
      setTestResult({
        success: true,
        message: '连接成功！AI服务正常工作'
      });
    } catch (error: any) {
      setTestResult({
        success: false,
        message: error.message || '连接失败，请检查API密钥'
      });
    } finally {
      setTestingProvider(null);
    }
  };

  return (
    <div className="max-w-2xl mx-auto p-8 animate-fade-in">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h2 className="text-3xl font-serif font-black text-ink-900 tracking-widest flex items-center gap-3">
            <Settings size={32} className="text-seal-red" />
            AI 模型配置
          </h2>
          <p className="text-sm text-ink-800/40 font-serif tracking-widest mt-2">
            选择您偏好的AI服务提供商
          </p>
        </div>
        {onClose && (
          <button 
            onClick={onClose}
            className="text-ink-800/40 hover:text-seal-red transition-colors"
          >
            <ChevronRight size={24} />
          </button>
        )}
      </div>

      <div className="space-y-6">
        {(Object.entries(PROVIDER_INFO) as [AIProvider, typeof PROVIDER_INFO.tongyi][]).map(([key, info]) => {
          const isSelected = selectedProvider === key;
          const isAvailable = key === 'wenxin' ? false : hasApiKeys[key];
          
          return (
            <div
              key={key}
              onClick={() => key !== 'wenxin' && handleProviderChange(key)}
              className={`
                relative p-6 rounded-sm border-2 transition-all cursor-pointer
                ${isSelected 
                  ? 'border-seal-red bg-seal-red/5 shadow-lg' 
                  : 'border-ink-800/10 hover:border-mystic-gold hover:bg-white/50'
                }
                ${key === 'wenxin' ? 'opacity-50 cursor-not-allowed' : ''}
              `}
            >
              {isSelected && (
                <div className={`absolute top-0 right-0 bg-gradient-to-bl ${info.color} text-white px-4 py-1 rounded-bl-lg text-xs font-bold font-display tracking-widest`}>
                  已选择
                </div>
              )}

              <div className="flex items-start gap-6">
                <div className={`
                  p-4 rounded-full bg-gradient-to-br ${info.color}
                  ${isSelected ? '' : 'grayscale opacity-70'}
                `}>
                  <div className="text-white">
                    {info.icon}
                  </div>
                </div>

                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h3 className="text-xl font-serif font-bold text-ink-900">
                      {info.name}
                    </h3>
                    <span className="text-xs text-ink-800/40 bg-paper-200 px-2 py-1 rounded-full">
                      {info.company}
                    </span>
                  </div>
                  
                  <p className="text-sm text-ink-800/60 font-serif leading-relaxed mb-4">
                    {info.description}
                  </p>

                  <div className="flex flex-wrap gap-2">
                    {info.features.map((feature, idx) => (
                      <span 
                        key={idx}
                        className="text-xs text-ink-800/60 bg-ink-900/5 px-3 py-1 rounded-full font-serif"
                      >
                        {feature}
                      </span>
                    ))}
                  </div>
                </div>

                {isAvailable && isSelected && (
                  <div className="flex items-center justify-center">
                    <Check size={24} className="text-seal-red" />
                  </div>
                )}
              </div>

              {!isAvailable && key !== 'wenxin' && (
                <div className="absolute bottom-4 left-4 right-4 bg-yellow-50 border border-yellow-200 text-yellow-800 px-3 py-2 rounded-sm text-sm flex items-center gap-2">
                  <AlertCircle size={16} />
                  请先配置API密钥
                </div>
              )}
            </div>
          );
        })}
      </div>

      <div className="mt-8 p-6 bg-ink-900/5 border border-ink-900/10 rounded-sm">
        <h4 className="font-serif font-bold text-ink-900 mb-4 flex items-center gap-2">
          <Settings size={18} />
          配置说明
        </h4>
        <div className="space-y-3 text-sm text-ink-800/70 font-serif">
          <p>
            1. 在项目根目录的 <code className="bg-paper-200 px-2 py-1 rounded">.env.local</code> 文件中配置API密钥
          </p>
          <p>
            2. 或者在浏览器开发者工具的控制台中设置：<br />
            <code className="bg-paper-200 px-2 py-1 rounded text-xs">localStorage.setItem('tongyi_api_key', 'your_key')</code>
          </p>
          <p className="text-seal-red/80">
            3. 配置后点击下方"测试连接"按钮验证
          </p>
        </div>
      </div>

      <div className="mt-8 flex gap-4">
        <button
          onClick={handleTestConnection}
          disabled={testingProvider !== null}
          className={`
            flex-1 py-4 px-6 border-2 border-ink-900/10 font-serif font-bold tracking-widest
            hover:border-mystic-gold transition-all
            disabled:opacity-50 disabled:cursor-not-allowed
          `}
        >
          {testingProvider ? (
            <span className="flex items-center justify-center gap-2">
              <div className="w-4 h-4 border-2 border-seal-red border-t-transparent rounded-full animate-spin" />
              测试连接中...
            </span>
          ) : (
            '测试连接'
          )}
        </button>

        {testResult && (
          <div className={`
            flex-1 py-4 px-6 rounded-sm flex items-center justify-center gap-2 font-serif
            ${testResult.success 
              ? 'bg-jade-green/10 border border-jade-green text-jade-green' 
              : 'bg-seal-red/10 border border-seal-red text-seal-red'
            }
          `}>
            {testResult.success ? <Check size={20} /> : <AlertCircle size={20} />}
            {testResult.message}
          </div>
        )}

        <button
          onClick={handleSave}
          disabled={!hasApiKeys[selectedProvider] || testingProvider !== null}
          className={`
            flex-1 py-4 px-6 bg-seal-red text-paper-100 font-serif font-black tracking-widest
            hover:bg-seal-red-light transition-all shadow-lg
            disabled:opacity-50 disabled:cursor-not-allowed disabled:shadow-none
          `}
        >
          保存配置
        </button>
      </div>

      <div className="mt-8 text-center text-xs text-ink-800/40 font-serif">
        <p>切换AI模型后，系统将重新初始化AI服务。</p>
        <p>所有历史数据和用户设置保持不变。</p>
      </div>
    </div>
  );
};

export default AIConfigView;
