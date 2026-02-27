from sqlalchemy import Column, String, Integer, JSON, UniqueConstraint
from app.database import Base


class UserSettings(Base):
    """用户设置表"""
    __tablename__ = "user_settings"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, unique=True, nullable=False, default=1, comment="用户ID（默认1）")
    
    # 默认市场
    default_market = Column(String(10), default="CN", comment="默认市场：US/HK/CN")
    
    # 评分权重
    weights = Column(JSON, comment="评分权重配置")
    
    # 刷新间隔
    refresh_interval = Column(Integer, default=300, comment="数据刷新间隔（秒）")
    
    # 主题
    theme = Column(String(20), default="light", comment="主题：light/dark")
    
    # 收藏股票
    favorite_symbols = Column(JSON, comment="收藏的股票代码列表")
    
    __table_args__ = (
        UniqueConstraint('user_id', name='uix_user_id'),
    )
    
    def __repr__(self):
        return f"<UserSettings(user_id={self.user_id}, market={self.default_market})>"
