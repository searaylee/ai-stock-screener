from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime, timedelta
import logging

from app.database import get_db
from app.models.technical import TechnicalIndicator, TechnicalSignal

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/technical", tags=["technical"])


@router.get("/{symbol}/indicators")
def get_technical_indicators(
    symbol: str,
    days: int = Query(60, ge=1, le=365, description="获取天数"),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    获取技术指标
    
    返回指定股票的技术指标数据
    """
    try:
        # 计算日期范围
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)
        
        # 查询技术指标
        indicators = db.query(TechnicalIndicator).filter(
            TechnicalIndicator.symbol == symbol,
            TechnicalIndicator.date >= start_date,
            TechnicalIndicator.date <= end_date
        ).order_by(TechnicalIndicator.date).all()
        
        if not indicators:
            raise HTTPException(status_code=404, detail=f"未找到股票{symbol}的技术指标数据")
        
        # 转换为响应格式
        data = []
        for ind in indicators:
            data.append({
                'date': str(ind.date),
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
        
        return {
            'symbol': symbol,
            'data': data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取技术指标失败[{symbol}]: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取技术指标失败: {str(e)}")


@router.get("/{symbol}/signals")
def get_technical_signals(
    symbol: str,
    days: int = Query(30, ge=1, le=90, description="获取天数"),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    获取技术信号
    
    返回指定股票的技术信号
    """
    try:
        # 计算日期范围
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)
        
        # 查询技术信号
        signals = db.query(TechnicalSignal).filter(
            TechnicalSignal.symbol == symbol,
            TechnicalSignal.date >= start_date,
            TechnicalSignal.date <= end_date
        ).order_by(TechnicalSignal.date.desc()).all()
        
        # 转换为响应格式
        data = []
        for sig in signals:
            data.append({
                'date': str(sig.date),
                'signal_type': sig.signal_type,
                'indicator': sig.indicator,
                'description': sig.description,
                'strength': sig.strength
            })
        
        return {
            'symbol': symbol,
            'signals': data,
            'total': len(data)
        }
        
    except Exception as e:
        logger.error(f"获取技术信号失败[{symbol}]: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取技术信号失败: {str(e)}")
