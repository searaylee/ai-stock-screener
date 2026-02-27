import React, { useState } from 'react';
import type { ScreenerRequest } from '@/types/screener';
import MarketSelector from '@/components/stock/MarketSelector';
import StrategyWeights from './StrategyWeights';
import { Search } from 'lucide-react';

interface FilterPanelProps {
  onSubmit: (config: ScreenerRequest) => void;
}

const FilterPanel: React.FC<FilterPanelProps> = ({ onSubmit }) => {
  const [market, setMarket] = useState<'US' | 'HK' | 'CN'>('CN');
  const [weights, setWeights] = useState({
    fundamental: 40,
    technical: 30,
    sentiment: 30,
  });

  const [fundamentalEnabled, setFundamentalEnabled] = useState(true);
  const [technicalEnabled, setTechnicalEnabled] = useState(true);
  const [sentimentEnabled, setSentimentEnabled] = useState(true);

  // 基本面指标范围
  const [peRatio, setPeRatio] = useState({ min: 0, max: 50 });
  const [pbRatio, setPbRatio] = useState({ min: 0, max: 10 });
  const [roe, setRoe] = useState({ min: 5, max: 100 });

  // 舆情最低分数
  const [minSentiment, setMinSentiment] = useState(50);

  const [topN, setTopN] = useState(20);
  const [industryNeutral, setIndustryNeutral] = useState(false);

  const totalWeight = weights.fundamental + weights.technical + weights.sentiment;
  const isValidWeight = totalWeight === 100;

  const handleSubmit = () => {
    if (!isValidWeight) {
      alert('策略权重总和必须为100%');
      return;
    }

    const config: ScreenerRequest = {
      market,
      strategies: {
        fundamental: {
          enabled: fundamentalEnabled,
          weight: weights.fundamental,
          criteria: {
            pe_ratio: peRatio,
            pb_ratio: pbRatio,
            roe: roe,
          },
        },
        technical: {
          enabled: technicalEnabled,
          weight: weights.technical,
          signals: ['MA_CROSS', 'MACD', 'RSI'],
        },
        sentiment: {
          enabled: sentimentEnabled,
          weight: weights.sentiment,
          min_score: minSentiment,
        },
      },
      top_n: topN,
      industry_neutral: industryNeutral,
    };

    onSubmit(config);
  };

  return (
    <div className="bg-[#161b2e] border border-[#2a3150] rounded-lg p-6 space-y-6">
      {/* 市场选择 */}
      <div>
        <label className="block text-sm font-medium text-slate-300 mb-3">
          选择市场
        </label>
        <MarketSelector value={market} onChange={setMarket} />
      </div>

      {/* 策略权重 */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <label className="block text-sm font-medium text-slate-300">
            策略权重配置
          </label>
          <span
            className={`text-sm font-medium ${
              isValidWeight ? 'text-emerald-500' : 'text-red-500'
            }`}
          >
            总计: {totalWeight}%
          </span>
        </div>
        <StrategyWeights
          weights={weights}
          onChange={setWeights}
          enabled={{
            fundamental: fundamentalEnabled,
            technical: technicalEnabled,
            sentiment: sentimentEnabled,
          }}
          onEnabledChange={(key, value) => {
            if (key === 'fundamental') setFundamentalEnabled(value);
            if (key === 'technical') setTechnicalEnabled(value);
            if (key === 'sentiment') setSentimentEnabled(value);
          }}
        />
      </div>

      {/* 基本面条件 */}
      {fundamentalEnabled && (
        <div className="space-y-4">
          <label className="block text-sm font-medium text-slate-300">
            基本面指标范围
          </label>
          
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-slate-400 mb-1">
                市盈率 (PE) 最小值
              </label>
              <input
                type="number"
                value={peRatio.min}
                onChange={(e) => setPeRatio({ ...peRatio, min: Number(e.target.value) })}
                className="w-full px-3 py-2 bg-[#0a0e1a] border border-[#2a3150] rounded-lg
                         text-slate-200 text-sm focus:outline-none focus:border-[#3b82f6]"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">
                市盈率 (PE) 最大值
              </label>
              <input
                type="number"
                value={peRatio.max}
                onChange={(e) => setPeRatio({ ...peRatio, max: Number(e.target.value) })}
                className="w-full px-3 py-2 bg-[#0a0e1a] border border-[#2a3150] rounded-lg
                         text-slate-200 text-sm focus:outline-none focus:border-[#3b82f6]"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">
                市净率 (PB) 最小值
              </label>
              <input
                type="number"
                value={pbRatio.min}
                onChange={(e) => setPbRatio({ ...pbRatio, min: Number(e.target.value) })}
                className="w-full px-3 py-2 bg-[#0a0e1a] border border-[#2a3150] rounded-lg
                         text-slate-200 text-sm focus:outline-none focus:border-[#3b82f6]"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">
                市净率 (PB) 最大值
              </label>
              <input
                type="number"
                value={pbRatio.max}
                onChange={(e) => setPbRatio({ ...pbRatio, max: Number(e.target.value) })}
                className="w-full px-3 py-2 bg-[#0a0e1a] border border-[#2a3150] rounded-lg
                         text-slate-200 text-sm focus:outline-none focus:border-[#3b82f6]"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">
                ROE (%) 最小值
              </label>
              <input
                type="number"
                value={roe.min}
                onChange={(e) => setRoe({ ...roe, min: Number(e.target.value) })}
                className="w-full px-3 py-2 bg-[#0a0e1a] border border-[#2a3150] rounded-lg
                         text-slate-200 text-sm focus:outline-none focus:border-[#3b82f6]"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-400 mb-1">
                ROE (%) 最大值
              </label>
              <input
                type="number"
                value={roe.max}
                onChange={(e) => setRoe({ ...roe, max: Number(e.target.value) })}
                className="w-full px-3 py-2 bg-[#0a0e1a] border border-[#2a3150] rounded-lg
                         text-slate-200 text-sm focus:outline-none focus:border-[#3b82f6]"
              />
            </div>
          </div>
        </div>
      )}

      {/* 舆情最低分数 */}
      {sentimentEnabled && (
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            舆情最低分数: {minSentiment}
          </label>
          <input
            type="range"
            min="0"
            max="100"
            value={minSentiment}
            onChange={(e) => setMinSentiment(Number(e.target.value))}
            className="w-full h-2 bg-[#2a3150] rounded-lg appearance-none cursor-pointer
                     [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-4 
                     [&::-webkit-slider-thumb]:h-4 [&::-webkit-slider-thumb]:bg-[#3b82f6] 
                     [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:cursor-pointer"
          />
        </div>
      )}

      {/* 其他选项 */}
      <div className="space-y-3">
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            返回结果数量: {topN}
          </label>
          <input
            type="range"
            min="5"
            max="50"
            step="5"
            value={topN}
            onChange={(e) => setTopN(Number(e.target.value))}
            className="w-full h-2 bg-[#2a3150] rounded-lg appearance-none cursor-pointer
                     [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-4 
                     [&::-webkit-slider-thumb]:h-4 [&::-webkit-slider-thumb]:bg-[#3b82f6] 
                     [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:cursor-pointer"
          />
        </div>

        <div className="flex items-center gap-2">
          <input
            type="checkbox"
            id="industry-neutral"
            checked={industryNeutral}
            onChange={(e) => setIndustryNeutral(e.target.checked)}
            className="w-4 h-4 rounded border-[#2a3150] bg-[#0a0e1a] 
                     checked:bg-[#3b82f6] focus:ring-0 focus:ring-offset-0"
          />
          <label htmlFor="industry-neutral" className="text-sm text-slate-300 cursor-pointer">
            行业中性（平衡各行业选股）
          </label>
        </div>
      </div>

      {/* 提交按钮 */}
      <button
        onClick={handleSubmit}
        disabled={!isValidWeight}
        className="w-full bg-[#3b82f6] hover:bg-[#2563eb] disabled:bg-slate-700 
                 disabled:cursor-not-allowed text-white font-medium py-3 px-4 rounded-lg
                 transition-colors duration-200 flex items-center justify-center gap-2"
      >
        <Search className="w-5 h-5" />
        开始筛选
      </button>
    </div>
  );
};

export default FilterPanel;
