from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from datetime import datetime, timedelta
import logging

from app.database import get_db
from app.models.sentiment import SentimentAnalysis

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/sentiment", tags=["sentiment"])


@router.get("/{symbol}")
def get_sentiment(
    symbol: str,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    获取股票情绪分析
    
    返回最新的情绪分析结果
    """
    try:
        # 获取最新的情绪分析
        sentiment = db.query(SentimentAnalysis).filter(
            SentimentAnalysis.symbol == symbol
        ).order_by(SentimentAnalysis.analysis_date.desc()).first()
        
        if not sentiment:
            raise HTTPException(status_code=404, detail=f"未找到股票{symbol}的情绪分析数据")
        
        return {
            'symbol': symbol,
            'analysis_date': str(sentiment.analysis_date),
            'period_days': sentiment.period_days,
            'overall_sentiment': sentiment.overall_sentiment,
            'sentiment_score': sentiment.sentiment_score,
            'news_count': sentiment.news_count,
            'positive_count': sentiment.positive_count,
            'neutral_count': sentiment.neutral_count,
            'negative_count': sentiment.negative_count,
            'key_topics': sentiment.key_topics or [],
            'summary': sentiment.summary
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取情绪分析失败[{symbol}]: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取情绪分析失败: {str(e)}")


@router.get("/trend/{symbol}")
def get_sentiment_trend(
    symbol: str,
    days: int = Query(30, ge=7, le=90, description="获取天数"),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    获取情绪趋势
    
    返回一段时间内的情绪变化趋势
    """
    try:
        # 计算日期范围
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)
        
        # 查询情绪分析历史
        sentiments = db.query(SentimentAnalysis).filter(
            SentimentAnalysis.symbol == symbol,
            SentimentAnalysis.analysis_date >= start_date,
            SentimentAnalysis.analysis_date <= end_date
        ).order_by(SentimentAnalysis.analysis_date).all()
        
        if not sentiments:
            raise HTTPException(status_code=404, detail=f"未找到股票{symbol}的情绪趋势数据")
        
        # 转换为响应格式
        data = []
        for sent in sentiments:
            data.append({
                'date': str(sent.analysis_date),
                'sentiment': sent.overall_sentiment,
                'score': sent.sentiment_score,
                'news_count': sent.news_count
            })
        
        return {
            'symbol': symbol,
            'trend': data,
            'total_records': len(data)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取情绪趋势失败[{symbol}]: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取情绪趋势失败: {str(e)}")
