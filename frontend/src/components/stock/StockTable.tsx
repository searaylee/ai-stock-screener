import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import type { ScreenerResult } from '@/types/screener';
import { ArrowUpDown, ArrowUp, ArrowDown } from 'lucide-react';

interface StockTableProps {
  data: ScreenerResult[];
  onSort?: (key: keyof ScreenerResult) => void;
}

type SortKey = keyof ScreenerResult | 'scores.fundamental' | 'scores.technical' | 'scores.sentiment';
type SortOrder = 'asc' | 'desc' | null;

const StockTable: React.FC<StockTableProps> = ({ data, onSort }) => {
  const navigate = useNavigate();
  const [sortKey, setSortKey] = useState<SortKey | null>(null);
  const [sortOrder, setSortOrder] = useState<SortOrder>(null);

  const handleSort = (key: SortKey) => {
    let newOrder: SortOrder = 'desc';
    if (sortKey === key) {
      if (sortOrder === 'desc') newOrder = 'asc';
      else if (sortOrder === 'asc') newOrder = null;
      else newOrder = 'desc';
    }
    setSortKey(newOrder ? key : null);
    setSortOrder(newOrder);
  };

  const getNestedValue = (obj: any, path: string) => {
    return path.split('.').reduce((curr, prop) => curr?.[prop], obj);
  };

  const sortedData = React.useMemo(() => {
    if (!sortKey || !sortOrder) return data;

    return [...data].sort((a, b) => {
      const aVal = getNestedValue(a, sortKey);
      const bVal = getNestedValue(b, sortKey);
      
      if (aVal == null || bVal == null) return 0;
      
      if (sortOrder === 'asc') {
        return aVal > bVal ? 1 : -1;
      } else {
        return aVal < bVal ? 1 : -1;
      }
    });
  }, [data, sortKey, sortOrder]);

  const SortIcon: React.FC<{ columnKey: SortKey }> = ({ columnKey }) => {
    if (sortKey !== columnKey) {
      return <ArrowUpDown className="w-3 h-3 text-slate-500" />;
    }
    if (sortOrder === 'asc') {
      return <ArrowUp className="w-3 h-3 text-blue-500" />;
    }
    return <ArrowDown className="w-3 h-3 text-blue-500" />;
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-emerald-500';
    if (score >= 60) return 'text-blue-500';
    if (score >= 40) return 'text-amber-500';
    return 'text-red-500';
  };

  const getChangeColor = (change: number) => {
    return change >= 0 ? 'text-emerald-500' : 'text-red-500';
  };

  return (
    <div className="overflow-x-auto">
      <table className="w-full">
        <thead>
          <tr className="border-b border-[#2a3150]">
            <th className="px-4 py-3 text-left text-xs font-medium text-slate-400">
              排名
            </th>
            <th
              className="px-4 py-3 text-left text-xs font-medium text-slate-400 cursor-pointer hover:text-slate-200"
              onClick={() => handleSort('symbol')}
            >
              <div className="flex items-center gap-1">
                代码
                <SortIcon columnKey="symbol" />
              </div>
            </th>
            <th
              className="px-4 py-3 text-left text-xs font-medium text-slate-400 cursor-pointer hover:text-slate-200"
              onClick={() => handleSort('name')}
            >
              <div className="flex items-center gap-1">
                名称
                <SortIcon columnKey="name" />
              </div>
            </th>
            <th
              className="px-4 py-3 text-left text-xs font-medium text-slate-400 cursor-pointer hover:text-slate-200"
              onClick={() => handleSort('industry')}
            >
              <div className="flex items-center gap-1">
                行业
                <SortIcon columnKey="industry" />
              </div>
            </th>
            <th
              className="px-4 py-3 text-right text-xs font-medium text-slate-400 cursor-pointer hover:text-slate-200"
              onClick={() => handleSort('current_price')}
            >
              <div className="flex items-center justify-end gap-1">
                当前价
                <SortIcon columnKey="current_price" />
              </div>
            </th>
            <th
              className="px-4 py-3 text-right text-xs font-medium text-slate-400 cursor-pointer hover:text-slate-200"
              onClick={() => handleSort('change_percent')}
            >
              <div className="flex items-center justify-end gap-1">
                涨跌幅
                <SortIcon columnKey="change_percent" />
              </div>
            </th>
            <th
              className="px-4 py-3 text-right text-xs font-medium text-slate-400 cursor-pointer hover:text-slate-200"
              onClick={() => handleSort('composite_score')}
            >
              <div className="flex items-center justify-end gap-1">
                综合评分
                <SortIcon columnKey="composite_score" />
              </div>
            </th>
            <th
              className="px-4 py-3 text-right text-xs font-medium text-slate-400 cursor-pointer hover:text-slate-200"
              onClick={() => handleSort('scores.fundamental')}
            >
              <div className="flex items-center justify-end gap-1">
                基本面
                <SortIcon columnKey="scores.fundamental" />
              </div>
            </th>
            <th
              className="px-4 py-3 text-right text-xs font-medium text-slate-400 cursor-pointer hover:text-slate-200"
              onClick={() => handleSort('scores.technical')}
            >
              <div className="flex items-center justify-end gap-1">
                技术面
                <SortIcon columnKey="scores.technical" />
              </div>
            </th>
            <th
              className="px-4 py-3 text-right text-xs font-medium text-slate-400 cursor-pointer hover:text-slate-200"
              onClick={() => handleSort('scores.sentiment')}
            >
              <div className="flex items-center justify-end gap-1">
                舆情
                <SortIcon columnKey="scores.sentiment" />
              </div>
            </th>
          </tr>
        </thead>
        <tbody>
          {sortedData.map((item) => (
            <tr
              key={item.symbol}
              onClick={() => navigate(`/stock/${item.symbol}`)}
              className="border-b border-[#2a3150] hover:bg-[#1e2442] cursor-pointer transition-colors"
            >
              <td className="px-4 py-3 text-sm text-slate-300">
                {item.rank}
              </td>
              <td className="px-4 py-3 text-sm font-mono text-slate-300">
                {item.symbol}
              </td>
              <td className="px-4 py-3 text-sm text-slate-200 font-medium">
                {item.name}
              </td>
              <td className="px-4 py-3 text-sm text-slate-400">
                {item.industry}
              </td>
              <td className="px-4 py-3 text-sm text-right text-slate-200">
                ¥{item.current_price.toFixed(2)}
              </td>
              <td className={`px-4 py-3 text-sm text-right font-medium ${getChangeColor(item.change_percent)}`}>
                {item.change_percent >= 0 ? '+' : ''}
                {item.change_percent.toFixed(2)}%
              </td>
              <td className={`px-4 py-3 text-sm text-right font-semibold ${getScoreColor(item.composite_score)}`}>
                {item.composite_score.toFixed(1)}
              </td>
              <td className={`px-4 py-3 text-sm text-right ${getScoreColor(item.scores.fundamental)}`}>
                {item.scores.fundamental.toFixed(1)}
              </td>
              <td className={`px-4 py-3 text-sm text-right ${getScoreColor(item.scores.technical)}`}>
                {item.scores.technical.toFixed(1)}
              </td>
              <td className={`px-4 py-3 text-sm text-right ${getScoreColor(item.scores.sentiment)}`}>
                {item.scores.sentiment.toFixed(1)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {sortedData.length === 0 && (
        <div className="text-center py-12 text-slate-400">
          暂无数据
        </div>
      )}
    </div>
  );
};

export default StockTable;
