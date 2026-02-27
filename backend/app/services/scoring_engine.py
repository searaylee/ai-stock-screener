from sqlalchemy.orm import Session
from typing import Dict, Optional
from datetime import date
import logging

from app.models.score import CompositeScore
from app.services.fundamental_analyzer import FundamentalAnalyzer
from app.services.technical_analyzer import TechnicalAnalyzer
from app.services.sentiment_analyzer import SentimentAnalyzer
from app.core.exceptions import AnalysisError
from app.core.constants import DEFAULT_WEIGHTS

logger = logging.getLogger(__name__)


class ScoringEngine:
    """综合评分引擎"""
    
    def __init__(self, db: Session):
        self.db = db
        self.fundamental_analyzer = FundamentalAnalyzer(db)
        self.technical_analyzer = TechnicalAnalyzer(db)
        self.sentiment_analyzer = SentimentAnalyzer(db)
    
    def calculate_composite_score(
        self,
        symbol: str,
        market: str,
        weights: Optional[Dict[str, float]] = None
    ) -> Dict:
        """
        计算股票综合评分
        
        Args:
            symbol: 股票代码
            market: 市场类型
            weights: 评分权重 {fundamental: 0.4, technical: 0.3, sentiment: 0.3}
        
        Returns:
            综合评分结果字典
        """
        if weights is None:
            weights = DEFAULT_WEIGHTS.copy()
        
        # 验证权重合法性
        total_weight = sum(weights.values())
        if abs(total_weight - 1.0) > 0.01:
            logger.warning(f"权重总和不为1（{total_weight}），进行归一化")
            weights = {k: v / total_weight for k, v in weights.items()}
        
        scores = {}
        details = {}
        
        try:
            # 基本面评分
            fundamental_score = None
            if weights.get('fundamental', 0) > 0:
                try:
                    fund_result = self.fundamental_analyzer.analyze([symbol])
                    if symbol in fund_result:
                        fundamental_score = fund_result[symbol]['score']
                        details['fundamental'] = fund_result[symbol].get('details', {})
                except Exception as e:
                    logger.warning(f"基本面分析失败[{symbol}]: {str(e)}")
            
            # 技术面评分
            technical_score = None
            if weights.get('technical', 0) > 0:
                try:
                    tech_result = self.technical_analyzer.analyze(symbol)
                    technical_score = tech_result['score']
                    details['technical'] = {
                        'signals': tech_result.get('signals', []),
                        'indicators': tech_result.get('details', {})
                    }
                except Exception as e:
                    logger.warning(f"技术分析失败[{symbol}]: {str(e)}")
            
            # 情绪面评分
            sentiment_score = None
            if weights.get('sentiment', 0) > 0:
                try:
                    sent_result = self.sentiment_analyzer.analyze(symbol, market)
                    sentiment_score = sent_result['score']
                    details['sentiment'] = {
                        'sentiment': sent_result.get('sentiment', 'neutral'),
                        'summary': sent_result.get('summary', ''),
                        'topics': sent_result.get('topics', [])
                    }
                except Exception as e:
                    logger.warning(f"情绪分析失败[{symbol}]: {str(e)}")
            
            # 计算综合得分
            composite_score = 0
            active_weight = 0
            
            if fundamental_score is not None:
                composite_score += fundamental_score * weights['fundamental']
                active_weight += weights['fundamental']
            
            if technical_score is not None:
                composite_score += technical_score * weights['technical']
                active_weight += weights['technical']
            
            if sentiment_score is not None:
                composite_score += sentiment_score * weights['sentiment']
                active_weight += weights['sentiment']
            
            # 归一化（如果某些评分缺失）
            if active_weight > 0:
                composite_score = composite_score / active_weight
            else:
                composite_score = 50.0  # 默认分数
            
            # 生成评分理由
            reason = self._generate_reason(
                fundamental_score,
                technical_score,
                sentiment_score,
                details
            )
            
            result = {
                'symbol': symbol,
                'fundamental_score': fundamental_score,
                'technical_score': technical_score,
                'sentiment_score': sentiment_score,
                'composite_score': round(composite_score, 2),
                'weights': weights,
                'reason': reason,
                'details': details,
                'calculation_date': date.today()
            }
            
            # 保存到数据库
            self._save_to_db(result)
            
            return result
            
        except Exception as e:
            logger.error(f"计算综合评分失败[{symbol}]: {str(e)}")
            raise AnalysisError(f"计算综合评分失败: {str(e)}", symbol=symbol)
    
    def _generate_reason(
        self,
        fundamental_score: Optional[float],
        technical_score: Optional[float],
        sentiment_score: Optional[float],
        details: Dict
    ) -> str:
        """生成评分理由"""
        reasons = []
        
        if fundamental_score is not None:
            if fundamental_score >= 70:
                reasons.append(f"基本面优秀（{fundamental_score:.1f}分）")
            elif fundamental_score >= 50:
                reasons.append(f"基本面良好（{fundamental_score:.1f}分）")
            else:
                reasons.append(f"基本面较弱（{fundamental_score:.1f}分）")
        
        if technical_score is not None:
            if technical_score >= 70:
                reasons.append(f"技术面强势（{technical_score:.1f}分）")
            elif technical_score >= 50:
                reasons.append(f"技术面中性（{technical_score:.1f}分）")
            else:
                reasons.append(f"技术面偏弱（{technical_score:.1f}分）")
            
            # 添加主要信号
            signals = details.get('technical', {}).get('signals', [])
            if signals:
                signal_desc = signals[0].get('description', '')
                if signal_desc:
                    reasons.append(signal_desc)
        
        if sentiment_score is not None:
            sentiment = details.get('sentiment', {}).get('sentiment', 'neutral')
            if sentiment == 'positive':
                reasons.append(f"市场情绪积极（{sentiment_score:.1f}分）")
            elif sentiment == 'negative':
                reasons.append(f"市场情绪消极（{sentiment_score:.1f}分）")
            else:
                reasons.append(f"市场情绪中性（{sentiment_score:.1f}分）")
        
        return "；".join(reasons) if reasons else "评分数据不足"
    
    def _save_to_db(self, result: Dict) -> None:
        """保存评分到数据库"""
        try:
            # 检查是否已存在
            existing = self.db.query(CompositeScore).filter(
                CompositeScore.symbol == result['symbol'],
                CompositeScore.calculation_date == result['calculation_date']
            ).first()
            
            if existing:
                # 更新
                existing.fundamental_score = result['fundamental_score']
                existing.technical_score = result['technical_score']
                existing.sentiment_score = result['sentiment_score']
                existing.composite_score = result['composite_score']
                existing.weights = result['weights']
                existing.reason = result['reason']
            else:
                # 新增
                new_score = CompositeScore(
                    symbol=result['symbol'],
                    calculation_date=result['calculation_date'],
                    fundamental_score=result['fundamental_score'],
                    technical_score=result['technical_score'],
                    sentiment_score=result['sentiment_score'],
                    composite_score=result['composite_score'],
                    weights=result['weights'],
                    reason=result['reason']
                )
                self.db.add(new_score)
            
            self.db.commit()
            logger.info(f"成功保存评分[{result['symbol']}]")
            
        except Exception as e:
            logger.error(f"保存评分失败[{result['symbol']}]: {str(e)}")
            self.db.rollback()
