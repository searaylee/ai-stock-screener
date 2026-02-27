from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import logging

from app.database import get_db
from app.schemas.screener import ScreenerRequest, ScreenerResponse, ScreenerHistoryResponse, ScreenerHistoryItem
from app.services.screener_service import ScreenerService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/screener", tags=["screener"])


@router.post("/run", response_model=ScreenerResponse)
def run_screener(
    request: ScreenerRequest,
    db: Session = Depends(get_db)
):
    """
    执行选股
    
    根据配置的策略筛选并评分股票
    """
    try:
        logger.info(f"收到选股请求，市场：{request.market}")
        
        # 创建选股服务
        screener_service = ScreenerService(db)
        
        # 执行选股
        result = screener_service.run_screener(request)
        
        logger.info(f"选股完成，返回{len(result.results)}个结果")
        return result
        
    except Exception as e:
        logger.error(f"执行选股失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"执行选股失败: {str(e)}")


@router.get("/history", response_model=ScreenerHistoryResponse)
def get_screener_history(
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    获取选股历史记录
    
    Args:
        limit: 返回记录数量（默认20）
    """
    try:
        screener_service = ScreenerService(db)
        history_list = screener_service.get_history(limit)
        
        items = [
            ScreenerHistoryItem(
                request_id=h.request_id,
                market=h.market,
                execution_time=h.execution_time,
                filtered_count=h.filtered_count
            )
            for h in history_list
        ]
        
        return ScreenerHistoryResponse(
            total=len(items),
            items=items
        )
        
    except Exception as e:
        logger.error(f"获取选股历史失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取选股历史失败: {str(e)}")
