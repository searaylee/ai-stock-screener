from pydantic import BaseModel, Field
from datetime import date
from typing import List, Optional


class KlineData(BaseModel):
    """K线数据Schema"""
    date: date = Field(..., description="交易日期")
    open: float = Field(..., description="开盘价")
    high: float = Field(..., description="最高价")
    low: float = Field(..., description="最低价")
    close: float = Field(..., description="收盘价")
    volume: int = Field(..., description="成交量")
    amount: Optional[float] = Field(None, description="成交额")
    change_percent: Optional[float] = Field(None, description="涨跌幅(%)")
    turnover_rate: Optional[float] = Field(None, description="换手率(%)")
    
    class Config:
        from_attributes = True


class KlineResponse(BaseModel):
    """K线响应Schema"""
    symbol: str = Field(..., description="股票代码")
    data: List[KlineData] = Field(..., description="K线数据列表")


class RealtimeQuote(BaseModel):
    """实时行情Schema"""
    symbol: str = Field(..., description="股票代码")
    name: str = Field(..., description="股票名称")
    current: float = Field(..., description="当前价格")
    open: float = Field(..., description="今日开盘价")
    high: float = Field(..., description="今日最高价")
    low: float = Field(..., description="今日最低价")
    close: float = Field(..., description="昨日收盘价")
    volume: int = Field(..., description="成交量")
    amount: float = Field(..., description="成交额")
    change: float = Field(..., description="涨跌额")
    change_percent: float = Field(..., description="涨跌幅(%)")
    time: str = Field(..., description="行情时间")


class MarketOverviewResponse(BaseModel):
    """市场概览响应Schema"""
    market: str = Field(..., description="市场类型")
    total_stocks: int = Field(..., description="股票总数")
    gainers: int = Field(..., description="上涨数量")
    losers: int = Field(..., description="下跌数量")
    unchanged: int = Field(..., description="平盘数量")
    avg_change_percent: float = Field(..., description="平均涨跌幅(%)")
    total_volume: int = Field(..., description="总成交量")
    total_amount: float = Field(..., description="总成交额")
    top_gainers: List[RealtimeQuote] = Field([], description="涨幅榜前5")
    top_losers: List[RealtimeQuote] = Field([], description="跌幅榜前5")
