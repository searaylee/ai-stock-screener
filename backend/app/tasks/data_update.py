import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.stock import Stock
from app.models.market_data import MarketData
from app.models.technical import TechnicalIndicator, TechnicalSignal
from app.services.data_fetcher import (
    fetch_cn_stock_list,
    fetch_hk_stock_list,
    fetch_us_stock_list,
    fetch_stock_history
)
from app.utils.indicators import calculate_all_indicators
from app.core.constants import MarketType

logger = logging.getLogger(__name__)


def update_stock_list():
    """
    更新股票列表
    
    从akshare获取最新的股票列表并更新到数据库
    """
    db = SessionLocal()
    
    try:
        logger.info("开始更新股票列表...")
        
        # 更新A股列表
        try:
            cn_stocks = fetch_cn_stock_list()
            _update_stocks_to_db(db, cn_stocks, MarketType.CN)
            logger.info(f"A股列表更新完成，共{len(cn_stocks)}只")
        except Exception as e:
            logger.error(f"更新A股列表失败: {str(e)}")
        
        # 更新港股列表
        try:
            hk_stocks = fetch_hk_stock_list()
            _update_stocks_to_db(db, hk_stocks, MarketType.HK)
            logger.info(f"港股列表更新完成，共{len(hk_stocks)}只")
        except Exception as e:
            logger.error(f"更新港股列表失败: {str(e)}")
        
        # 更新美股列表
        try:
            us_stocks = fetch_us_stock_list()
            _update_stocks_to_db(db, us_stocks, MarketType.US)
            logger.info(f"美股列表更新完成，共{len(us_stocks)}只")
        except Exception as e:
            logger.error(f"更新美股列表失败: {str(e)}")
        
        logger.info("股票列表更新任务完成")
        
    except Exception as e:
        logger.error(f"更新股票列表任务失败: {str(e)}")
        db.rollback()
    finally:
        db.close()


def _update_stocks_to_db(db: Session, stocks_df, market: str):
    """更新股票到数据库"""
    for _, row in stocks_df.iterrows():
        try:
            # 检查是否已存在
            existing = db.query(Stock).filter(Stock.symbol == row['symbol']).first()
            
            if existing:
                # 更新
                existing.name = row['name']
                existing.industry = row.get('industry')
                existing.sector = row.get('sector')
                existing.is_active = True
            else:
                # 新增
                new_stock = Stock(
                    symbol=row['symbol'],
                    name=row['name'],
                    market=market,
                    industry=row.get('industry'),
                    sector=row.get('sector'),
                    is_active=True
                )
                db.add(new_stock)
            
            db.commit()
            
        except Exception as e:
            logger.warning(f"更新股票{row['symbol']}失败: {str(e)}")
            db.rollback()


def update_market_data():
    """
    更新行情数据
    
    获取最近的交易日数据
    """
    db = SessionLocal()
    
    try:
        logger.info("开始更新行情数据...")
        
        # 获取所有活跃股票
        stocks = db.query(Stock).filter(Stock.is_active == True).all()
        
        # 计算日期范围（最近10天）
        end_date = datetime.now().strftime("%Y%m%d")
        start_date = (datetime.now() - timedelta(days=10)).strftime("%Y%m%d")
        
        success_count = 0
        fail_count = 0
        
        for stock in stocks:
            try:
                # 获取历史数据
                history_df = fetch_stock_history(
                    symbol=stock.symbol,
                    market=stock.market,
                    period="daily",
                    start_date=start_date,
                    end_date=end_date
                )
                
                # 保存到数据库
                for _, row in history_df.iterrows():
                    try:
                        # 检查是否已存在
                        existing = db.query(MarketData).filter(
                            MarketData.symbol == stock.symbol,
                            MarketData.date == row['date'].date()
                        ).first()
                        
                        if existing:
                            # 更新
                            existing.open = row['open']
                            existing.high = row['high']
                            existing.low = row['low']
                            existing.close = row['close']
                            existing.volume = row['volume']
                            existing.amount = row['amount']
                            existing.change_percent = row['change_percent']
                            existing.turnover_rate = row['turnover_rate']
                        else:
                            # 新增
                            new_data = MarketData(
                                symbol=stock.symbol,
                                date=row['date'].date(),
                                open=row['open'],
                                high=row['high'],
                                low=row['low'],
                                close=row['close'],
                                volume=row['volume'],
                                amount=row['amount'],
                                change_percent=row['change_percent'],
                                turnover_rate=row['turnover_rate']
                            )
                            db.add(new_data)
                        
                        db.commit()
                        
                    except Exception as e:
                        logger.warning(f"保存行情数据失败[{stock.symbol}]: {str(e)}")
                        db.rollback()
                
                success_count += 1
                
                # 每100只股票记录一次
                if success_count % 100 == 0:
                    logger.info(f"已更新{success_count}只股票行情数据")
                
            except Exception as e:
                fail_count += 1
                logger.warning(f"获取股票{stock.symbol}行情数据失败: {str(e)}")
        
        logger.info(f"行情数据更新完成，成功{success_count}只，失败{fail_count}只")
        
    except Exception as e:
        logger.error(f"更新行情数据任务失败: {str(e)}")
    finally:
        db.close()


