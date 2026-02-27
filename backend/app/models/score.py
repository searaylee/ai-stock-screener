from sqlalchemy import Column, String, Date, Float, Integer, Text, JSON, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import UUID
import uuid
from app.database import Base


class CompositeScore(Base):
    """综合评分表"""
    __tablename__ = "composite_scores"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True, comment="股票代码")
    calculation_date = Column(Date, nullable=False, index=True, comment="计算日期")
    
    # 分项评分
    fundamental_score = Column(Float, comment="基本面评分(0-100)")
    technical_score = Column(Float, comment="技术面评分(0-100)")
    sentiment_score = Column(Float, comment="情绪面评分(0-100)")
    
    # 综合评分
    composite_score = Column(Float, nullable=False, comment="综合评分(0-100)")
    weights = Column(JSON, comment="评分权重配置")
    
    # 排名
    rank = Column(Integer, comment="排名")
    
    # 评分说明
    reason = Column(Text, comment="评分理由")
    
    __table_args__ = (
        UniqueConstraint('symbol', 'calculation_date', name='uix_cs_symbol_date'),
        Index('idx_cs_symbol_date', 'symbol', 'calculation_date'),
        Index('idx_cs_composite_score', 'composite_score'),
    )
    
    def __repr__(self):
        return f"<CompositeScore(symbol={self.symbol}, score={self.composite_score}, rank={self.rank})>"


class ScreenerHistory(Base):
    """选股历史记录表"""
    __tablename__ = "screener_history"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    request_id = Column(String(36), unique=True, nullable=False, index=True, comment="请求ID")
    market = Column(String(10), nullable=False, comment="市场类型")
    execution_time = Column(Date, nullable=False, index=True, comment="执行时间")
    
    # 策略配置
    strategy_config = Column(JSON, comment="策略配置")
    
    # 执行结果
    total_candidates = Column(Integer, comment="候选股票总数")
    filtered_count = Column(Integer, comment="筛选后数量")
    results = Column(JSON, comment="筛选结果")
    
    def __repr__(self):
        return f"<ScreenerHistory(request_id={self.request_id}, market={self.market}, count={self.filtered_count})>"
    
    @staticmethod
    def generate_request_id():
        """生成唯一的请求ID"""
        return str(uuid.uuid4())
