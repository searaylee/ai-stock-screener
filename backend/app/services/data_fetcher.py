import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import logging

from app.core.exceptions import DataFetchError
from app.core.constants import MarketType

logger = logging.getLogger(__name__)


def fetch_cn_stock_list() -> pd.DataFrame:
    """
    获取A股股票列表
    
    Returns:
        股票列表DataFrame，包含：代码、名称、行业等信息
    
    Raises:
        DataFetchError: 数据获取失败
    """
    try:
        # 使用akshare获取A股实时行情
        df = ak.stock_zh_a_spot_em()
        
        if df is None or df.empty:
            raise DataFetchError("A股列表数据为空", source="akshare")
        
        # 规范化列名
        df_normalized = pd.DataFrame({
            'symbol': df['代码'].astype(str),
            'name': df['名称'].astype(str),
            'market': 'CN',
            'industry': df.get('行业', None),
            'sector': df.get('板块', None),
            'listing_date': None,  # akshare此接口不包含上市日期
            'is_active': True
        })
        
        logger.info(f"成功获取{len(df_normalized)}只A股股票")
        return df_normalized
        
    except Exception as e:
        logger.error(f"获取A股列表失败: {str(e)}")
        raise DataFetchError(f"获取A股列表失败: {str(e)}", source="akshare")


def fetch_hk_stock_list() -> pd.DataFrame:
    """
    获取港股股票列表
    
    Returns:
        股票列表DataFrame
    
    Raises:
        DataFetchError: 数据获取失败
    """
    try:
        # 使用akshare获取港股实时行情
        df = ak.stock_hk_spot_em()
        
        if df is None or df.empty:
            raise DataFetchError("港股列表数据为空", source="akshare")
        
        # 规范化列名
        df_normalized = pd.DataFrame({
            'symbol': df['代码'].astype(str),
            'name': df['名称'].astype(str),
            'market': 'HK',
            'industry': df.get('行业', None),
            'sector': df.get('板块', None),
            'listing_date': None,
            'is_active': True
        })
        
        logger.info(f"成功获取{len(df_normalized)}只港股股票")
        return df_normalized
        
    except Exception as e:
        logger.error(f"获取港股列表失败: {str(e)}")
        raise DataFetchError(f"获取港股列表失败: {str(e)}", source="akshare")


def fetch_us_stock_list() -> pd.DataFrame:
    """
    获取美股股票列表
    
    Returns:
        股票列表DataFrame
    
    Raises:
        DataFetchError: 数据获取失败
    """
    try:
        # 使用akshare获取美股实时行情
        df = ak.stock_us_spot_em()
        
        if df is None or df.empty:
            raise DataFetchError("美股列表数据为空", source="akshare")
        
        # 规范化列名
        df_normalized = pd.DataFrame({
            'symbol': df['代码'].astype(str),
            'name': df['名称'].astype(str),
            'market': 'US',
            'industry': df.get('行业', None),
            'sector': df.get('板块', None),
            'listing_date': None,
            'is_active': True
        })
        
        logger.info(f"成功获取{len(df_normalized)}只美股股票")
        return df_normalized
        
    except Exception as e:
        logger.error(f"获取美股列表失败: {str(e)}")
        raise DataFetchError(f"获取美股列表失败: {str(e)}", source="akshare")


