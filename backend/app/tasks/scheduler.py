from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import logging

from app.config import get_settings
from app.tasks.data_update import update_stock_list, update_market_data, update_technical_indicators
from app.tasks.score_calculation import calculate_all_scores

logger = logging.getLogger(__name__)

# 全局调度器实例
scheduler = None


def init_scheduler():
    """
    初始化任务调度器
    
    设置定时任务：
    - 每天18:00更新股票列表和行情数据
    - 每天18:30更新技术指标
    - 每天19:00计算综合评分
    """
    global scheduler
    
    if scheduler is not None:
        logger.warning("调度器已经初始化")
        return scheduler
    
    settings = get_settings()
    
    # 创建后台调度器
    scheduler = BackgroundScheduler()
    
    try:
        # 任务1: 每天18:00更新股票列表
        scheduler.add_job(
            func=update_stock_list,
            trigger=CronTrigger(hour=settings.DATA_UPDATE_HOUR, minute=0),
            id='update_stock_list',
            name='更新股票列表',
            replace_existing=True
        )
        logger.info(f"已添加定时任务：每天{settings.DATA_UPDATE_HOUR}:00更新股票列表")
        
        # 任务2: 每天18:10更新行情数据
        scheduler.add_job(
            func=update_market_data,
            trigger=CronTrigger(hour=settings.DATA_UPDATE_HOUR, minute=10),
            id='update_market_data',
            name='更新行情数据',
            replace_existing=True
        )
        logger.info(f"已添加定时任务：每天{settings.DATA_UPDATE_HOUR}:10更新行情数据")
        
        # 任务3: 每天18:30更新技术指标
        scheduler.add_job(
            func=update_technical_indicators,
            trigger=CronTrigger(hour=settings.DATA_UPDATE_HOUR, minute=30),
            id='update_technical_indicators',
            name='更新技术指标',
            replace_existing=True
        )
        logger.info(f"已添加定时任务：每天{settings.DATA_UPDATE_HOUR}:30更新技术指标")
        
        # 任务4: 每天19:00计算综合评分
        scheduler.add_job(
            func=calculate_all_scores,
            trigger=CronTrigger(hour=settings.SCORE_CALCULATION_HOUR, minute=0),
            id='calculate_all_scores',
            name='计算综合评分',
            replace_existing=True
        )
        logger.info(f"已添加定时任务：每天{settings.SCORE_CALCULATION_HOUR}:00计算综合评分")
        
        # 启动调度器
        scheduler.start()
        logger.info("任务调度器启动成功")
        
        return scheduler
        
    except Exception as e:
        logger.error(f"初始化调度器失败: {str(e)}")
        raise


def shutdown_scheduler():
    """关闭调度器"""
    global scheduler
    
    if scheduler is not None:
        scheduler.shutdown()
        logger.info("任务调度器已关闭")
        scheduler = None
