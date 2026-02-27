import React from 'react';
import { TrendingUp, TrendingDown, Minus, Activity, DollarSign } from 'lucide-react';

// 模拟数据
const mockData = {
  rising: 2345,
  falling: 1876,
  unchanged: 423,
  volume: '1,234.56亿',
  turnover: '15,678.90亿',
};

const MarketOverview: React.FC = () => {
  const total = mockData.rising + mockData.falling + mockData.unchanged;
  const risingPercent = (mockData.rising / total) * 100;
  const fallingPercent = (mockData.falling / total) * 100;
  const unchangedPercent = (mockData.unchanged / total) * 100;

  return (
    <div className="bg-[#161b2e] border border-[#2a3150] rounded-lg p-6 space-y-6">
      <h2 className="text-lg font-semibold text-slate-200">市场概览</h2>

      {/* 涨跌家数统计 */}
      <div className="space-y-4">
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center gap-2">
            <TrendingUp className="w-4 h-4 text-emerald-500" />
            <span className="text-slate-400">上涨</span>
          </div>
          <span className="font-semibold text-emerald-500">{mockData.rising}</span>
        </div>
        <div className="w-full h-2 bg-[#0a0e1a] rounded-full overflow-hidden">
          <div
            className="h-full bg-emerald-500 rounded-full transition-all duration-300"
            style={{ width: `${risingPercent}%` }}
          />
        </div>

        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center gap-2">
            <TrendingDown className="w-4 h-4 text-red-500" />
            <span className="text-slate-400">下跌</span>
          </div>
          <span className="font-semibold text-red-500">{mockData.falling}</span>
        </div>
        <div className="w-full h-2 bg-[#0a0e1a] rounded-full overflow-hidden">
          <div
            className="h-full bg-red-500 rounded-full transition-all duration-300"
            style={{ width: `${fallingPercent}%` }}
          />
        </div>

        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center gap-2">
            <Minus className="w-4 h-4 text-slate-500" />
            <span className="text-slate-400">平盘</span>
          </div>
          <span className="font-semibold text-slate-400">{mockData.unchanged}</span>
        </div>
        <div className="w-full h-2 bg-[#0a0e1a] rounded-full overflow-hidden">
          <div
            className="h-full bg-slate-500 rounded-full transition-all duration-300"
            style={{ width: `${unchangedPercent}%` }}
          />
        </div>
      </div>

      {/* 成交统计 */}
      <div className="pt-4 border-t border-[#2a3150] space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Activity className="w-4 h-4 text-[#3b82f6]" />
            <span className="text-sm text-slate-400">成交量</span>
          </div>
          <span className="text-sm font-semibold text-slate-200">{mockData.volume}</span>
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <DollarSign className="w-4 h-4 text-[#f59e0b]" />
            <span className="text-sm text-slate-400">成交额</span>
          </div>
          <span className="text-sm font-semibold text-slate-200">{mockData.turnover}</span>
        </div>
      </div>

      {/* 市场情绪指标 */}
      <div className="pt-4 border-t border-[#2a3150]">
        <div className="text-center">
          <p className="text-xs text-slate-400 mb-2">市场情绪</p>
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-emerald-500/10">
            <TrendingUp className="w-5 h-5 text-emerald-500" />
            <span className="text-lg font-bold text-emerald-500">偏多</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MarketOverview;
