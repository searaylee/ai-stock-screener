import pandas as pd
import numpy as np
from typing import Union


def zscore_normalize(series: pd.Series) -> pd.Series:
    """
    Z-Score标准化
    
    Args:
        series: 待标准化的数据序列
    
    Returns:
        标准化后的序列
    """
    if series.empty or series.isna().all():
        return series
    
    # 去除NaN
    clean_series = series.dropna()
    
    if len(clean_series) == 0:
        return series
    
    mean = clean_series.mean()
    std = clean_series.std()
    
    # 避免除以0
    if std == 0 or pd.isna(std):
        return pd.Series(0, index=series.index)
    
    normalized = (series - mean) / std
    return normalized


def min_max_normalize(series: pd.Series, min_val: float = 0, max_val: float = 100) -> pd.Series:
    """
    Min-Max归一化到指定范围
    
    Args:
        series: 待归一化的数据序列
        min_val: 目标最小值
        max_val: 目标最大值
    
    Returns:
        归一化后的序列
    """
    if series.empty or series.isna().all():
        return series
    
    # 去除NaN
    clean_series = series.dropna()
    
    if len(clean_series) == 0:
        return series
    
    data_min = clean_series.min()
    data_max = clean_series.max()
    
    # 避免除以0
    if data_max == data_min:
        return pd.Series((min_val + max_val) / 2, index=series.index)
    
    # 归一化到[min_val, max_val]
    normalized = ((series - data_min) / (data_max - data_min)) * (max_val - min_val) + min_val
    return normalized


def rank_normalize(series: pd.Series, min_val: float = 0, max_val: float = 100) -> pd.Series:
    """
    百分位排名标准化
    
    Args:
        series: 待标准化的数据序列
        min_val: 目标最小值
        max_val: 目标最大值
    
    Returns:
        标准化后的序列
    """
    if series.empty or series.isna().all():
        return series
    
    # 计算百分位排名
    ranks = series.rank(pct=True)
    
    # 映射到目标范围
    normalized = ranks * (max_val - min_val) + min_val
    return normalized


def winsorize(series: pd.Series, lower: float = 0.05, upper: float = 0.95) -> pd.Series:
    """
    缩尾处理（去除极端值）
    
    Args:
        series: 待处理的数据序列
        lower: 下限百分位（如0.05表示5%）
        upper: 上限百分位（如0.95表示95%）
    
    Returns:
        处理后的序列
    """
    if series.empty or series.isna().all():
        return series
    
    clean_series = series.dropna()
    
    if len(clean_series) == 0:
        return series
    
    lower_bound = clean_series.quantile(lower)
    upper_bound = clean_series.quantile(upper)
    
    result = series.clip(lower=lower_bound, upper=upper_bound)
    return result
