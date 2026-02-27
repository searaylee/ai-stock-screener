import httpx
import re
from typing import List, Dict, Optional
import logging

from app.core.exceptions import DataFetchError

logger = logging.getLogger(__name__)


def get_realtime_quotes(symbols: List[str]) -> List[Dict]:
    """
    通过新浪财经接口获取实时行情
    
    Args:
        symbols: 股票代码列表（需要带市场前缀，如sh600000, sz000001, hk00700, gb_aapl）
    
    Returns:
        实时行情数据列表
    
    Raises:
        DataFetchError: 数据获取失败
    """
    if not symbols:
        return []
    
    try:
        # 构建请求URL
        symbol_str = ",".join(symbols)
        url = f"http://hq.sinajs.cn/list={symbol_str}"
        
        # 发起HTTP请求
        with httpx.Client(timeout=10.0) as client:
            response = client.get(url)
            response.raise_for_status()
        
        # 解析返回数据
        quotes = []
        lines = response.text.strip().split('\n')
        
        for line in lines:
            if not line or '=""' in line:
                continue
            
            # 解析格式：var hq_str_sh600000="xxx,xxx,xxx,...";
            match = re.match(r'var hq_str_([^=]+)="([^"]+)"', line)
            if not match:
                continue
            
            symbol = match.group(1)
            data = match.group(2).split(',')
            
            if len(data) < 32:  # 数据不完整
                continue
            
            try:
                # 解析A股/港股数据格式
                if symbol.startswith('sh') or symbol.startswith('sz'):
                    # A股数据格式
                    quote = parse_cn_quote(symbol, data)
                elif symbol.startswith('hk'):
                    # 港股数据格式
                    quote = parse_hk_quote(symbol, data)
                elif symbol.startswith('gb_'):
                    # 美股数据格式
                    quote = parse_us_quote(symbol, data)
                else:
                    continue
                
                if quote:
                    quotes.append(quote)
                    
            except Exception as e:
                logger.warning(f"解析股票{symbol}实时数据失败: {str(e)}")
                continue
        
        logger.info(f"成功获取{len(quotes)}只股票实时行情")
        return quotes
        
    except httpx.HTTPError as e:
        logger.error(f"获取实时行情HTTP错误: {str(e)}")
        raise DataFetchError(f"获取实时行情失败: {str(e)}", source="sina")
    except Exception as e:
        logger.error(f"获取实时行情失败: {str(e)}")
        raise DataFetchError(f"获取实时行情失败: {str(e)}", source="sina")


def parse_cn_quote(symbol: str, data: List[str]) -> Optional[Dict]:
    """
    解析A股实时行情数据
    
    数据格式（共32个字段）：
    0: 股票名称
    1: 今日开盘价
    2: 昨日收盘价
    3: 当前价格
    4: 今日最高价
    5: 今日最低价
    ...
    8: 成交量（股）
    9: 成交额（元）
    ...
    30: 日期
    31: 时间
    """
    try:
        name = data[0]
        open_price = float(data[1])
        close_price = float(data[2])  # 昨收
        current = float(data[3])
        high = float(data[4])
        low = float(data[5])
        volume = int(float(data[8]))
        amount = float(data[9])
        date = data[30]
        time = data[31]
        
        # 计算涨跌
        change = current - close_price
        change_percent = (change / close_price * 100) if close_price > 0 else 0
        
        # 去除市场前缀
        clean_symbol = symbol[2:] if len(symbol) > 2 else symbol
        
        return {
            'symbol': clean_symbol,
            'name': name,
            'current': current,
            'open': open_price,
            'high': high,
            'low': low,
            'close': close_price,
            'volume': volume,
            'amount': amount,
            'change': change,
            'change_percent': round(change_percent, 2),
            'time': f"{date} {time}"
        }
    except (ValueError, IndexError) as e:
        logger.warning(f"解析A股{symbol}数据失败: {str(e)}")
        return None


def parse_hk_quote(symbol: str, data: List[str]) -> Optional[Dict]:
    """
    解析港股实时行情数据
    
    港股数据格式与A股类似但略有不同
    """
    try:
        name = data[1]
        open_price = float(data[2])
        close_price = float(data[3])  # 昨收
        current = float(data[6])
        high = float(data[4])
        low = float(data[5])
        volume = int(float(data[12])) if len(data) > 12 else 0
        amount = float(data[11]) if len(data) > 11 else 0
        
        # 计算涨跌
        change = current - close_price
        change_percent = (change / close_price * 100) if close_price > 0 else 0
        
        # 去除hk前缀
        clean_symbol = symbol[2:] if len(symbol) > 2 else symbol
        
        return {
            'symbol': clean_symbol,
            'name': name,
            'current': current,
            'open': open_price,
            'high': high,
            'low': low,
            'close': close_price,
            'volume': volume,
            'amount': amount,
            'change': change,
            'change_percent': round(change_percent, 2),
            'time': data[17] if len(data) > 17 else ''
        }
    except (ValueError, IndexError) as e:
        logger.warning(f"解析港股{symbol}数据失败: {str(e)}")
        return None


def parse_us_quote(symbol: str, data: List[str]) -> Optional[Dict]:
    """
    解析美股实时行情数据
    """
    try:
        name = data[0]
        current = float(data[1])
        open_price = float(data[5])
        high = float(data[6])
        low = float(data[7])
        close_price = float(data[26])  # 昨收
        volume = int(float(data[10])) if len(data) > 10 else 0
        
        # 计算涨跌
        change = current - close_price
        change_percent = (change / close_price * 100) if close_price > 0 else 0
        
        # 去除gb_前缀
        clean_symbol = symbol[3:] if symbol.startswith('gb_') else symbol
        
        return {
            'symbol': clean_symbol,
            'name': name,
            'current': current,
            'open': open_price,
            'high': high,
            'low': low,
            'close': close_price,
            'volume': volume,
            'amount': 0,  # 美股数据中无成交额
            'change': change,
            'change_percent': round(change_percent, 2),
            'time': data[3] if len(data) > 3 else ''
        }
    except (ValueError, IndexError) as e:
        logger.warning(f"解析美股{symbol}数据失败: {str(e)}")
        return None


def convert_symbol_to_sina_format(symbol: str, market: str) -> str:
    """
    将股票代码转换为新浪格式
    
    Args:
        symbol: 股票代码
        market: 市场类型（CN/HK/US）
    
    Returns:
        新浪格式的股票代码
    """
    if market == "CN":
        # A股：sh开头（上海）、sz开头（深圳）
        if symbol.startswith('6'):
            return f"sh{symbol}"
        else:
            return f"sz{symbol}"
    elif market == "HK":
        # 港股：hk开头
        return f"hk{symbol}"
    elif market == "US":
        # 美股：gb_开头
        return f"gb_{symbol.lower()}"
    else:
        return symbol
