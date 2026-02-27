export interface RangeCriteria {
  min: number;
  max: number;
}

export interface FundamentalStrategy {
  enabled: boolean;
  weight: number;
  criteria: {
    pe_ratio?: RangeCriteria;
    pb_ratio?: RangeCriteria;
    roe?: RangeCriteria;
    revenue_growth?: RangeCriteria;
  };
}

export interface TechnicalStrategy {
  enabled: boolean;
  weight: number;
  signals: string[];
}

export interface SentimentStrategy {
  enabled: boolean;
  weight: number;
  min_score: number;
}

export interface ScreenerRequest {
  market: 'US' | 'HK' | 'CN';
  strategies: {
    fundamental: FundamentalStrategy;
    technical: TechnicalStrategy;
    sentiment: SentimentStrategy;
  };
  top_n: number;
  industry_neutral: boolean;
}

export interface ScreenerResult {
  rank: number;
  symbol: string;
  name: string;
  industry: string;
  composite_score: number;
  scores: {
    fundamental: number;
    technical: number;
    sentiment: number;
  };
  current_price: number;
  change_percent: number;
  reason: string;
}

export interface ScreenerResponse {
  request_id: string;
  market: string;
  execution_time: string;
  total_candidates: number;
  filtered_count: number;
  results: ScreenerResult[];
}
