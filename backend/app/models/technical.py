from sqlalchemy import Column, String, Date, Float, Integer, Text, UniqueConstraint, Index
from app.database import Base


class TechnicalIndicator(Base):
    """技术指标表"""
    __tablename__ = "technical_indicators"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True, comment="股票代码")
    date = Column(Date, nullable=False, index=True, comment="交易日期")
    
    # 均线指标
    ma5 = Column(Float, comment="5日均线")
    ma10 = Column(Float, comment="10日均线")
    ma20 = Column(Float, comment="20日均线")
    ma60 = Column(Float, comment="60日均线")
    
    # MACD指标
    macd_dif = Column(Float, comment="MACD DIF")
    macd_dea = Column(Float, comment="MACD DEA")
    macd_bar = Column(Float, comment="MACD BAR")
    
    # RSI指标
    rsi6 = Column(Float, comment="6日RSI")
    rsi12 = Column(Float, comment="12日RSI")
    rsi24 = Column(Float, comment="24日RSI")
    
    # KDJ指标
    kdj_k = Column(Float, comment="KDJ K值")
    kdj_d = Column(Float, comment="KDJ D值")
    kdj_j = Column(Float, comment="KDJ J值")
    
    # 布林带指标
    boll_upper = Column(Float, comment="布林带上轨")
    boll_mid = Column(Float, comment="布林带中轨")
    boll_lower = Column(Float, comment="布林带下轨")
    
    __table_args__ = (
        UniqueConstraint('symbol', 'date', name='uix_ti_symbol_date'),
        Index('idx_ti_symbol_date', 'symbol', 'date'),
    )
    
    def __repr__(self):
        return f"<TechnicalIndicator(symbol={self.symbol}, date={self.date})>"


class TechnicalSignal(Base):
    """技术信号表"""
    __tablename__ = "technical_signals"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True, comment="股票代码")
    date = Column(Date, nullable=False, index=True, comment="信号日期")
    signal_type = Column(String(50), nullable=False, comment="信号类型")
    indicator = Column(String(50), comment="相关指标")
    description = Column(Text, comment="信号描述")
    strength = Column(String(20), comment="信号强度：strong_buy/buy/neutral/sell/strong_sell")
    
    __table_args__ = (
        Index('idx_ts_symbol_date', 'symbol', 'date'),
        Index('idx_ts_signal_type', 'signal_type'),
    )
    
    def __repr__(self):
        return f"<TechnicalSignal(symbol={self.symbol}, date={self.date}, type={self.signal_type})>"
