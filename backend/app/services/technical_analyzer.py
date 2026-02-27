import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging

from app.models.technical import TechnicalIndicator, TechnicalSignal
from app.models.market_data import MarketData
from app.core.exceptions import AnalysisError, InsufficientDataError
from app.core.constants import SignalType, SignalStrength, TECHNICAL_THRESHOLDS

logger = logging.getLogger(__name__)


class TechnicalAnalyzer:
    """技术面分析器"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def analyze(self, symbol: str, days: int = 60) -> Dict:
        """
        分析股票技术面并评分
        
        Args:
            symbol: 股票代码
            days: 分析天数
        
        Returns:
            {score: float, signals: list, details: dict}
        """
        try:
            # 获取技术指标数据
            indicators_df = self._fetch_indicators(symbol, days)
            
            if indicators_df.empty or len(indicators_df) < 20:
                raise InsufficientDataError(
                    f"技术指标数据不足",
                    symbol=symbol,
                    required_days=20
                )
            
            # 检测技术信号
            signals = self._detect_signals(indicators_df, symbol)
            
            # 计算技术评分
            score = self._calculate_score(indicators_df, signals)
            
            return {
                'score': score,
                'signals': signals,
                'details': self._get_indicator_summary(indicators_df)
            }
            
        except InsufficientDataError:
            raise
        except Exception as e:
            logger.error(f"技术分析失败[{symbol}]: {str(e)}")
            raise AnalysisError(f"技术分析失败: {str(e)}", symbol=symbol)
    
    def _fetch_indicators(self, symbol: str, days: int) -> pd.DataFrame:
        """从数据库获取技术指标"""
        cutoff_date = datetime.now().date() - timedelta(days=days)
        
        query = self.db.query(TechnicalIndicator).filter(
            TechnicalIndicator.symbol == symbol,
            TechnicalIndicator.date >= cutoff_date
        ).order_by(TechnicalIndicator.date)
        
        indicators = query.all()
        
        if not indicators:
            return pd.DataFrame()
        
        # 转换为DataFrame
        data = []
        for ind in indicators:
            data.append({
                'date': ind.date,
                'ma5': ind.ma5,
                'ma10': ind.ma10,
                'ma20': ind.ma20,
                'ma60': ind.ma60,
                'macd_dif': ind.macd_dif,
                'macd_dea': ind.macd_dea,
                'macd_bar': ind.macd_bar,
                'rsi6': ind.rsi6,
                'rsi12': ind.rsi12,
                'rsi24': ind.rsi24,
                'kdj_k': ind.kdj_k,
                'kdj_d': ind.kdj_d,
                'kdj_j': ind.kdj_j,
                'boll_upper': ind.boll_upper,
                'boll_mid': ind.boll_mid,
                'boll_lower': ind.boll_lower,
            })
        
        return pd.DataFrame(data)
    
    def _detect_signals(self, df: pd.DataFrame, symbol: str) -> List[Dict]:
        """检测技术信号"""
        signals = []
        
        if df.empty or len(df) < 2:
            return signals
        
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        # 均线交叉信号
        if pd.notna(latest['ma5']) and pd.notna(latest['ma20']):
            if prev['ma5'] <= prev['ma20'] and latest['ma5'] > latest['ma20']:
                signals.append({
                    'type': SignalType.MA_CROSS,
                    'indicator': 'MA5/MA20',
                    'description': 'MA5上穿MA20，金叉信号',
                    'strength': SignalStrength.BUY
                })
            elif prev['ma5'] >= prev['ma20'] and latest['ma5'] < latest['ma20']:
                signals.append({
                    'type': SignalType.MA_CROSS,
                    'indicator': 'MA5/MA20',
                    'description': 'MA5下穿MA20，死叉信号',
                    'strength': SignalStrength.SELL
                })
        
        # MACD信号
        if pd.notna(latest['macd_dif']) and pd.notna(latest['macd_dea']):
            if prev['macd_dif'] <= prev['macd_dea'] and latest['macd_dif'] > latest['macd_dea']:
                signals.append({
                    'type': SignalType.MACD_CROSS,
                    'indicator': 'MACD',
                    'description': 'MACD金叉',
                    'strength': SignalStrength.BUY
                })
            elif prev['macd_dif'] >= prev['macd_dea'] and latest['macd_dif'] < latest['macd_dea']:
                signals.append({
                    'type': SignalType.MACD_CROSS,
                    'indicator': 'MACD',
                    'description': 'MACD死叉',
                    'strength': SignalStrength.SELL
                })
        
        # RSI信号
        if pd.notna(latest['rsi12']):
            if latest['rsi12'] < TECHNICAL_THRESHOLDS['rsi_oversold']:
                signals.append({
                    'type': SignalType.RSI_EXTREME,
                    'indicator': 'RSI12',
                    'description': f'RSI超卖（{latest["rsi12"]:.2f}）',
                    'strength': SignalStrength.BUY
                })
            elif latest['rsi12'] > TECHNICAL_THRESHOLDS['rsi_overbought']:
                signals.append({
                    'type': SignalType.RSI_EXTREME,
                    'indicator': 'RSI12',
                    'description': f'RSI超买（{latest["rsi12"]:.2f}）',
                    'strength': SignalStrength.SELL
                })
        
        # KDJ信号
        if pd.notna(latest['kdj_k']) and pd.notna(latest['kdj_d']):
            if prev['kdj_k'] <= prev['kdj_d'] and latest['kdj_k'] > latest['kdj_d']:
                if latest['kdj_k'] < TECHNICAL_THRESHOLDS['kdj_oversold']:
                    signals.append({
                        'type': SignalType.KDJ_CROSS,
                        'indicator': 'KDJ',
                        'description': 'KDJ低位金叉',
                        'strength': SignalStrength.STRONG_BUY
                    })
                else:
                    signals.append({
                        'type': SignalType.KDJ_CROSS,
                        'indicator': 'KDJ',
                        'description': 'KDJ金叉',
                        'strength': SignalStrength.BUY
                    })
            elif prev['kdj_k'] >= prev['kdj_d'] and latest['kdj_k'] < latest['kdj_d']:
                if latest['kdj_k'] > TECHNICAL_THRESHOLDS['kdj_overbought']:
                    signals.append({
                        'type': SignalType.KDJ_CROSS,
                        'indicator': 'KDJ',
                        'description': 'KDJ高位死叉',
                        'strength': SignalStrength.STRONG_SELL
                    })
                else:
                    signals.append({
                        'type': SignalType.KDJ_CROSS,
                        'indicator': 'KDJ',
                        'description': 'KDJ死叉',
                        'strength': SignalStrength.SELL
                    })
        
        # 布林带突破信号
        if pd.notna(latest['boll_upper']) and pd.notna(latest['boll_lower']):
            # 需要获取价格数据
            market_data = self.db.query(MarketData).filter(
                MarketData.symbol == symbol,
                MarketData.date == latest['date']
            ).first()
            
            if market_data:
                close_price = market_data.close
                if close_price > latest['boll_upper']:
                    signals.append({
                        'type': SignalType.BOLL_BREAK,
                        'indicator': 'BOLL',
                        'description': '突破布林带上轨',
                        'strength': SignalStrength.BUY
                    })
                elif close_price < latest['boll_lower']:
                    signals.append({
                        'type': SignalType.BOLL_BREAK,
                        'indicator': 'BOLL',
                        'description': '跌破布林带下轨',
                        'strength': SignalStrength.SELL
                    })
        
        return signals
    
    def _calculate_score(self, df: pd.DataFrame, signals: List[Dict]) -> float:
        """计算技术评分"""
        if df.empty:
            return 50.0
        
        score = 50.0  # 基础分
        
        # 根据信号调整分数
        for signal in signals:
            strength = signal['strength']
            if strength == SignalStrength.STRONG_BUY:
                score += 15
            elif strength == SignalStrength.BUY:
                score += 8
            elif strength == SignalStrength.SELL:
                score -= 8
            elif strength == SignalStrength.STRONG_SELL:
                score -= 15
        
        # 根据趋势调整分数
        latest = df.iloc[-1]
        
        # 均线多头排列加分
        if (pd.notna(latest['ma5']) and pd.notna(latest['ma10']) and 
            pd.notna(latest['ma20']) and pd.notna(latest['ma60'])):
            if (latest['ma5'] > latest['ma10'] > latest['ma20'] > latest['ma60']):
                score += 10  # 多头排列
            elif (latest['ma5'] < latest['ma10'] < latest['ma20'] < latest['ma60']):
                score -= 10  # 空头排列
        
        # MACD在0轴上方加分
        if pd.notna(latest['macd_dif']) and latest['macd_dif'] > 0:
            score += 5
        elif pd.notna(latest['macd_dif']) and latest['macd_dif'] < 0:
            score -= 5
        
        # 限制在0-100范围
        score = max(0, min(100, score))
        
        return round(score, 2)
    
    def _get_indicator_summary(self, df: pd.DataFrame) -> Dict:
        """获取指标摘要"""
        if df.empty:
            return {}
        
        latest = df.iloc[-1]
        
        return {
            'ma5': round(latest['ma5'], 2) if pd.notna(latest['ma5']) else None,
            'ma20': round(latest['ma20'], 2) if pd.notna(latest['ma20']) else None,
            'macd_dif': round(latest['macd_dif'], 4) if pd.notna(latest['macd_dif']) else None,
            'rsi12': round(latest['rsi12'], 2) if pd.notna(latest['rsi12']) else None,
            'kdj_k': round(latest['kdj_k'], 2) if pd.notna(latest['kdj_k']) else None,
        }
