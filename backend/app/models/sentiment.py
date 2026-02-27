from sqlalchemy import Column, String, Date, Float, Integer, Text, JSON
from app.database import Base


class SentimentAnalysis(Base):
    """情绪分析表"""
    __tablename__ = "sentiment_analysis"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True, comment="股票代码")
    analysis_date = Column(Date, nullable=False, index=True, comment="分析日期")
    period_days = Column(Integer, nullable=False, comment="分析周期天数")
    
    # 情绪指标
    overall_sentiment = Column(String(20), comment="整体情绪：positive/neutral/negative")
    sentiment_score = Column(Float, comment="情绪评分(0-100)")
    
    # 新闻统计
    news_count = Column(Integer, comment="新闻总数")
    positive_count = Column(Integer, comment="正面新闻数")
    neutral_count = Column(Integer, comment="中性新闻数")
    negative_count = Column(Integer, comment="负面新闻数")
    
    # 分析结果
    key_topics = Column(JSON, comment="关键主题列表")
    summary = Column(Text, comment="情绪摘要")
    raw_analysis = Column(JSON, comment="原始分析数据")
    
    def __repr__(self):
        return f"<SentimentAnalysis(symbol={self.symbol}, date={self.analysis_date}, sentiment={self.overall_sentiment})>"
