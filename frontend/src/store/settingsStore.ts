import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface SettingsState {
  // 市场偏好
  market: 'US' | 'HK' | 'CN';
  setMarket: (market: 'US' | 'HK' | 'CN') => void;

  // 策略权重
  weights: {
    fundamental: number;
    technical: number;
    sentiment: number;
  };
  setWeights: (weights: { fundamental: number; technical: number; sentiment: number }) => void;

  // 主题
  theme: 'light' | 'dark';
  setTheme: (theme: 'light' | 'dark') => void;

  // 收藏股票
  favorites: string[];
  addFavorite: (symbol: string) => void;
  removeFavorite: (symbol: string) => void;
  isFavorite: (symbol: string) => boolean;
}

export const useSettingsStore = create<SettingsState>()(
  persist(
    (set, get) => ({
      // 默认值
      market: 'US',
      weights: {
        fundamental: 0.4,
        technical: 0.3,
        sentiment: 0.3,
      },
      theme: 'dark',
      favorites: [],

      // Actions
      setMarket: (market) => set({ market }),

      setWeights: (weights) => set({ weights }),

      setTheme: (theme) => set({ theme }),

      addFavorite: (symbol) =>
        set((state) => ({
          favorites: state.favorites.includes(symbol)
            ? state.favorites
            : [...state.favorites, symbol],
        })),

      removeFavorite: (symbol) =>
        set((state) => ({
          favorites: state.favorites.filter((s) => s !== symbol),
        })),

      isFavorite: (symbol) => get().favorites.includes(symbol),
    }),
    {
      name: 'stock-screener-settings',
    }
  )
);
