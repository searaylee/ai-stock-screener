export interface Stock {
  symbol: string;
  name: string;
  market: 'US' | 'HK' | 'CN';
  industry: string;
  current_price?: number;
  change_percent?: number;
}

export interface KlineData {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface TechnicalIndicators {
  MA: Record<string, number>;
  MACD: { DIF: number; DEA: number; MACD: number };
  RSI: Record<string, number>;
  KDJ: { K: number; D: number; J: number };
  BOLL: { UPPER: number; MID: number; LOWER: number };
}

export interface TechnicalSignal {
  type: string;
  indicator: string;
  description: string;
  strength: 'strong' | 'medium' | 'weak';
}

export interface SentimentData {
  symbol: string;
  overall_sentiment: 'positive' | 'neutral' | 'negative';
  sentiment_score: number;
  news_count: number;
  key_topics: string[];
  summary: string;
}

export interface CompositeScore {
  fundamental_score: number;
  technical_score: number;
  sentiment_score: number;
  composite_score: number;
}
