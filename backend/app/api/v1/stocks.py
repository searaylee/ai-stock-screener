from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
import logging

from app.database import get_db
from app.models.stock import Stock
from app.schemas.stock import StockResponse, StockListResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/stocks", tags=["stocks"])


@router.get("", response_model=StockListResponse)
def get_stocks(
    market: Optional[str] = Query(None, description="市场类型筛选：US/HK/CN"),
    search: Optional[str] = Query(None, description="搜索关键词（代码或名称）"),
    industry: Optional[str] = Query(None, description="行业筛选"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
):
    """
    获取股票列表（分页）
    
    支持市场筛选、关键词搜索和行业筛选
    """
    try:
        # 构建查询
        query = db.query(Stock).filter(Stock.is_active == True)
        
        # 市场筛选
        if market:
            query = query.filter(Stock.market == market.upper())
        
        # 行业筛选
        if industry:
            query = query.filter(Stock.industry == industry)
        
        # 关键词搜索（代码或名称）
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                (Stock.symbol.like(search_pattern)) | 
                (Stock.name.like(search_pattern))
            )
        
        # 计算总数
        total = query.count()
        
        # 分页
        offset = (page - 1) * page_size
        stocks = query.order_by(Stock.symbol).offset(offset).limit(page_size).all()
        
        return StockListResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=[StockResponse.model_validate(s) for s in stocks]
        )
        
    except Exception as e:
        logger.error(f"获取股票列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取股票列表失败: {str(e)}")


@router.get("/{symbol}", response_model=StockResponse)
def get_stock_detail(
    symbol: str,
    db: Session = Depends(get_db)
):
    """
    获取单个股票详情
    """
    try:
        stock = db.query(Stock).filter(Stock.symbol == symbol).first()
        
        if not stock:
            raise HTTPException(status_code=404, detail=f"股票{symbol}不存在")
        
        return StockResponse.model_validate(stock)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取股票详情失败[{symbol}]: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取股票详情失败: {str(e)}")
