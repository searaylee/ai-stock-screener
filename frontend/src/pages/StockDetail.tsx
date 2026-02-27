import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { stockApi } from '@/services/stockApi';
import type { Stock, KlineData, TechnicalIndicators, TechnicalSignal, SentimentData } from '@/types/stock';
import { Tabs, TabsList, TabsTrigger, TabsContent } from '@/components/ui/Tabs';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card';
import KLineChart from '@/components/charts/KLineChart';
import RadarChart from '@/components/charts/RadarChart';
import IndicatorChart from '@/components/charts/IndicatorChart';
import LineChart from '@/components/charts/LineChart';
import { Badge } from '@/components/ui/Badge';
import { ArrowLeft, TrendingUp, TrendingDown, Loader2 } from 'lucide-react';

export default function StockDetail() {
  const { symbol } = useParams<{ symbol: string }>();
  const navigate = useNavigate();

  const [stockInfo, setStockInfo] = useState<Stock | null>(null);
  const [klineData, setKlineData] = useState<KlineData[]>([]);
  const [klinePeriod, setKlinePeriod] = useState<'1d' | '1w' | '1M'>('1d');
  const [fundamentalData, setFundamentalData] = useState<any>(null);
  const [technicalIndicators, setTechnicalIndicators] = useState<TechnicalIndicators | null>(null);
  const [technicalSignals, setTechnicalSignals] = useState<TechnicalSignal[]>([]);
  const [sentimentData, setSentimentData] = useState<SentimentData | null>(null);
  const [sentimentTrend, setSentimentTrend] = useState<any[]>([]);
  const [compositeScores, setCompositeScores] = useState<any>(null);
  
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // 加载数据
  useEffect(() => {
    if (!symbol) return;

    const loadData = async () => {
      setLoading(true);
      setError(null);

      try {
        // 并行请求所有数据
        const [stock, kline, fundamental, indicators, signals, sentiment, sentTrend] = await Promise.allSettled([
          stockApi.getStock(symbol),
          stockApi.getKlineData(symbol, klinePeriod),
          stockApi.getFundamental(symbol),
          stockApi.getTechnicalIndicators(symbol),
          stockApi.getTechnicalSignals(symbol),
          stockApi.getSentiment(symbol),
          stockApi.getSentimentTrend(symbol, 30),
        ]);

        if (stock.status === 'fulfilled') setStockInfo(stock.value);
        if (kline.status === 'fulfilled') setKlineData(kline.value);
        if (fundamental.status === 'fulfilled') setFundamentalData(fundamental.value);
        if (indicators.status === 'fulfilled') setTechnicalIndicators(indicators.value);
        if (signals.status === 'fulfilled') setTechnicalSignals(signals.value);
        if (sentiment.status === 'fulfilled') setSentimentData(sentiment.value);
        if (sentTrend.status === 'fulfilled') setSentimentTrend(sentTrend.value);

      } catch (err) {
        console.error('Failed to load stock data:', err);
        setError('加载失败，显示模拟数据');
        
        // 使用模拟数据
        loadMockData();
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, [symbol, klinePeriod]);

  // 模拟数据加载
  const loadMockData = () => {
    setStockInfo({
      symbol: symbol || '600519.SH',
      name: '贵州茅台',
      market: 'CN',
      industry: '白酒',
      current_price: 1876.50,
      change_percent: 2.34,
    });

    // K线模拟数据
    const mockKlineData: KlineData[] = [];
    const basePrice = 1850;
    for (let i = 30; i >= 0; i--) {
      const date = new Date();
      date.setDate(date.getDate() - i);
      const open = basePrice + Math.random() * 50;
      const close = open + (Math.random() - 0.5) * 30;
      const high = Math.max(open, close) + Math.random() * 15;
      const low = Math.min(open, close) - Math.random() * 15;
      
      mockKlineData.push({
        date: date.toISOString().split('T')[0],
        open,
        high,
        low,
        close,
        volume: Math.floor(Math.random() * 1000000) + 500000,
      });
    }
    setKlineData(mockKlineData);

    // 基本面模拟数据
    setFundamentalData({
      pe_ratio: 35.6,
      pb_ratio: 12.3,
      roe: 28.5,
      revenue_growth: 18.2,
      profit_margin: 52.8,
      debt_ratio: 15.3,
      market_cap: '2.35万亿',
      total_revenue: '1247.8亿',
      net_profit: '658.3亿',
    });

    // 技术指标模拟数据
    setTechnicalIndicators({
      MA: { MA5: 1865.2, MA10: 1852.7, MA20: 1843.5, MA60: 1820.3 },
      MACD: { DIF: 12.5, DEA: 8.3, MACD: 4.2 },
      RSI: { RSI6: 65.3, RSI12: 62.8, RSI24: 58.5 },
      KDJ: { K: 72.5, D: 68.3, J: 80.9 },
      BOLL: { UPPER: 1920.5, MID: 1865.0, LOWER: 1809.5 },
    });

    // 技术信号模拟数据
    setTechnicalSignals([
      {
        type: 'buy',
        indicator: 'MA',
        description: '短期均线上穿长期均线，形成金叉',
        strength: 'strong',
      },
      {
        type: 'buy',
        indicator: 'MACD',
        description: 'MACD柱状图由绿转红，多头动能增强',
        strength: 'medium',
      },
      {
        type: 'neutral',
        indicator: 'RSI',
        description: 'RSI在50-70区间，处于强势整理',
        strength: 'medium',
      },
      {
        type: 'buy',
        indicator: 'KDJ',
        description: 'KDJ指标处于多头排列',
        strength: 'weak',
      },
    ]);

    // 舆情模拟数据
    setSentimentData({
      symbol: symbol || '600519.SH',
      overall_sentiment: 'positive',
      sentiment_score: 85.6,
      news_count: 128,
      key_topics: ['业绩增长', '品牌价值', '高端消费', '渠道扩张', '国际化'],
      summary: '近期舆情整体积极，市场关注公司业绩增长和品牌价值提升。多家机构看好公司长期发展前景，认为高端消费市场空间广阔。',
    });

    // 舆情趋势模拟数据
    const mockSentimentTrend = [];
    for (let i = 30; i >= 0; i--) {
      const date = new Date();
      date.setDate(date.getDate() - i);
      mockSentimentTrend.push({
        date: `${date.getMonth() + 1}-${date.getDate()}`,
        score: 75 + Math.random() * 20,
      });
    }
    setSentimentTrend(mockSentimentTrend);

    // 综合评分模拟数据
    setCompositeScores({
      fundamental_score: 92.5,
      technical_score: 85.3,
      sentiment_score: 88.7,
      composite_score: 89.2,
      reasons: [
        '基本面优异：ROE达28.5%，盈利能力突出',
        '技术面强势：均线多头排列，MACD金叉',
        '舆情积极：市场关注度高，机构普遍看好',
      ],
    });
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-[#0a0e1a] text-white p-8 flex items-center justify-center">
        <div className="flex flex-col items-center gap-4">
          <Loader2 className="w-12 h-12 text-[#3b82f6] animate-spin" />
          <p className="text-slate-400">加载中...</p>
        </div>
      </div>
    );
  }

  if (!stockInfo && !error) {
    return (
      <div className="min-h-screen bg-[#0a0e1a] text-white p-8">
        <div className="max-w-7xl mx-auto">
          <p className="text-slate-400">股票不存在</p>
        </div>
      </div>
    );
  }

  const stock = stockInfo!;
  const isPositive = (stock.change_percent || 0) >= 0;

  return (
    <div className="min-h-screen bg-[#0a0e1a] text-white p-8">
      <div className="max-w-7xl mx-auto">
        {/* 返回按钮 */}
        <button
          onClick={() => navigate(-1)}
          className="flex items-center gap-2 text-slate-400 hover:text-slate-200 mb-6 transition-colors"
        >
          <ArrowLeft className="w-5 h-5" />
          <span>返回</span>
        </button>

        {/* 错误提示 */}
        {error && (
          <div className="mb-6 bg-amber-500/10 border border-amber-500/30 rounded-lg p-4">
            <p className="text-amber-400 text-sm">{error}</p>
          </div>
        )}

        {/* 股票基本信息卡片 */}
        <Card className="mb-6">
          <CardContent className="p-6">
            <div className="flex items-start justify-between">
              <div>
                <div className="flex items-center gap-3 mb-2">
                  <h1 className="text-3xl font-bold text-slate-200">{stock.name}</h1>
                  <Badge variant="outline" className="text-slate-400">{stock.symbol}</Badge>
                  <Badge variant="outline" className="text-slate-400">{stock.industry}</Badge>
                </div>
                <div className="flex items-baseline gap-4 mt-4">
                  <span className="text-4xl font-bold text-slate-200">
                    ¥{stock.current_price?.toFixed(2) || '--'}
                  </span>
                  <div className={`flex items-center gap-1 ${isPositive ? 'text-emerald-500' : 'text-red-500'}`}>
                    {isPositive ? <TrendingUp className="w-5 h-5" /> : <TrendingDown className="w-5 h-5" />}
                    <span className="text-xl font-semibold">
                      {isPositive ? '+' : ''}{stock.change_percent?.toFixed(2)}%
                    </span>
                  </div>
                </div>
              </div>
              
              {fundamentalData && (
                <div className="grid grid-cols-3 gap-6 text-sm">
                  <div>
                    <p className="text-slate-400 mb-1">市值</p>
                    <p className="text-slate-200 font-semibold">{fundamentalData.market_cap}</p>
                  </div>
                  <div>
                    <p className="text-slate-400 mb-1">市盈率</p>
                    <p className="text-slate-200 font-semibold">{fundamentalData.pe_ratio}</p>
                  </div>
                  <div>
                    <p className="text-slate-400 mb-1">市净率</p>
                    <p className="text-slate-200 font-semibold">{fundamentalData.pb_ratio}</p>
                  </div>
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Tabs 切换 */}
        <Tabs defaultValue="kline">
          <TabsList className="mb-6">
            <TabsTrigger value="kline">K线图</TabsTrigger>
            <TabsTrigger value="fundamental">基本面</TabsTrigger>
            <TabsTrigger value="technical">技术分析</TabsTrigger>
            <TabsTrigger value="sentiment">舆情分析</TabsTrigger>
            <TabsTrigger value="score">综合评分</TabsTrigger>
          </TabsList>

          {/* K线图 */}
          <TabsContent value="kline">
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardTitle>K线走势</CardTitle>
                  <div className="flex gap-2">
                    {(['1d', '1w', '1M'] as const).map((period) => (
                      <button
                        key={period}
                        onClick={() => setKlinePeriod(period)}
                        className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                          klinePeriod === period
                            ? 'bg-[#3b82f6] text-white'
                            : 'bg-[#0a0e1a] text-slate-400 hover:text-slate-200'
                        }`}
                      >
                        {period === '1d' ? '日线' : period === '1w' ? '周线' : '月线'}
                      </button>
                    ))}
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                {klineData.length > 0 ? (
                  <KLineChart data={klineData} height={400} />
                ) : (
                  <div className="h-[400px] flex items-center justify-center">
                    <p className="text-slate-400">暂无K线数据</p>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* 基本面 */}
          <TabsContent value="fundamental">
            {fundamentalData ? (
              <div className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>基本面雷达图</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <RadarChart
                      data={[
                        { name: '估值水平', value: Math.min(100, (50 / fundamentalData.pe_ratio) * 100), fullMark: 100 },
                        { name: '市净率', value: Math.min(100, (5 / fundamentalData.pb_ratio) * 100), fullMark: 100 },
                        { name: 'ROE', value: Math.min(100, fundamentalData.roe), fullMark: 100 },
                        { name: '增长率', value: Math.min(100, fundamentalData.revenue_growth * 3), fullMark: 100 },
                        { name: '利润率', value: Math.min(100, fundamentalData.profit_margin), fullMark: 100 },
                        { name: '负债率', value: Math.min(100, 100 - fundamentalData.debt_ratio), fullMark: 100 },
                      ]}
                    />
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>财务指标详情</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-3 gap-6">
                      <div>
                        <p className="text-sm text-slate-400 mb-1">市盈率 (PE)</p>
                        <p className="text-2xl font-bold text-slate-200">{fundamentalData.pe_ratio}</p>
                      </div>
                      <div>
                        <p className="text-sm text-slate-400 mb-1">市净率 (PB)</p>
                        <p className="text-2xl font-bold text-slate-200">{fundamentalData.pb_ratio}</p>
                      </div>
                      <div>
                        <p className="text-sm text-slate-400 mb-1">净资产收益率 (ROE)</p>
                        <p className="text-2xl font-bold text-emerald-500">{fundamentalData.roe}%</p>
                      </div>
                      <div>
                        <p className="text-sm text-slate-400 mb-1">营收增长率</p>
                        <p className="text-2xl font-bold text-emerald-500">{fundamentalData.revenue_growth}%</p>
                      </div>
                      <div>
                        <p className="text-sm text-slate-400 mb-1">净利润率</p>
                        <p className="text-2xl font-bold text-emerald-500">{fundamentalData.profit_margin}%</p>
                      </div>
                      <div>
                        <p className="text-sm text-slate-400 mb-1">资产负债率</p>
                        <p className="text-2xl font-bold text-slate-200">{fundamentalData.debt_ratio}%</p>
                      </div>
                      <div>
                        <p className="text-sm text-slate-400 mb-1">营业收入</p>
                        <p className="text-2xl font-bold text-slate-200">{fundamentalData.total_revenue}</p>
                      </div>
                      <div>
                        <p className="text-sm text-slate-400 mb-1">净利润</p>
                        <p className="text-2xl font-bold text-emerald-500">{fundamentalData.net_profit}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>
            ) : (
              <Card>
                <CardContent className="p-12 text-center">
                  <p className="text-slate-400">暂无基本面数据</p>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* 技术分析 */}
          <TabsContent value="technical">
            {technicalIndicators ? (
              <div className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>技术指标</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-6">
                    {/* MACD */}
                    <IndicatorChart
                      type="MACD"
                      data={klineData.slice(-30).map((k, i) => ({
                        date: k.date.slice(5),
                        DIF: technicalIndicators.MACD.DIF + (Math.random() - 0.5) * 5,
                        DEA: technicalIndicators.MACD.DEA + (Math.random() - 0.5) * 3,
                        MACD: technicalIndicators.MACD.MACD + (Math.random() - 0.5) * 2,
                      }))}
                    />

                    {/* RSI */}
                    <IndicatorChart
                      type="RSI"
                      data={klineData.slice(-30).map((k, i) => ({
                        date: k.date.slice(5),
                        RSI: 40 + Math.random() * 40,
                      }))}
                    />
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>技术信号</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {technicalSignals.map((signal, index) => (
                        <div
                          key={index}
                          className="flex items-start gap-3 p-4 rounded-lg bg-[#0a0e1a] border border-[#2a3150]"
                        >
                          <Badge
                            variant={signal.type === 'buy' ? 'default' : signal.type === 'sell' ? 'destructive' : 'secondary'}
                            className="mt-0.5"
                          >
                            {signal.type === 'buy' ? '买入' : signal.type === 'sell' ? '卖出' : '中性'}
                          </Badge>
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-1">
                              <span className="text-sm font-semibold text-slate-200">{signal.indicator}</span>
                              <span className="text-xs text-slate-500">
                                {signal.strength === 'strong' ? '强' : signal.strength === 'medium' ? '中' : '弱'}
                              </span>
                            </div>
                            <p className="text-sm text-slate-400">{signal.description}</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </div>
            ) : (
              <Card>
                <CardContent className="p-12 text-center">
                  <p className="text-slate-400">暂无技术分析数据</p>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* 舆情分析 */}
          <TabsContent value="sentiment">
            {sentimentData ? (
              <div className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>舆情趋势</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <LineChart
                      data={sentimentTrend}
                      dataKey="score"
                      xKey="date"
                      height={250}
                      color="#3b82f6"
                    />
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>舆情概览</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-6">
                    <div className="grid grid-cols-3 gap-6">
                      <div>
                        <p className="text-sm text-slate-400 mb-1">整体情绪</p>
                        <Badge
                          variant={sentimentData.overall_sentiment === 'positive' ? 'default' : sentimentData.overall_sentiment === 'negative' ? 'destructive' : 'secondary'}
                          className="text-lg px-4 py-1"
                        >
                          {sentimentData.overall_sentiment === 'positive' ? '正面' : sentimentData.overall_sentiment === 'negative' ? '负面' : '中性'}
                        </Badge>
                      </div>
                      <div>
                        <p className="text-sm text-slate-400 mb-1">舆情得分</p>
                        <p className="text-3xl font-bold text-[#3b82f6]">{sentimentData.sentiment_score.toFixed(1)}</p>
                      </div>
                      <div>
                        <p className="text-sm text-slate-400 mb-1">相关新闻</p>
                        <p className="text-3xl font-bold text-slate-200">{sentimentData.news_count}</p>
                      </div>
                    </div>

                    <div>
                      <p className="text-sm text-slate-400 mb-3">关键主题</p>
                      <div className="flex flex-wrap gap-2">
                        {sentimentData.key_topics.map((topic, index) => (
                          <Badge key={index} variant="outline" className="text-sm">
                            {topic}
                          </Badge>
                        ))}
                      </div>
                    </div>

                    <div>
                      <p className="text-sm text-slate-400 mb-3">舆情摘要</p>
                      <p className="text-slate-300 leading-relaxed">{sentimentData.summary}</p>
                    </div>
                  </CardContent>
                </Card>
              </div>
            ) : (
              <Card>
                <CardContent className="p-12 text-center">
                  <p className="text-slate-400">暂无舆情数据</p>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* 综合评分 */}
          <TabsContent value="score">
            {compositeScores ? (
              <Card>
                <CardHeader>
                  <CardTitle>AI综合评分</CardTitle>
                </CardHeader>
                <CardContent className="space-y-8">
                  {/* 综合得分 */}
                  <div className="text-center p-8 bg-[#0a0e1a] rounded-lg border border-[#2a3150]">
                    <p className="text-sm text-slate-400 mb-2">综合得分</p>
                    <p className="text-6xl font-bold text-[#3b82f6] mb-2">
                      {compositeScores.composite_score.toFixed(1)}
                    </p>
                    <p className="text-slate-400">满分 100 分</p>
                  </div>

                  {/* 分项评分 */}
                  <div className="space-y-6">
                    <div>
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-medium text-slate-300">基本面得分</span>
                        <span className="text-lg font-bold text-emerald-500">{compositeScores.fundamental_score.toFixed(1)}</span>
                      </div>
                      <div className="w-full h-3 bg-[#0a0e1a] rounded-full overflow-hidden">
                        <div
                          className="h-full bg-gradient-to-r from-emerald-600 to-emerald-400 rounded-full transition-all duration-500"
                          style={{ width: `${compositeScores.fundamental_score}%` }}
                        />
                      </div>
                    </div>

                    <div>
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-medium text-slate-300">技术面得分</span>
                        <span className="text-lg font-bold text-[#3b82f6]">{compositeScores.technical_score.toFixed(1)}</span>
                      </div>
                      <div className="w-full h-3 bg-[#0a0e1a] rounded-full overflow-hidden">
                        <div
                          className="h-full bg-gradient-to-r from-blue-600 to-blue-400 rounded-full transition-all duration-500"
                          style={{ width: `${compositeScores.technical_score}%` }}
                        />
                      </div>
                    </div>

                    <div>
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-medium text-slate-300">舆情得分</span>
                        <span className="text-lg font-bold text-[#f59e0b]">{compositeScores.sentiment_score.toFixed(1)}</span>
                      </div>
                      <div className="w-full h-3 bg-[#0a0e1a] rounded-full overflow-hidden">
                        <div
                          className="h-full bg-gradient-to-r from-amber-600 to-amber-400 rounded-full transition-all duration-500"
                          style={{ width: `${compositeScores.sentiment_score}%` }}
                        />
                      </div>
                    </div>
                  </div>

                  {/* 评分原因 */}
                  <div className="pt-6 border-t border-[#2a3150]">
                    <p className="text-sm font-medium text-slate-300 mb-4">评分依据</p>
                    <div className="space-y-3">
                      {compositeScores.reasons.map((reason: string, index: number) => (
                        <div key={index} className="flex items-start gap-3">
                          <div className="w-6 h-6 rounded-full bg-[#3b82f6]/20 flex items-center justify-center flex-shrink-0 mt-0.5">
                            <span className="text-xs text-[#3b82f6] font-bold">{index + 1}</span>
                          </div>
                          <p className="text-slate-300 leading-relaxed">{reason}</p>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* 免责声明 */}
                  <div className="pt-6 border-t border-[#2a3150]">
                    <p className="text-xs text-slate-500 text-center">
                      * 以上评分仅供参考，不构成投资建议，投资有风险，入市需谨慎
                    </p>
                  </div>
                </CardContent>
              </Card>
            ) : (
              <Card>
                <CardContent className="p-12 text-center">
                  <p className="text-slate-400">暂无评分数据</p>
                </CardContent>
              </Card>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}
