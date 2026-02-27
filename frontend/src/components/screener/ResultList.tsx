import React from 'react';
import type { ScreenerResult } from '@/types/screener';
import StockTable from '@/components/stock/StockTable';
import { Loader2, TrendingUp } from 'lucide-react';

interface ResultListProps {
  results: ScreenerResult[];
  loading: boolean;
}

const ResultList: React.FC<ResultListProps> = ({ results, loading }) => {
  if (loading) {
    return (
      <div className="bg-[#161b2e] border border-[#2a3150] rounded-lg p-12 flex flex-col items-center justify-center">
        <Loader2 className="w-12 h-12 text-[#3b82f6] animate-spin mb-4" />
        <p className="text-slate-400 text-sm">正在筛选股票...</p>
      </div>
    );
  }

  if (results.length === 0) {
    return (
      <div className="bg-[#161b2e] border border-[#2a3150] rounded-lg p-12 flex flex-col items-center justify-center">
        <TrendingUp className="w-12 h-12 text-slate-600 mb-4" />
        <p className="text-slate-400 text-sm">暂无筛选结果</p>
        <p className="text-slate-500 text-xs mt-2">请调整筛选条件后重试</p>
      </div>
    );
  }

  // 计算统计数据
  const avgScore = results.reduce((sum, item) => sum + item.composite_score, 0) / results.length;

  return (
    <div className="space-y-4">
      {/* 统计信息 */}
      <div className="bg-[#161b2e] border border-[#2a3150] rounded-lg p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-6">
            <div>
              <p className="text-xs text-slate-400">筛选结果</p>
              <p className="text-2xl font-bold text-slate-200 mt-1">
                {results.length}
                <span className="text-sm text-slate-400 ml-1">只</span>
              </p>
            </div>
            <div className="h-10 w-px bg-[#2a3150]" />
            <div>
              <p className="text-xs text-slate-400">平均得分</p>
              <p className="text-2xl font-bold text-[#3b82f6] mt-1">
                {avgScore.toFixed(1)}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <TrendingUp className="w-4 h-4" />
            <span>按综合评分排序</span>
          </div>
        </div>
      </div>

      {/* 结果表格 */}
      <div className="bg-[#161b2e] border border-[#2a3150] rounded-lg overflow-hidden">
        <StockTable data={results} />
      </div>
    </div>
  );
};

export default ResultList;
