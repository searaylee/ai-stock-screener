import pandas as pd
import pandas_ta as ta
from typing import List, Optional


def calculate_ma(df: pd.DataFrame, periods: List[int] = [5, 10, 20, 60]) -> pd.DataFrame:
    """
    计算移动平均线
    
    Args:
        df: 包含'close'列的DataFrame
        periods: MA周期列表
    
    Returns:
        包含MA指标的DataFrame
    """
    result = df.copy()
    for period in periods:
        result[f'ma{period}'] = ta.sma(df['close'], length=period)
    return result


def calculate_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
    """
    计算MACD指标
    
    Args:
        df: 包含'close'列的DataFrame
        fast: 快线周期
        slow: 慢线周期
        signal: 信号线周期
    
    Returns:
        包含MACD指标的DataFrame
    """
    result = df.copy()
    macd = ta.macd(df['close'], fast=fast, slow=slow, signal=signal)
    
    if macd is not None and not macd.empty:
        result['macd_dif'] = macd[f'MACD_{fast}_{slow}_{signal}']
        result['macd_dea'] = macd[f'MACDs_{fast}_{slow}_{signal}']
        result['macd_bar'] = macd[f'MACDh_{fast}_{slow}_{signal}']
    else:
        result['macd_dif'] = None
        result['macd_dea'] = None
        result['macd_bar'] = None
    
    return result


def calculate_rsi(df: pd.DataFrame, periods: List[int] = [6, 12, 24]) -> pd.DataFrame:
    """
    计算RSI指标
    
    Args:
        df: 包含'close'列的DataFrame
        periods: RSI周期列表
    
    Returns:
        包含RSI指标的DataFrame
    """
    result = df.copy()
    for period in periods:
        rsi = ta.rsi(df['close'], length=period)
        result[f'rsi{period}'] = rsi
    return result


def calculate_kdj(df: pd.DataFrame, n: int = 9, m1: int = 3, m2: int = 3) -> pd.DataFrame:
    """
    计算KDJ指标
    
    Args:
        df: 包含'high', 'low', 'close'列的DataFrame
        n: KDJ周期
        m1: K值平滑参数
        m2: D值平滑参数
    
    Returns:
        包含KDJ指标的DataFrame
    """
    result = df.copy()
    
    # 使用pandas_ta的stoch指标（类似KDJ）
    stoch = ta.stoch(df['high'], df['low'], df['close'], k=n, d=m1, smooth_k=m2)
    
    if stoch is not None and not stoch.empty:
        result['kdj_k'] = stoch[f'STOCHk_{n}_{m1}_{m2}']
        result['kdj_d'] = stoch[f'STOCHd_{n}_{m1}_{m2}']
        # J = 3K - 2D
        result['kdj_j'] = 3 * result['kdj_k'] - 2 * result['kdj_d']
    else:
        result['kdj_k'] = None
        result['kdj_d'] = None
        result['kdj_j'] = None
    
    return result


def calculate_bollinger(df: pd.DataFrame, length: int = 20, std: float = 2.0) -> pd.DataFrame:
    """
    计算布林带指标
    
    Args:
        df: 包含'close'列的DataFrame
        length: 周期
        std: 标准差倍数
    
    Returns:
        包含布林带指标的DataFrame
    """
    result = df.copy()
    bbands = ta.bbands(df['close'], length=length, std=std)
    
    if bbands is not None and not bbands.empty:
        result['boll_upper'] = bbands[f'BBU_{length}_{std}']
        result['boll_mid'] = bbands[f'BBM_{length}_{std}']
        result['boll_lower'] = bbands[f'BBL_{length}_{std}']
    else:
        result['boll_upper'] = None
        result['boll_mid'] = None
        result['boll_lower'] = None
    
    return result


def calculate_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    计算所有技术指标
    
    Args:
        df: 包含OHLC数据的DataFrame，必须包含：open, high, low, close, volume
    
    Returns:
        包含所有技术指标的DataFrame
    """
    if df.empty or len(df) < 60:
        # 数据不足，返回空指标
        return df
    
    result = df.copy()
    
    # 均线
    result = calculate_ma(result, periods=[5, 10, 20, 60])
    
    # MACD
    result = calculate_macd(result)
    
    # RSI
    result = calculate_rsi(result, periods=[6, 12, 24])
    
    # KDJ
    result = calculate_kdj(result)
    
    # 布林带
    result = calculate_bollinger(result)
    
    return result
