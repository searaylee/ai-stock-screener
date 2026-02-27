import React, { useState } from 'react';
import FilterPanel from '@/components/screener/FilterPanel';
import ResultList from '@/components/screener/ResultList';
import { screenerApi } from '@/services/screenerApi';
import type { ScreenerRequest, ScreenerResult } from '@/types/screener';

export default function Screener() {
  const [results, setResults] = useState<ScreenerResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (config: ScreenerRequest) => {
    setLoading(true);
    setError(null);

    try {
      const response = await screenerApi.runScreener(config);
      setResults(response.results);
    } catch (err) {
      console.error('Screener error:', err);
      setError('筛选失败，请稍后重试');
      
      // 显示模拟数据作为fallback
      const mockResults: ScreenerResult[] = [
        {
          rank: 1,
          symbol: '600519.SH',
          name: '贵州茅台',
          industry: '白酒',
          composite_score: 92.5,
          scores: {
            fundamental: 95.2,
            technical: 88.3,
            sentiment: 93.8,
          },
          current_price: 1876.50,
          change_percent: 2.34,
          reason: '基本面优异，盈利能力强；技术面多头排列；舆情积极',
        },
        {
          rank: 2,
          symbol: '000858.SZ',
          name: '五粮液',
          industry: '白酒',
          composite_score: 88.3,
          scores: {
            fundamental: 90.5,
            technical: 85.2,
            sentiment: 89.1,
          },
          current_price: 168.23,
          change_percent: 1.85,
          reason: '估值合理，ROE表现良好；均线多头；市场关注度高',
        },
        {
          rank: 3,
          symbol: '600036.SH',
          name: '招商银行',
          industry: '银行',
          composite_score: 86.7,
          scores: {
            fundamental: 88.9,
            technical: 82.5,
            sentiment: 88.7,
          },
          current_price: 38.76,
          change_percent: -0.52,
          reason: '业绩稳健增长；MACD金叉；机构看好',
        },
        {
          rank: 4,
          symbol: '000333.SZ',
          name: '美的集团',
          industry: '家电',
          composite_score: 85.9,
          scores: {
            fundamental: 87.3,
            technical: 86.8,
            sentiment: 83.6,
          },
          current_price: 65.42,
          change_percent: 3.21,
          reason: '营收增长稳定；技术指标强势；行业景气度提升',
        },
        {
          rank: 5,
          symbol: '600887.SH',
          name: '伊利股份',
          industry: '食品饮料',
          composite_score: 84.2,
          scores: {
            fundamental: 85.6,
            technical: 81.3,
            sentiment: 85.7,
          },
          current_price: 28.65,
          change_percent: 1.12,
          reason: '盈利能力持续提升；成交量放大；消费升级受益',
        },
        {
          rank: 6,
          symbol: '601318.SH',
          name: '中国平安',
          industry: '保险',
          composite_score: 83.5,
          scores: {
            fundamental: 86.2,
            technical: 79.8,
            sentiment: 84.5,
          },
          current_price: 52.34,
          change_percent: 0.87,
          reason: '分红稳定，估值低；RSI回暖；政策利好',
        },
        {
          rank: 7,
          symbol: '000651.SZ',
          name: '格力电器',
          industry: '家电',
          composite_score: 82.1,
          scores: {
            fundamental: 84.5,
            technical: 78.2,
            sentiment: 83.6,
          },
          current_price: 36.78,
          change_percent: -1.24,
          reason: '现金流充沛；短期调整；新品周期开启',
        },
        {
          rank: 8,
          symbol: '600276.SH',
          name: '恒瑞医药',
          industry: '医药',
          composite_score: 81.8,
          scores: {
            fundamental: 83.9,
            technical: 80.5,
            sentiment: 81.0,
          },
          current_price: 45.89,
          change_percent: 2.67,
          reason: '研发投入持续；突破阻力位；创新药获批预期',
        },
        {
          rank: 9,
          symbol: '002415.SZ',
          name: '海康威视',
          industry: '电子',
          composite_score: 80.9,
          scores: {
            fundamental: 82.3,
            technical: 79.8,
            sentiment: 80.6,
          },
          current_price: 34.56,
          change_percent: 1.45,
          reason: '市占率稳固；技术形态良好；AI赋能增长',
        },
        {
          rank: 10,
          symbol: '601888.SH',
          name: '中国中免',
          industry: '商业贸易',
          composite_score: 79.6,
          scores: {
            fundamental: 80.2,
            technical: 78.3,
            sentiment: 80.3,
          },
          current_price: 89.12,
          change_percent: 4.32,
          reason: '免税业务增长；放量上涨；旅游复苏',
        },
      ];
      setResults(mockResults);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0a0e1a] text-white p-8">
      <div className="max-w-7xl mx-auto">
        {/* 标题 */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-slate-200 mb-2">AI 选股器</h1>
          <p className="text-slate-400 text-sm">基于多维度智能分析的股票筛选工具</p>
        </div>

        {/* 错误提示 */}
        {error && (
          <div className="mb-6 bg-red-500/10 border border-red-500/30 rounded-lg p-4">
            <p className="text-red-400 text-sm">{error} (显示模拟数据)</p>
          </div>
        )}

        {/* 主要内容 - 左右布局 */}
        <div className="flex gap-6">
          {/* 左侧：筛选面板 */}
          <div className="w-80 flex-shrink-0">
            <FilterPanel onSubmit={handleSubmit} />
          </div>

          {/* 右侧：结果列表 */}
          <div className="flex-1">
            <ResultList results={results} loading={loading} />
          </div>
        </div>
      </div>
    </div>
  );
}
