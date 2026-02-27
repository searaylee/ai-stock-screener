from sqlalchemy import Column, String, Date, Float, Integer, BigInteger, UniqueConstraint, Index
from app.database import Base


class MarketData(Base):
    """市场行情数据表"""
    __tablename__ = "market_data"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True, comment="股票代码")
    date = Column(Date, nullable=False, index=True, comment="交易日期")
    open = Column(Float, comment="开盘价")
    high = Column(Float, comment="最高价")
    low = Column(Float, comment="最低价")
    close = Column(Float, nullable=False, comment="收盘价")
    volume = Column(BigInteger, comment="成交量")
    amount = Column(Float, comment="成交额")
    change_percent = Column(Float, comment="涨跌幅(%)")
    turnover_rate = Column(Float, comment="换手率(%)")
    
    __table_args__ = (
        UniqueConstraint('symbol', 'date', name='uix_symbol_date'),
        Index('idx_symbol_date', 'symbol', 'date'),
    )
    
    def __repr__(self):
        return f"<MarketData(symbol={self.symbol}, date={self.date}, close={self.close})>"
