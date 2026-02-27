from sqlalchemy import Column, String, DateTime, Boolean, Integer
from sqlalchemy.sql import func
from app.database import Base


class Stock(Base):
    """股票基础信息表"""
    __tablename__ = "stocks"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    symbol = Column(String(20), unique=True, nullable=False, index=True, comment="股票代码")
    name = Column(String(100), nullable=False, comment="股票名称")
    market = Column(String(10), nullable=False, index=True, comment="市场类型：US/HK/CN")
    industry = Column(String(100), comment="所属行业")
    sector = Column(String(100), comment="所属板块")
    listing_date = Column(DateTime, comment="上市日期")
    is_active = Column(Boolean, default=True, nullable=False, comment="是否活跃")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<Stock(symbol={self.symbol}, name={self.name}, market={self.market})>"
