import React from 'react';
import MarketOverview from '@/components/dashboard/MarketOverview';
import TodayPicks from '@/components/dashboard/TodayPicks';
import SentimentTrend from '@/components/dashboard/SentimentTrend';

export default function Dashboard() {
  // 获取当前日期
  const currentDate = new Date().toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    weekday: 'long',
  });

  return (
    <div className="min-h-screen bg-[#0a0e1a] text-white p-8">
      <div className="max-w-7xl mx-auto">
        {/* 顶部标题和日期 */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-slate-200 mb-2">Dashboard</h1>
          <p className="text-slate-400 text-sm">{currentDate}</p>
        </div>

        {/* 主要内容区域 */}
        <div className="space-y-6">
          {/* 市场概览 */}
          <div className="w-full">
            <MarketOverview />
          </div>

          {/* 今日精选 */}
          <div className="w-full">
            <TodayPicks />
          </div>

          {/* 市场舆情趋势 */}
          <div className="w-full">
            <SentimentTrend />
          </div>
        </div>
      </div>
    </div>
  );
}
