from sqlalchemy.orm import Session
from typing import List, Dict
from datetime import date, datetime
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

from app.models.stock import Stock
from app.models.score import ScreenerHistory, CompositeScore
from app.services.scoring_engine import ScoringEngine
from app.services.fundamental_analyzer import FundamentalAnalyzer
from app.schemas.screener import ScreenerRequest, ScreenerResponse, ScreenerResultItem
from app.core.exceptions import AnalysisError

logger = logging.getLogger(__name__)


class ScreenerService:
    """选股服务"""
    
    def __init__(self, db: Session):
        self.db = db
        self.scoring_engine = ScoringEngine(db)
        self.fundamental_analyzer = FundamentalAnalyzer(db)
    
    def run_screener(self, config: ScreenerRequest) -> ScreenerResponse:
        """
        执行选股
        
        Args:
            config: 选股配置
        
        Returns:
            选股结果
        """
        try:
            logger.info(f"开始执行选股，市场：{config.market}")
            
            # 1. 获取候选股票
            candidates = self._get_candidates(config.market)
            logger.info(f"候选股票数量：{len(candidates)}")
            
            if not candidates:
                return self._empty_response(config)
            
            # 2. 基本面筛选（如果配置了）
            if config.fundamental:
                candidates = self._apply_fundamental_filter(candidates, config.fundamental)
                logger.info(f"基本面筛选后数量：{len(candidates)}")
            
            if not candidates:
                return self._empty_response(config)
            
            # 3. 计算综合评分（并行）
            scored_results = self._calculate_scores_parallel(candidates, config)
            logger.info(f"成功评分数量：{len(scored_results)}")
            
            if not scored_results:
                return self._empty_response(config)
            
            # 4. 应用最小分数筛选
            if config.min_composite_score:
                scored_results = [
                    r for r in scored_results 
                    if r['composite_score'] >= config.min_composite_score
                ]
            
            # 5. 排序并取前N个
            scored_results.sort(key=lambda x: x['composite_score'], reverse=True)
            top_results = scored_results[:config.top_n]
            
            # 6. 更新排名
            for i, result in enumerate(top_results, 1):
                result['rank'] = i
                # 更新数据库中的排名
                self._update_rank(result['symbol'], i, date.today())
            
            # 7. 构建响应
            response = self._build_response(
                config,
                len(candidates),
                len(top_results),
                top_results
            )
            
            # 8. 保存历史记录
            self._save_history(response)
            
            logger.info(f"选股完成，返回{len(top_results)}个结果")
            return response
            
        except Exception as e:
            logger.error(f"选股失败: {str(e)}")
            raise AnalysisError(f"选股失败: {str(e)}")
    
    def _get_candidates(self, market: str) -> List[str]:
        """获取候选股票代码"""
        query = self.db.query(Stock.symbol).filter(
            Stock.market == market,
            Stock.is_active == True
        )
        
        results = query.all()
        return [r[0] for r in results]
    
    def _apply_fundamental_filter(
        self,
        symbols: List[str],
        criteria
    ) -> List[str]:
        """应用基本面筛选"""
        try:
            # 使用基本面分析器筛选
            fund_results = self.fundamental_analyzer.analyze(symbols, criteria)
            return list(fund_results.keys())
        except Exception as e:
            logger.warning(f"基本面筛选失败: {str(e)}")
            return symbols
    
    def _calculate_scores_parallel(
        self,
        symbols: List[str],
        config: ScreenerRequest
    ) -> List[Dict]:
        """并行计算综合评分"""
        results = []
        
        # 使用线程池并行计算
        max_workers = min(10, len(symbols))
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 提交任务
            future_to_symbol = {
                executor.submit(
                    self._calculate_single_score,
                    symbol,
                    config.market,
                    config.weights
                ): symbol
                for symbol in symbols
            }
            
            # 收集结果
            for future in as_completed(future_to_symbol):
                symbol = future_to_symbol[future]
                try:
                    result = future.result()
                    if result:
                        results.append(result)
                except Exception as e:
                    logger.warning(f"计算评分失败[{symbol}]: {str(e)}")
        
        return results
    
    def _calculate_single_score(
        self,
        symbol: str,
        market: str,
        weights: Dict[str, float]
    ) -> Optional[Dict]:
        """计算单个股票的评分"""
        try:
            # 计算综合评分
            score_result = self.scoring_engine.calculate_composite_score(
                symbol,
                market,
                weights
            )
            
            # 获取股票基本信息
            stock = self.db.query(Stock).filter(Stock.symbol == symbol).first()
            
            if not stock:
                return None
            
            # 获取最新价格和涨跌幅
            from app.models.market_data import MarketData
            latest_market = self.db.query(MarketData).filter(
                MarketData.symbol == symbol
            ).order_by(MarketData.date.desc()).first()
            
            return {
                'symbol': symbol,
                'name': stock.name,
                'industry': stock.industry,
                'fundamental_score': score_result.get('fundamental_score'),
                'technical_score': score_result.get('technical_score'),
                'sentiment_score': score_result.get('sentiment_score'),
                'composite_score': score_result['composite_score'],
                'reason': score_result.get('reason', ''),
                'latest_price': latest_market.close if latest_market else None,
                'change_percent': latest_market.change_percent if latest_market else None
            }
            
        except Exception as e:
            logger.warning(f"计算评分失败[{symbol}]: {str(e)}")
            return None
    
    def _update_rank(self, symbol: str, rank: int, calc_date: date) -> None:
        """更新排名"""
        try:
            score = self.db.query(CompositeScore).filter(
                CompositeScore.symbol == symbol,
                CompositeScore.calculation_date == calc_date
            ).first()
            
            if score:
                score.rank = rank
                self.db.commit()
        except Exception as e:
            logger.warning(f"更新排名失败[{symbol}]: {str(e)}")
            self.db.rollback()
    
    def _build_response(
        self,
        config: ScreenerRequest,
        total_candidates: int,
        filtered_count: int,
        results: List[Dict]
    ) -> ScreenerResponse:
        """构建响应"""
        result_items = [ScreenerResultItem(**r) for r in results]
        
        return ScreenerResponse(
            request_id=ScreenerHistory.generate_request_id(),
            market=config.market,
            execution_date=date.today(),
            total_candidates=total_candidates,
            filtered_count=filtered_count,
            results=result_items,
            config=config
        )
    
    def _save_history(self, response: ScreenerResponse) -> None:
        """保存选股历史"""
        try:
            history = ScreenerHistory(
                request_id=response.request_id,
                market=response.market,
                execution_time=response.execution_date,
                strategy_config=response.config.model_dump(),
                total_candidates=response.total_candidates,
                filtered_count=response.filtered_count,
                results=[r.model_dump() for r in response.results]
            )
            
            self.db.add(history)
            self.db.commit()
            logger.info(f"保存选股历史成功: {response.request_id}")
            
        except Exception as e:
            logger.error(f"保存选股历史失败: {str(e)}")
            self.db.rollback()
    
    def _empty_response(self, config: ScreenerRequest) -> ScreenerResponse:
        """返回空结果"""
        return ScreenerResponse(
            request_id=ScreenerHistory.generate_request_id(),
            market=config.market,
            execution_date=date.today(),
            total_candidates=0,
            filtered_count=0,
            results=[],
            config=config
        )
    
    def get_history(self, limit: int = 20) -> List[ScreenerHistory]:
        """获取选股历史"""
        try:
            history = self.db.query(ScreenerHistory).order_by(
                ScreenerHistory.execution_time.desc()
            ).limit(limit).all()
            
            return history
            
        except Exception as e:
            logger.error(f"获取选股历史失败: {str(e)}")
            return []
