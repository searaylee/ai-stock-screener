from sqlalchemy import Column, String, Date, Float, Integer, BigInteger, UniqueConstraint, Index
from app.database import Base


class Fundamental(Base):
    """基本面财务数据表"""
    __tablename__ = "fundamentals"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True, comment="股票代码")
    period = Column(Date, nullable=False, comment="财报期间")
    period_type = Column(String(20), nullable=False, comment="报告类型：annual/quarterly")
    
    # 估值指标
    pe_ratio = Column(Float, comment="市盈率")
    pb_ratio = Column(Float, comment="市净率")
    
    # 盈利能力指标
    roe = Column(Float, comment="净资产收益率(%)")
    roa = Column(Float, comment="总资产收益率(%)")
    
    # 营收指标
    revenue = Column(BigInteger, comment="营业收入")
    revenue_growth = Column(Float, comment="营收增长率(%)")
    
    # 利润指标
    net_profit = Column(BigInteger, comment="净利润")
    net_profit_margin = Column(Float, comment="净利润率(%)")
    gross_margin = Column(Float, comment="毛利率(%)")
    
    # 偿债能力指标
    debt_to_equity = Column(Float, comment="资产负债率(%)")
    current_ratio = Column(Float, comment="流动比率")
    quick_ratio = Column(Float, comment="速动比率")
    
    __table_args__ = (
        UniqueConstraint('symbol', 'period', name='uix_symbol_period'),
        Index('idx_symbol_period', 'symbol', 'period'),
    )
    
    def __repr__(self):
        return f"<Fundamental(symbol={self.symbol}, period={self.period}, roe={self.roe})>"
