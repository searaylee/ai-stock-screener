import pandas as pd
import numpy as np
from typing import Union


def industry_neutralize(df: pd.DataFrame, factor_col: str, industry_col: str = 'industry') -> pd.Series:
    """
    行业中性化处理
    对每个行业内部的因子值进行Z-Score标准化
    
    Args:
        df: 包含因子和行业列的DataFrame
        factor_col: 因子列名
        industry_col: 行业列名
    
    Returns:
        行业中性化后的因子序列
    """
    if df.empty:
        return pd.Series(dtype=float)
    
    if factor_col not in df.columns:
        raise ValueError(f"因子列'{factor_col}'不存在")
    
    if industry_col not in df.columns:
        raise ValueError(f"行业列'{industry_col}'不存在")
    
    # 复制数据
    result = pd.Series(index=df.index, dtype=float)
    
    # 按行业分组进行标准化
    for industry, group in df.groupby(industry_col):
        if industry is None or pd.isna(industry):
            # 无行业信息的股票，使用全市场标准化
            factor_values = group[factor_col]
            mean = df[factor_col].mean()
            std = df[factor_col].std()
        else:
            # 有行业信息，行业内标准化
            factor_values = group[factor_col]
            mean = factor_values.mean()
            std = factor_values.std()
        
        # 标准化
        if std != 0 and not pd.isna(std):
            neutralized = (factor_values - mean) / std
        else:
            neutralized = pd.Series(0, index=factor_values.index)
        
        result.loc[group.index] = neutralized
    
    return result


def cross_sectional_neutralize(df: pd.DataFrame, factor_cols: list, group_col: str) -> pd.DataFrame:
    """
    横截面中性化（多因子版本）
    对多个因子在分组内进行标准化
    
    Args:
        df: 包含因子和分组列的DataFrame
        factor_cols: 因子列名列表
        group_col: 分组列名（如行业、板块等）
    
    Returns:
        中性化后的DataFrame
    """
    if df.empty:
        return df
    
    result = df.copy()
    
    for factor_col in factor_cols:
        if factor_col not in df.columns:
            continue
        
        result[f'{factor_col}_neutral'] = industry_neutralize(df, factor_col, group_col)
    
    return result


def market_cap_neutralize(df: pd.DataFrame, factor_col: str, market_cap_col: str = 'market_cap', 
                          bins: int = 5) -> pd.Series:
    """
    市值中性化
    按市值分组进行中性化处理
    
    Args:
        df: 包含因子和市值列的DataFrame
        factor_col: 因子列名
        market_cap_col: 市值列名
        bins: 市值分组数量
    
    Returns:
        市值中性化后的因子序列
    """
    if df.empty:
        return pd.Series(dtype=float)
    
    if factor_col not in df.columns or market_cap_col not in df.columns:
        # 列不存在，返回原值
        return df[factor_col] if factor_col in df.columns else pd.Series(dtype=float)
    
    # 按市值分组
    df = df.copy()
    df['market_cap_group'] = pd.qcut(df[market_cap_col], q=bins, labels=False, duplicates='drop')
    
    # 按市值组标准化
    result = industry_neutralize(df, factor_col, 'market_cap_group')
    
    return result
