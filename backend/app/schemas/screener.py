from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import date


class FundamentalCriteria(BaseModel):
    """基本面筛选条件"""
    min_pe_ratio: Optional[float] = Field(None, description="最小市盈率")
    max_pe_ratio: Optional[float] = Field(None, description="最大市盈率")
    min_pb_ratio: Optional[float] = Field(None, description="最小市净率")
    max_pb_ratio: Optional[float] = Field(None, description="最大市净率")
    min_roe: Optional[float] = Field(None, description="最小ROE(%)")
    min_revenue_growth: Optional[float] = Field(None, description="最小营收增长率(%)")
    min_net_profit_margin: Optional[float] = Field(None, description="最小净利润率(%)")
    max_debt_to_equity: Optional[float] = Field(None, description="最大资产负债率(%)")
    industry_neutral: bool = Field(False, description="是否行业中性化")


class TechnicalConfig(BaseModel):
    """技术面配置"""
    enable_ma_cross: bool = Field(True, description="启用均线交叉信号")
    enable_macd: bool = Field(True, description="启用MACD信号")
    enable_rsi: bool = Field(True, description="启用RSI信号")
    enable_kdj: bool = Field(True, description="启用KDJ信号")
    enable_bollinger: bool = Field(True, description="启用布林带信号")
    min_signal_strength: str = Field("neutral", description="最小信号强度")


class SentimentConfig(BaseModel):
    """情绪面配置"""
    period_days: int = Field(7, ge=1, le=30, description="分析周期天数")
    min_sentiment_score: Optional[float] = Field(None, ge=0, le=100, description="最小情绪分数")
    exclude_negative: bool = Field(False, description="排除负面情绪")


class ScreenerRequest(BaseModel):
    """选股请求Schema"""
    market: str = Field(..., description="市场类型：US/HK/CN")
    
    # 策略配置
    fundamental: Optional[FundamentalCriteria] = Field(None, description="基本面筛选条件")
    technical: Optional[TechnicalConfig] = Field(None, description="技术面配置")
    sentiment: Optional[SentimentConfig] = Field(None, description="情绪面配置")
    
    # 权重配置
    weights: Dict[str, float] = Field(
        {"fundamental": 0.4, "technical": 0.3, "sentiment": 0.3},
        description="评分权重"
    )
    
    # 结果配置
    top_n: int = Field(20, ge=1, le=100, description="返回前N个结果")
    min_composite_score: Optional[float] = Field(None, ge=0, le=100, description="最小综合评分")


class ScreenerResultItem(BaseModel):
    """选股结果项"""
    rank: int = Field(..., description="排名")
    symbol: str = Field(..., description="股票代码")
    name: str = Field(..., description="股票名称")
    industry: Optional[str] = Field(None, description="所属行业")
    
    # 评分
    fundamental_score: Optional[float] = Field(None, description="基本面评分")
    technical_score: Optional[float] = Field(None, description="技术面评分")
    sentiment_score: Optional[float] = Field(None, description="情绪面评分")
    composite_score: float = Field(..., description="综合评分")
    
    # 评分理由
    reason: Optional[str] = Field(None, description="评分理由")
    
    # 最新行情
    latest_price: Optional[float] = Field(None, description="最新价格")
    change_percent: Optional[float] = Field(None, description="涨跌幅(%)")


class ScreenerResponse(BaseModel):
    """选股响应Schema"""
    request_id: str = Field(..., description="请求ID")
    market: str = Field(..., description="市场类型")
    execution_date: date = Field(..., description="执行日期")
    
    # 统计信息
    total_candidates: int = Field(..., description="候选股票总数")
    filtered_count: int = Field(..., description="筛选后数量")
    
    # 结果
    results: List[ScreenerResultItem] = Field(..., description="筛选结果")
    
    # 配置
    config: ScreenerRequest = Field(..., description="筛选配置")


class ScreenerHistoryItem(BaseModel):
    """选股历史项"""
    request_id: str = Field(..., description="请求ID")
    market: str = Field(..., description="市场类型")
    execution_time: date = Field(..., description="执行时间")
    filtered_count: int = Field(..., description="筛选结果数量")
    
    class Config:
        from_attributes = True


class ScreenerHistoryResponse(BaseModel):
    """选股历史响应"""
    total: int = Field(..., description="历史记录总数")
    items: List[ScreenerHistoryItem] = Field(..., description="历史记录列表")
