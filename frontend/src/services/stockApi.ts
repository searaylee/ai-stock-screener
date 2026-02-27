import api from './api';
import type { Stock, KlineData, TechnicalIndicators, TechnicalSignal, SentimentData } from '@/types/stock';

export const stockApi = {
  // 获取股票列表
  getStocks: async (market?: string): Promise<Stock[]> => {
    const params = market ? { market } : {};
    return api.get('/stocks', { params });
  },

  // 获取单个股票详情
  getStock: async (symbol: string): Promise<Stock> => {
    return api.get(`/stocks/${symbol}`);
  },

  // 获取实时行情
  getRealtimeQuotes: async (symbols: string[]): Promise<Record<string, any>> => {
    return api.post('/stocks/realtime', { symbols });
  },

  // 获取K线数据
  getKlineData: async (
    symbol: string,
    period: string = '1d',
    start_date?: string,
    end_date?: string
  ): Promise<KlineData[]> => {
    return api.get(`/stocks/${symbol}/kline`, {
      params: { period, start_date, end_date },
    });
  },

  // 获取市场概览
  getMarketOverview: async (market: string): Promise<any> => {
    return api.get(`/stocks/market/${market}/overview`);
  },

  // 获取基本面数据
  getFundamental: async (symbol: string): Promise<any> => {
    return api.get(`/stocks/${symbol}/fundamental`);
  },

  // 获取技术指标
  getTechnicalIndicators: async (symbol: string): Promise<TechnicalIndicators> => {
    return api.get(`/stocks/${symbol}/technical/indicators`);
  },

  // 获取技术信号
  getTechnicalSignals: async (symbol: string): Promise<TechnicalSignal[]> => {
    return api.get(`/stocks/${symbol}/technical/signals`);
  },

  // 获取情绪数据
  getSentiment: async (symbol: string): Promise<SentimentData> => {
    return api.get(`/stocks/${symbol}/sentiment`);
  },

  // 获取情绪趋势
  getSentimentTrend: async (symbol: string, days: number = 30): Promise<any> => {
    return api.get(`/stocks/${symbol}/sentiment/trend`, { params: { days } });
  },
};
