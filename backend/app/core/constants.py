from enum import Enum


class MarketType(str, Enum):
    """市场类型"""
    US = "US"  # 美股
    HK = "HK"  # 港股
    CN = "CN"  # A股


class SignalType(str, Enum):
    """技术信号类型"""
    MA_CROSS = "ma_cross"  # 均线交叉
    MACD_CROSS = "macd_cross"  # MACD交叉
    RSI_EXTREME = "rsi_extreme"  # RSI极值
    KDJ_CROSS = "kdj_cross"  # KDJ交叉
    BOLL_BREAK = "boll_break"  # 布林带突破
    VOLUME_SURGE = "volume_surge"  # 成交量激增
    PRICE_BREAK = "price_break"  # 价格突破


class SignalStrength(str, Enum):
    """信号强度"""
    STRONG_BUY = "strong_buy"  # 强烈买入
    BUY = "buy"  # 买入
    NEUTRAL = "neutral"  # 中性
    SELL = "sell"  # 卖出
    STRONG_SELL = "strong_sell"  # 强烈卖出


class PeriodType(str, Enum):
    """财报周期类型"""
    ANNUAL = "annual"  # 年报
    QUARTERLY = "quarterly"  # 季报


# 默认因子权重
DEFAULT_WEIGHTS = {
    "fundamental": 0.4,  # 基本面权重40%
    "technical": 0.3,    # 技术面权重30%
    "sentiment": 0.3     # 情绪面权重30%
}

# 基本面指标权重
FUNDAMENTAL_FACTOR_WEIGHTS = {
    "pe_ratio": -0.15,      # 市盈率（越低越好）
    "pb_ratio": -0.10,      # 市净率（越低越好）
    "roe": 0.20,            # 净资产收益率（越高越好）
    "roa": 0.10,            # 总资产收益率（越高越好）
    "revenue_growth": 0.15, # 营收增长率（越高越好）
    "net_profit_margin": 0.15,  # 净利润率（越高越好）
    "gross_margin": 0.10,   # 毛利率（越高越好）
    "debt_to_equity": -0.05 # 资产负债率（越低越好）
}

# 技术指标阈值
TECHNICAL_THRESHOLDS = {
    "rsi_oversold": 30,     # RSI超卖阈值
    "rsi_overbought": 70,   # RSI超买阈值
    "kdj_oversold": 20,     # KDJ超卖阈值
    "kdj_overbought": 80,   # KDJ超买阈值
    "volume_surge_ratio": 2.0  # 成交量激增倍数
}

# 情绪分析关键词
SENTIMENT_KEYWORDS = {
    "positive": [
        "增长", "盈利", "突破", "创新", "利好", "上涨", "收购", "合作", 
        "领先", "优势", "扩张", "成功", "业绩", "分红", "回购"
    ],
    "negative": [
        "下跌", "亏损", "风险", "诉讼", "调查", "暂停", "裁员", "违规",
        "处罚", "债务", "减值", "预亏", "停牌", "退市", "危机"
    ]
}

# DeepSeek模型配置
DEEPSEEK_MODEL = "deepseek-chat"
DEEPSEEK_MAX_TOKENS = 2000
DEEPSEEK_TEMPERATURE = 0.7
