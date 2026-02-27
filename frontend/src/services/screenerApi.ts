import api from './api';
import type { ScreenerRequest, ScreenerResponse } from '@/types/screener';

export const screenerApi = {
  // 运行筛选器
  runScreener: async (request: ScreenerRequest): Promise<ScreenerResponse> => {
    return api.post('/screener/run', request);
  },

  // 获取筛选历史
  getScreenerHistory: async (limit: number = 10): Promise<ScreenerResponse[]> => {
    return api.get('/screener/history', { params: { limit } });
  },
};
