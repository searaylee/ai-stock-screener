import logging
from datetime import date

from app.database import SessionLocal
from app.models.stock import Stock
from app.services.scoring_engine import ScoringEngine
from app.core.constants import DEFAULT_WEIGHTS

logger = logging.getLogger(__name__)


def calculate_all_scores():
    """
    批量计算所有股票的综合评分
    
    每天定时执行，为所有活跃股票计算综合评分
    """
    db = SessionLocal()
    
    try:
        logger.info("开始计算综合评分...")
        
        # 创建评分引擎
        scoring_engine = ScoringEngine(db)
        
        # 获取所有活跃股票
        stocks = db.query(Stock).filter(Stock.is_active == True).all()
        
        total = len(stocks)
        success_count = 0
        fail_count = 0
        
        for i, stock in enumerate(stocks, 1):
            try:
                # 计算综合评分
                result = scoring_engine.calculate_composite_score(
                    symbol=stock.symbol,
                    market=stock.market,
                    weights=DEFAULT_WEIGHTS
                )
                
                success_count += 1
                
                # 每100只股票记录一次进度
                if i % 100 == 0:
                    logger.info(f"评分进度: {i}/{total} ({i/total*100:.1f}%)")
                
            except Exception as e:
                fail_count += 1
                logger.warning(f"计算评分失败[{stock.symbol}]: {str(e)}")
        
        logger.info(f"综合评分计算完成，成功{success_count}只，失败{fail_count}只")
        
        # 更新排名
        _update_rankings(db)
        
    except Exception as e:
        logger.error(f"计算综合评分任务失败: {str(e)}")
    finally:
        db.close()


def _update_rankings(db):
    """更新排名"""
    try:
        from app.models.score import CompositeScore
        from sqlalchemy import func
        
        logger.info("开始更新排名...")
        
        # 获取今天的所有评分，按分数降序
        today = date.today()
        
        scores = db.query(CompositeScore).filter(
            CompositeScore.calculation_date == today
        ).order_by(CompositeScore.composite_score.desc()).all()
        
        # 更新排名
        for rank, score in enumerate(scores, 1):
            score.rank = rank
        
        db.commit()
        logger.info(f"排名更新完成，共{len(scores)}只股票")
        
    except Exception as e:
        logger.error(f"更新排名失败: {str(e)}")
        db.rollback()
