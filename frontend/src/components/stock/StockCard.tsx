import React from 'react';
import { useNavigate } from 'react-router-dom';
import { TrendingUp, TrendingDown } from 'lucide-react';

interface StockCardProps {
  symbol: string;
  name: string;
  price: number;
  changePercent: number;
  score: number;
}

const StockCard: React.FC<StockCardProps> = ({
  symbol,
  name,
  price,
  changePercent,
  score,
}) => {
  const navigate = useNavigate();
  const isPositive = changePercent >= 0;

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-emerald-500';
    if (score >= 60) return 'text-blue-500';
    if (score >= 40) return 'text-amber-500';
    return 'text-red-500';
  };

  const getScoreBgColor = (score: number) => {
    if (score >= 80) return 'bg-emerald-500/10';
    if (score >= 60) return 'bg-blue-500/10';
    if (score >= 40) return 'bg-amber-500/10';
    return 'bg-red-500/10';
  };

  return (
    <div
      onClick={() => navigate(`/stock/${symbol}`)}
      className="bg-[#161b2e] border border-[#2a3150] rounded-lg p-4 cursor-pointer
                 hover:border-[#3b82f6] hover:shadow-lg hover:shadow-[#3b82f6]/10
                 transition-all duration-200"
    >
      {/* 股票信息 */}
      <div className="mb-3">
        <div className="flex items-start justify-between mb-1">
          <div>
            <h3 className="text-slate-200 font-semibold text-sm">{name}</h3>
            <p className="text-slate-500 text-xs mt-0.5">{symbol}</p>
          </div>
          <div
            className={`flex items-center gap-1 text-sm font-medium ${
              isPositive ? 'text-emerald-500' : 'text-red-500'
            }`}
          >
            {isPositive ? (
              <TrendingUp className="w-4 h-4" />
            ) : (
              <TrendingDown className="w-4 h-4" />
            )}
            {isPositive ? '+' : ''}
            {changePercent.toFixed(2)}%
          </div>
        </div>
      </div>

      {/* 价格 */}
      <div className="mb-3">
        <p className="text-2xl font-bold text-slate-100">
          ¥{price.toFixed(2)}
        </p>
      </div>

      {/* 综合评分 */}
      <div className="flex items-center justify-between">
        <span className="text-xs text-slate-400">综合评分</span>
        <div
          className={`px-2 py-1 rounded ${getScoreBgColor(score)}`}
        >
          <span className={`text-sm font-semibold ${getScoreColor(score)}`}>
            {score.toFixed(1)}
          </span>
        </div>
      </div>
    </div>
  );
};

export default StockCard;
