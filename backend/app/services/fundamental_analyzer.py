import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from typing import Dict, List, Optional
import logging

from app.models.fundamental import Fundamental
from app.models.stock import Stock
from app.core.exceptions import AnalysisError, InsufficientDataError
from app.core.constants import FUNDAMENTAL_FACTOR_WEIGHTS
from app.utils.normalizer import zscore_normalize, min_max_normalize
from app.utils.industry_neutral import industry_neutralize
from app.schemas.screener import FundamentalCriteria

logger = logging.getLogger(__name__)


class FundamentalAnalyzer:
    """基本面分析器"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def analyze(
        self,
        symbols: List[str],
        criteria: Optional[FundamentalCriteria] = None
    ) -> Dict[str, Dict]:
        """
        分析股票基本面并评分
        
        Args:
            symbols: 股票代码列表
            criteria: 筛选条件
        
        Returns:
            {symbol: {score: float, details: dict}}
        """
        if not symbols:
            return {}
        
        try:
            # 获取基本面数据
            fundamentals_df = self._fetch_fundamentals(symbols)
            
            if fundamentals_df.empty:
                logger.warning("未获取到任何基本面数据")
                return {}
            
            # 应用筛选条件
            if criteria:
                fundamentals_df = self._apply_criteria(fundamentals_df, criteria)
            
            if fundamentals_df.empty:
                logger.info("应用筛选条件后无符合条件的股票")
                return {}
            
            # 计算评分
            scores = self._calculate_scores(fundamentals_df, criteria)
            
            return scores
            
        except Exception as e:
            logger.error(f"基本面分析失败: {str(e)}")
            raise AnalysisError(f"基本面分析失败: {str(e)}")
    
    def _fetch_fundamentals(self, symbols: List[str]) -> pd.DataFrame:
        """从数据库获取基本面数据"""
        # 获取每个股票的最新基本面数据
        query = self.db.query(Fundamental, Stock).join(
            Stock, Fundamental.symbol == Stock.symbol
        ).filter(
            Fundamental.symbol.in_(symbols)
        )
        
        # 按期间降序，每个股票取最新一条
        subquery = self.db.query(
            Fundamental.symbol,
            func.max(Fundamental.period).label('max_period')
        ).filter(
            Fundamental.symbol.in_(symbols)
        ).group_by(Fundamental.symbol).subquery()
        
        from sqlalchemy import func
        query = self.db.query(Fundamental, Stock).join(
            Stock, Fundamental.symbol == Stock.symbol
        ).join(
            subquery,
            (Fundamental.symbol == subquery.c.symbol) &
            (Fundamental.period == subquery.c.max_period)
        )
        
        results = query.all()
        
        if not results:
            return pd.DataFrame()
        
        # 转换为DataFrame
        data = []
        for fundamental, stock in results:
            data.append({
                'symbol': fundamental.symbol,
                'industry': stock.industry,
                'pe_ratio': fundamental.pe_ratio,
                'pb_ratio': fundamental.pb_ratio,
                'roe': fundamental.roe,
                'roa': fundamental.roa,
                'revenue_growth': fundamental.revenue_growth,
                'net_profit_margin': fundamental.net_profit_margin,
                'gross_margin': fundamental.gross_margin,
                'debt_to_equity': fundamental.debt_to_equity,
            })
        
        return pd.DataFrame(data)
    
    def _apply_criteria(self, df: pd.DataFrame, criteria: FundamentalCriteria) -> pd.DataFrame:
        """应用筛选条件"""
        result = df.copy()
        
        # PE筛选
        if criteria.min_pe_ratio is not None:
            result = result[result['pe_ratio'] >= criteria.min_pe_ratio]
        if criteria.max_pe_ratio is not None:
            result = result[result['pe_ratio'] <= criteria.max_pe_ratio]
        
        # PB筛选
        if criteria.min_pb_ratio is not None:
            result = result[result['pb_ratio'] >= criteria.min_pb_ratio]
        if criteria.max_pb_ratio is not None:
            result = result[result['pb_ratio'] <= criteria.max_pb_ratio]
        
        # ROE筛选
        if criteria.min_roe is not None:
            result = result[result['roe'] >= criteria.min_roe]
        
        # 营收增长率筛选
        if criteria.min_revenue_growth is not None:
            result = result[result['revenue_growth'] >= criteria.min_revenue_growth]
        
        # 净利润率筛选
        if criteria.min_net_profit_margin is not None:
            result = result[result['net_profit_margin'] >= criteria.min_net_profit_margin]
        
        # 资产负债率筛选
        if criteria.max_debt_to_equity is not None:
            result = result[result['debt_to_equity'] <= criteria.max_debt_to_equity]
        
        return result
    
    def _calculate_scores(
        self,
        df: pd.DataFrame,
        criteria: Optional[FundamentalCriteria] = None
    ) -> Dict[str, Dict]:
        """计算基本面评分"""
        if df.empty:
            return {}
        
        result_df = df.copy()
        scores = {}
        
        # 对每个因子进行标准化
        for factor, weight in FUNDAMENTAL_FACTOR_WEIGHTS.items():
            if factor not in result_df.columns:
                continue
            
            # 去除空值
            valid_data = result_df[factor].dropna()
            if len(valid_data) == 0:
                continue
            
            # 行业中性化（如果启用）
            if criteria and criteria.industry_neutral and 'industry' in result_df.columns:
                # 行业中性化
                neutralized = industry_neutralize(result_df, factor, 'industry')
                # 再进行归一化到0-100
                result_df[f'{factor}_score'] = min_max_normalize(neutralized, 0, 100)
            else:
                # 直接Z-Score标准化后归一化
                normalized = zscore_normalize(result_df[factor])
                result_df[f'{factor}_score'] = min_max_normalize(normalized, 0, 100)
        
        # 加权计算综合得分
        for idx, row in result_df.iterrows():
            symbol = row['symbol']
            total_score = 0
            total_weight = 0
            factor_scores = {}
            
            for factor, weight in FUNDAMENTAL_FACTOR_WEIGHTS.items():
                score_col = f'{factor}_score'
                if score_col in result_df.columns and pd.notna(row[score_col]):
                    # 对于负向指标（PE、PB、负债率），取反
                    if weight < 0:
                        factor_score = 100 - row[score_col]
                        actual_weight = abs(weight)
                    else:
                        factor_score = row[score_col]
                        actual_weight = weight
                    
                    total_score += factor_score * actual_weight
                    total_weight += actual_weight
                    factor_scores[factor] = round(factor_score, 2)
            
            # 归一化到0-100
            final_score = (total_score / total_weight) if total_weight > 0 else 50
            final_score = max(0, min(100, final_score))
            
            scores[symbol] = {
                'score': round(final_score, 2),
                'details': factor_scores
            }
        
        return scores