def fetch_stock_history(
    symbol: str,
    market: str,
    period: str = "daily",
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> pd.DataFrame:
    """
    获取股票历史行情数据
    
    Args:
        symbol: 股票代码
        market: 市场类型（CN/HK/US）
        period: 周期（daily/weekly/monthly）
        start_date: 开始日期（格式：YYYYMMDD）
        end_date: 结束日期（格式：YYYYMMDD）
    
    Returns:
        K线数据DataFrame
    
    Raises:
        DataFetchError: 数据获取失败
    """
    try:
        # 默认时间范围：最近1年
        if not end_date:
            end_date = datetime.now().strftime("%Y%m%d")
        if not start_date:
            start_date = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")
        
        df = None
        
        if market == MarketType.CN:
            # A股历史数据
            df = ak.stock_zh_a_hist(symbol=symbol, period=period, start_date=start_date, 
                                   end_date=end_date, adjust="qfq")
        elif market == MarketType.HK:
            # 港股历史数据
            df = ak.stock_hk_hist(symbol=symbol, period=period, start_date=start_date, 
                                 end_date=end_date, adjust="qfq")
        elif market == MarketType.US:
            # 美股历史数据
            df = ak.stock_us_hist(symbol=symbol, period=period, start_date=start_date, 
                                 end_date=end_date, adjust="qfq")
        else:
            raise DataFetchError(f"不支持的市场类型: {market}", source="akshare")
        
        if df is None or df.empty:
            raise DataFetchError(f"股票{symbol}历史数据为空", source="akshare")
        
        # 规范化列名
        df_normalized = pd.DataFrame({
            'date': pd.to_datetime(df['日期']),
            'open': df['开盘'].astype(float),
            'high': df['最高'].astype(float),
            'low': df['最低'].astype(float),
            'close': df['收盘'].astype(float),
            'volume': df['成交量'].astype(float),
            'amount': df.get('成交额', 0).astype(float),
            'change_percent': df.get('涨跌幅', 0).astype(float),
            'turnover_rate': df.get('换手率', 0).astype(float),
        })
        
        df_normalized['symbol'] = symbol
        
        logger.info(f"成功获取股票{symbol}历史数据，共{len(df_normalized)}条")
        return df_normalized
        
    except Exception as e:
        logger.error(f"获取股票{symbol}历史数据失败: {str(e)}")
        raise DataFetchError(f"获取股票{symbol}历史数据失败: {str(e)}", source="akshare")


def fetch_stock_news(symbol: str, market: str = "CN") -> List[Dict]:
    """
    获取股票新闻
    
    Args:
        symbol: 股票代码
        market: 市场类型
    
    Returns:
        新闻列表
    
    Raises:
        DataFetchError: 数据获取失败
    """
    try:
        news_list = []
        
        if market == MarketType.CN:
            # 获取A股新闻（使用东方财富新闻）
            try:
                df = ak.stock_news_em(symbol=symbol)
                if df is not None and not df.empty:
                    for _, row in df.head(20).iterrows():  # 最多取20条
                        news_list.append({
                            'title': row.get('新闻标题', ''),
                            'content': row.get('新闻内容', ''),
                            'publish_time': row.get('发布时间', ''),
                            'source': row.get('文章来源', '东方财富')
                        })
            except Exception as e:
                logger.warning(f"获取A股新闻失败: {str(e)}")
        
        # 如果没有获取到新闻，返回空列表
        if not news_list:
            logger.warning(f"未能获取股票{symbol}的新闻数据")
            return []
        
        logger.info(f"成功获取股票{symbol}新闻{len(news_list)}条")
        return news_list
        
    except Exception as e:
        logger.error(f"获取股票{symbol}新闻失败: {str(e)}")
        # 新闻获取失败不抛出异常，返回空列表
        return []


def fetch_stock_fundamental(symbol: str, market: str = "CN") -> Optional[Dict]:
    """
    获取股票基本面数据
    
    Args:
        symbol: 股票代码
        market: 市场类型
    
    Returns:
        基本面数据字典
    
    Raises:
        DataFetchError: 数据获取失败
    """
    try:
        if market == MarketType.CN:
            # 获取A股财务指标
            df = ak.stock_financial_analysis_indicator(symbol=symbol)
            
            if df is None or df.empty:
                raise DataFetchError(f"股票{symbol}基本面数据为空", source="akshare")
            
            # 取最新一期数据
            latest = df.iloc[-1]
            
            fundamental_data = {
                'symbol': symbol,
                'period': pd.to_datetime(latest.get('日期', datetime.now())),
                'period_type': 'quarterly',
                'pe_ratio': float(latest.get('市盈率', 0)) if pd.notna(latest.get('市盈率')) else None,
                'pb_ratio': float(latest.get('市净率', 0)) if pd.notna(latest.get('市净率')) else None,
                'roe': float(latest.get('净资产收益率', 0)) if pd.notna(latest.get('净资产收益率')) else None,
                'roa': float(latest.get('总资产收益率', 0)) if pd.notna(latest.get('总资产收益率')) else None,
                'revenue_growth': float(latest.get('营业收入增长率', 0)) if pd.notna(latest.get('营业收入增长率')) else None,
                'net_profit_margin': float(latest.get('销售净利率', 0)) if pd.notna(latest.get('销售净利率')) else None,
                'gross_margin': float(latest.get('销售毛利率', 0)) if pd.notna(latest.get('销售毛利率')) else None,
                'debt_to_equity': float(latest.get('资产负债率', 0)) if pd.notna(latest.get('资产负债率')) else None,
            }
            
            logger.info(f"成功获取股票{symbol}基本面数据")
            return fundamental_data
        
        else:
            # 港股和美股暂不支持
            logger.warning(f"市场{market}暂不支持基本面数据获取")
            return None
            
    except Exception as e:
        logger.error(f"获取股票{symbol}基本面数据失败: {str(e)}")
        return None
