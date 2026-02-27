from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from app.database import get_db
from app.models.market_data import MarketData
from app.models.stock import Stock
from app.schemas.market import KlineResponse, KlineData, RealtimeQuote, MarketOverviewResponse
from app.services.sina_realtime import get_realtime_quotes, convert_symbol_to_sina_format

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/market", tags=["market"])


@router.get("/realtime", response_model=List[RealtimeQuote])
def get_realtime(
    symbols: str = Query(..., description="股票代码列表，逗号分隔"),
    market: str = Query("CN", description="市场类型"),
    db: Session = Depends(get_db)
):
    """
    获取实时行情
    
    Args:
        symbols: 股票代码，用逗号分隔，如："600000,000001"
        market: 市场类型（CN/HK/US）
    """
    try:
        symbol_list = [s.strip() for s in symbols.split(',') if s.strip()]
        
        if not symbol_list:
            raise HTTPException(status_code=400, detail="股票代码不能为空")
        
        # 转换为新浪格式
        sina_symbols = [convert_symbol_to_sina_format(s, market) for s in symbol_list]
        
        # 获取实时行情
        quotes = get_realtime_quotes(sina_symbols)
        
        return quotes
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取实时行情失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取实时行情失败: {str(e)}")


@router.get("/kline/{symbol}", response_model=KlineResponse)
def get_kline(
    symbol: str,
    days: int = Query(60, ge=1, le=365, description="获取天数"),
    db: Session = Depends(get_db)
):
    """
    获取K线数据
    
    Args:
        symbol: 股票代码
        days: 获取天数（默认60天）
    """
    try:
        # 计算日期范围
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)
        
        # 查询数据
        kline_data = db.query(MarketData).filter(
            MarketData.symbol == symbol,
            MarketData.date >= start_date,
            MarketData.date <= end_date
        ).order_by(MarketData.date).all()
        
        if not kline_data:
            raise HTTPException(status_code=404, detail=f"未找到股票{symbol}的K线数据")
        
        # 转换为响应格式
        data_list = [KlineData.model_validate(kd) for kd in kline_data]
        
        return KlineResponse(
            symbol=symbol,
            data=data_list
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取K线数据失败[{symbol}]: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取K线数据失败: {str(e)}")


@router.get("/overview", response_model=MarketOverviewResponse)
def get_market_overview(
    market: str = Query("CN", description="市场类型"),
    db: Session = Depends(get_db)
):
    """
    获取市场概览
    
    包含涨跌统计、成交额等信息
    """
    try:
        # 获取今日数据
        today = datetime.now().date()
        
        # 查询该市场所有股票的最新数据
        stocks = db.query(Stock).filter(
            Stock.market == market,
            Stock.is_active == True
        ).all()
        
        total_stocks = len(stocks)
        
        if total_stocks == 0:
            raise HTTPException(status_code=404, detail=f"市场{market}无数据")
        
        # 获取今日行情数据
        market_data_list = db.query(MarketData).filter(
            MarketData.date == today
        ).all()
        
        # 统计
        gainers = 0
        losers = 0
        unchanged = 0
        total_volume = 0
        total_amount = 0
        change_sum = 0
        
        for md in market_data_list:
            if md.change_percent:
                if md.change_percent > 0:
                    gainers += 1
                elif md.change_percent < 0:
                    losers += 1
                else:
                    unchanged += 1
                change_sum += md.change_percent
            
            if md.volume:
                total_volume += md.volume
            if md.amount:
                total_amount += md.amount
        
        avg_change = change_sum / len(market_data_list) if market_data_list else 0
        
        # 获取涨幅榜和跌幅榜（TOP 5）
        top_gainers_data = db.query(MarketData).filter(
            MarketData.date == today
        ).order_by(MarketData.change_percent.desc()).limit(5).all()
        
        top_losers_data = db.query(MarketData).filter(
            MarketData.date == today
        ).order_by(MarketData.change_percent.asc()).limit(5).all()
        
        # 转换为RealtimeQuote格式（简化版）
        def to_quote(md: MarketData) -> RealtimeQuote:
            stock = db.query(Stock).filter(Stock.symbol == md.symbol).first()
            return RealtimeQuote(
                symbol=md.symbol,
                name=stock.name if stock else md.symbol,
                current=md.close,
                open=md.open,
                high=md.high,
                low=md.low,
                close=md.close,
                volume=md.volume or 0,
                amount=md.amount or 0,
                change=md.close * (md.change_percent / 100) if md.change_percent else 0,
                change_percent=md.change_percent or 0,
                time=str(md.date)
            )
        
        top_gainers = [to_quote(md) for md in top_gainers_data]
        top_losers = [to_quote(md) for md in top_losers_data]
        
        return MarketOverviewResponse(
            market=market,
            total_stocks=total_stocks,
            gainers=gainers,
            losers=losers,
            unchanged=unchanged,
            avg_change_percent=round(avg_change, 2),
            total_volume=total_volume,
            total_amount=total_amount,
            top_gainers=top_gainers,
            top_losers=top_losers
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取市场概览失败[{market}]: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取市场概览失败: {str(e)}")
