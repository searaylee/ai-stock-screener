import React from 'react';
import StockCard from '@/components/stock/StockCard';
import { Star } from 'lucide-react';

// 模拟推荐数据
const mockPicks = [
  {
    symbol: '600519.SH',
    name: '贵州茅台',
    price: 1876.50,
    changePercent: 2.34,
    score: 92.5,
  },
  {
    symbol: '000858.SZ',
    name: '五粮液',
    price: 168.23,
    changePercent: 1.85,
    score: 88.3,
  },
  {
    symbol: '600036.SH',
    name: '招商银行',
    price: 38.76,
    changePercent: -0.52,
    score: 86.7,
  },
  {
    symbol: '000333.SZ',
    name: '美的集团',
    price: 65.42,
    changePercent: 3.21,
    score: 85.9,
  },
  {
    symbol: '600887.SH',
    name: '伊利股份',
    price: 28.65,
    changePercent: 1.12,
    score: 84.2,
  },
  {
    symbol: '601318.SH',
    name: '中国平安',
    price: 52.34,
    changePercent: 0.87,
    score: 83.5,
  },
  {
    symbol: '000651.SZ',
    name: '格力电器',
    price: 36.78,
    changePercent: -1.24,
    score: 82.1,
  },
  {
    symbol: '600276.SH',
    name: '恒瑞医药',
    price: 45.89,
    changePercent: 2.67,
    score: 81.8,
  },
  {
    symbol: '002415.SZ',
    name: '海康威视',
    price: 34.56,
    changePercent: 1.45,
    score: 80.9,
  },
  {
    symbol: '601888.SH',
    name: '中国中免',
    price: 89.12,
    changePercent: 4.32,
    score: 79.6,
  },
];

const TodayPicks: React.FC = () => {
  return (
    <div className="bg-[#161b2e] border border-[#2a3150] rounded-lg p-6 space-y-6">
      {/* 标题 */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Star className="w-5 h-5 text-[#f59e0b] fill-[#f59e0b]" />
          <h2 className="text-lg font-semibold text-slate-200">今日精选</h2>
        </div>
        <span className="text-xs text-slate-400">基于AI综合评分</span>
      </div>

      {/* 股票卡片网格 */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4">
        {mockPicks.map((stock) => (
          <StockCard
            key={stock.symbol}
            symbol={stock.symbol}
            name={stock.name}
            price={stock.price}
            changePercent={stock.changePercent}
            score={stock.score}
          />
        ))}
      </div>

      {/* 免责声明 */}
      <div className="pt-4 border-t border-[#2a3150]">
        <p className="text-xs text-slate-500 text-center">
          * 以上推荐仅供参考，不构成投资建议，投资有风险，入市需谨慎
        </p>
      </div>
    </div>
  );
};

export default TodayPicks;
