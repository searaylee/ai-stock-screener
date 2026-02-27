import React from 'react';
import LineChart from '@/components/charts/LineChart';
import { MessageSquare, TrendingUp, TrendingDown, Minus } from 'lucide-react';

// 模拟7天舆情数据
const mockTrendData = [
  { date: '02-21', score: 65.2 },
  { date: '02-22', score: 68.5 },
  { date: '02-23', score: 72.1 },
  { date: '02-24', score: 69.8 },
  { date: '02-25', score: 75.3 },
  { date: '02-26', score: 78.9 },
  { date: '02-27', score: 76.4 },
];

const SentimentTrend: React.FC = () => {
  // 计算当前舆情状态
  const latestScore = mockTrendData[mockTrendData.length - 1].score;
  const previousScore = mockTrendData[mockTrendData.length - 2].score;
  const scoreChange = latestScore - previousScore;

  const getSentimentStatus = (score: number) => {
    if (score >= 70) return { label: '正面', color: 'emerald', icon: TrendingUp };
    if (score >= 40) return { label: '中性', color: 'slate', icon: Minus };
    return { label: '负面', color: 'red', icon: TrendingDown };
  };

  const status = getSentimentStatus(latestScore);
  const StatusIcon = status.icon;

  const getColorClass = (color: string) => {
    const colors = {
      emerald: {
        text: 'text-emerald-500',
        bg: 'bg-emerald-500/10',
        border: 'border-emerald-500/30',
      },
      red: {
        text: 'text-red-500',
        bg: 'bg-red-500/10',
        border: 'border-red-500/30',
      },
      slate: {
        text: 'text-slate-400',
        bg: 'bg-slate-500/10',
        border: 'border-slate-500/30',
      },
    };
    return colors[color as keyof typeof colors] || colors.slate;
  };

  const colorClass = getColorClass(status.color);

  return (
    <div className="bg-[#161b2e] border border-[#2a3150] rounded-lg p-6 space-y-6">
      {/* 标题和当前状态 */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <MessageSquare className="w-5 h-5 text-[#3b82f6]" />
          <h2 className="text-lg font-semibold text-slate-200">市场舆情趋势</h2>
        </div>
        <div
          className={`flex items-center gap-2 px-3 py-1.5 rounded-lg border ${colorClass.bg} ${colorClass.border}`}
        >
          <StatusIcon className={`w-4 h-4 ${colorClass.text}`} />
          <span className={`text-sm font-medium ${colorClass.text}`}>
            {status.label}
          </span>
        </div>
      </div>

      {/* 当前得分 */}
      <div className="flex items-baseline gap-2">
        <span className="text-3xl font-bold text-slate-200">
          {latestScore.toFixed(1)}
        </span>
        <span className="text-sm text-slate-400">/ 100</span>
        <div
          className={`flex items-center gap-1 text-sm ml-2 ${
            scoreChange >= 0 ? 'text-emerald-500' : 'text-red-500'
          }`}
        >
          {scoreChange >= 0 ? (
            <TrendingUp className="w-4 h-4" />
          ) : (
            <TrendingDown className="w-4 h-4" />
          )}
          <span>
            {scoreChange >= 0 ? '+' : ''}
            {scoreChange.toFixed(1)}
          </span>
        </div>
      </div>

      {/* 趋势图表 */}
      <div className="pt-4">
        <LineChart
          data={mockTrendData}
          dataKey="score"
          xKey="date"
          height={200}
          color="#3b82f6"
        />
      </div>

      {/* 说明 */}
      <div className="pt-4 border-t border-[#2a3150]">
        <div className="flex items-start gap-2">
          <div className="w-1 h-1 rounded-full bg-slate-500 mt-1.5" />
          <p className="text-xs text-slate-500">
            舆情得分综合分析新闻、社交媒体等多维度数据，得分越高表示市场情绪越积极
          </p>
        </div>
      </div>
    </div>
  );
};

export default SentimentTrend;