def update_technical_indicators():
    """
    更新技术指标
    
    计算并保存技术指标
    """
    db = SessionLocal()
    
    try:
        logger.info("开始更新技术指标...")
        
        # 获取所有活跃股票
        stocks = db.query(Stock).filter(Stock.is_active == True).all()
        
        success_count = 0
        fail_count = 0
        
        for stock in stocks:
            try:
                # 获取最近120天的行情数据（计算60日均线需要足够数据）
                cutoff_date = datetime.now().date() - timedelta(days=120)
                
                market_data = db.query(MarketData).filter(
                    MarketData.symbol == stock.symbol,
                    MarketData.date >= cutoff_date
                ).order_by(MarketData.date).all()
                
                if len(market_data) < 60:
                    continue
                
                # 转换为DataFrame
                import pandas as pd
                df = pd.DataFrame([{
                    'date': md.date,
                    'open': md.open,
                    'high': md.high,
                    'low': md.low,
                    'close': md.close,
                    'volume': md.volume
                } for md in market_data])
                
                # 计算技术指标
                df_with_indicators = calculate_all_indicators(df)
                
                # 只保存最近30天的指标
                recent_df = df_with_indicators.tail(30)
                
                # 保存到数据库
                for _, row in recent_df.iterrows():
                    try:
                        # 检查是否已存在
                        existing = db.query(TechnicalIndicator).filter(
                            TechnicalIndicator.symbol == stock.symbol,
                            TechnicalIndicator.date == row['date']
                        ).first()
                        
                        if existing:
                            # 更新
                            for col in ['ma5', 'ma10', 'ma20', 'ma60', 'macd_dif', 'macd_dea', 
                                       'macd_bar', 'rsi6', 'rsi12', 'rsi24', 'kdj_k', 'kdj_d', 
                                       'kdj_j', 'boll_upper', 'boll_mid', 'boll_lower']:
                                if col in row and pd.notna(row[col]):
                                    setattr(existing, col, float(row[col]))
                        else:
                            # 新增
                            new_indicator = TechnicalIndicator(
                                symbol=stock.symbol,
                                date=row['date'],
                                ma5=float(row['ma5']) if pd.notna(row['ma5']) else None,
                                ma10=float(row['ma10']) if pd.notna(row['ma10']) else None,
                                ma20=float(row['ma20']) if pd.notna(row['ma20']) else None,
                                ma60=float(row['ma60']) if pd.notna(row['ma60']) else None,
                                macd_dif=float(row['macd_dif']) if pd.notna(row['macd_dif']) else None,
                                macd_dea=float(row['macd_dea']) if pd.notna(row['macd_dea']) else None,
                                macd_bar=float(row['macd_bar']) if pd.notna(row['macd_bar']) else None,
                                rsi6=float(row['rsi6']) if pd.notna(row['rsi6']) else None,
                                rsi12=float(row['rsi12']) if pd.notna(row['rsi12']) else None,
                                rsi24=float(row['rsi24']) if pd.notna(row['rsi24']) else None,
                                kdj_k=float(row['kdj_k']) if pd.notna(row['kdj_k']) else None,
                                kdj_d=float(row['kdj_d']) if pd.notna(row['kdj_d']) else None,
                                kdj_j=float(row['kdj_j']) if pd.notna(row['kdj_j']) else None,
                                boll_upper=float(row['boll_upper']) if pd.notna(row['boll_upper']) else None,
                                boll_mid=float(row['boll_mid']) if pd.notna(row['boll_mid']) else None,
                                boll_lower=float(row['boll_lower']) if pd.notna(row['boll_lower']) else None,
                            )
                            db.add(new_indicator)
                        
                        db.commit()
                        
                    except Exception as e:
                        logger.warning(f"保存技术指标失败[{stock.symbol}]: {str(e)}")
                        db.rollback()
                
                success_count += 1
                
                # 每50只股票记录一次
                if success_count % 50 == 0:
                    logger.info(f"已更新{success_count}只股票技术指标")
                
            except Exception as e:
                fail_count += 1
                logger.warning(f"计算股票{stock.symbol}技术指标失败: {str(e)}")
        
        logger.info(f"技术指标更新完成，成功{success_count}只，失败{fail_count}只")
        
    except Exception as e:
        logger.error(f"更新技术指标任务失败: {str(e)}")
    finally:
        db.close()
