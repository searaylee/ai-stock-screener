import React, { useEffect } from 'react';

interface StrategyWeightsProps {
  weights: {
    fundamental: number;
    technical: number;
    sentiment: number;
  };
  onChange: (weights: { fundamental: number; technical: number; sentiment: number }) => void;
  enabled?: {
    fundamental: boolean;
    technical: boolean;
    sentiment: boolean;
  };
  onEnabledChange?: (key: 'fundamental' | 'technical' | 'sentiment', value: boolean) => void;
}

const StrategyWeights: React.FC<StrategyWeightsProps> = ({
  weights,
  onChange,
  enabled,
  onEnabledChange,
}) => {
  // 自动归一化权重
  const normalizeWeights = (
    newWeights: { fundamental: number; technical: number; sentiment: number }
  ) => {
    const total = newWeights.fundamental + newWeights.technical + newWeights.sentiment;
    if (total === 0) {
      return { fundamental: 33.33, technical: 33.33, sentiment: 33.34 };
    }
    
    const scale = 100 / total;
    return {
      fundamental: Math.round(newWeights.fundamental * scale * 10) / 10,
      technical: Math.round(newWeights.technical * scale * 10) / 10,
      sentiment: Math.round(newWeights.sentiment * scale * 10) / 10,
    };
  };

  const handleWeightChange = (
    key: 'fundamental' | 'technical' | 'sentiment',
    value: number
  ) => {
    const newWeights = {
      ...weights,
      [key]: value,
    };
    onChange(newWeights);
  };

  const strategies = [
    { key: 'fundamental' as const, label: '基本面分析', color: 'emerald' },
    { key: 'technical' as const, label: '技术面分析', color: 'blue' },
    { key: 'sentiment' as const, label: '舆情分析', color: 'amber' },
  ];

  const getSliderColor = (color: string) => {
    const colors = {
      emerald: '#10b981',
      blue: '#3b82f6',
      amber: '#f59e0b',
    };
    return colors[color as keyof typeof colors] || '#3b82f6';
  };

  return (
    <div className="space-y-4">
      {strategies.map((strategy) => {
        const isEnabled = enabled?.[strategy.key] ?? true;
        const weight = weights[strategy.key];

        return (
          <div key={strategy.key} className="space-y-2">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                {onEnabledChange && (
                  <input
                    type="checkbox"
                    checked={isEnabled}
                    onChange={(e) => onEnabledChange(strategy.key, e.target.checked)}
                    className="w-4 h-4 rounded border-[#2a3150] bg-[#0a0e1a] 
                             checked:bg-[#3b82f6] focus:ring-0 focus:ring-offset-0"
                  />
                )}
                <label className="text-sm text-slate-300">{strategy.label}</label>
              </div>
              <span className="text-sm font-semibold text-slate-200">
                {weight.toFixed(0)}%
              </span>
            </div>
            <div className="relative">
              <input
                type="range"
                min="0"
                max="100"
                value={weight}
                disabled={!isEnabled}
                onChange={(e) => handleWeightChange(strategy.key, Number(e.target.value))}
                className="w-full h-2 bg-[#2a3150] rounded-lg appearance-none cursor-pointer
                         disabled:opacity-50 disabled:cursor-not-allowed
                         [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-4 
                         [&::-webkit-slider-thumb]:h-4 [&::-webkit-slider-thumb]:rounded-full 
                         [&::-webkit-slider-thumb]:cursor-pointer"
                style={{
                  // @ts-ignore
                  '--thumb-color': getSliderColor(strategy.color),
                }}
              />
              <style jsx>{`
                input[type='range']::-webkit-slider-thumb {
                  background-color: ${getSliderColor(strategy.color)};
                }
                input[type='range']::-moz-range-thumb {
                  background-color: ${getSliderColor(strategy.color)};
                }
              `}</style>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export default StrategyWeights;
