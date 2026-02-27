import re
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import logging

from openai import OpenAI

from app.services.data_fetcher import fetch_stock_news
from app.core.exceptions import AnalysisError
from app.core.constants import SENTIMENT_KEYWORDS, DEEPSEEK_MODEL, DEEPSEEK_MAX_TOKENS, DEEPSEEK_TEMPERATURE
from app.config import get_settings

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """情绪分析器"""
    
    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        self.client = None
        
        # 初始化DeepSeek客户端
        if self.settings.DEEPSEEK_API_KEY:
            try:
                self.client = OpenAI(
                    api_key=self.settings.DEEPSEEK_API_KEY,
                    base_url=self.settings.DEEPSEEK_BASE_URL
                )
            except Exception as e:
                logger.warning(f"初始化DeepSeek客户端失败: {str(e)}")
                self.client = None
    
    def analyze(self, symbol: str, market: str, days: int = 7) -> Dict:
        """
        分析股票情绪并评分
        
        Args:
            symbol: 股票代码
            market: 市场类型
            days: 分析天数
        
        Returns:
            {score: float, sentiment: str, summary: str, news_count: int, topics: list}
        """
        try:
            # 获取新闻数据
            news_list = fetch_stock_news(symbol, market)
            
            if not news_list:
                logger.warning(f"未获取到股票{symbol}的新闻数据")
                return self._get_neutral_result()
            
            # 使用DeepSeek分析情绪（如果可用）
            if self.client:
                try:
                    result = self._analyze_with_ai(news_list, symbol)
                    return result
                except Exception as e:
                    logger.warning(f"AI情绪分析失败，降级到关键词分析: {str(e)}")
            
            # 降级方案：关键词匹配
            result = self._analyze_with_keywords(news_list)
            return result
            
        except Exception as e:
            logger.error(f"情绪分析失败[{symbol}]: {str(e)}")
            return self._get_neutral_result()
    
    def _analyze_with_ai(self, news_list: List[Dict], symbol: str) -> Dict:
        """使用DeepSeek AI分析情绪"""
        # 准备新闻文本
        news_text = self._prepare_news_text(news_list)
        
        # 构建提示词
        prompt = f"""
请分析以下关于股票{symbol}的新闻内容，并给出情绪分析结果：

{news_text}

请按照以下JSON格式返回分析结果：
{{
    "overall_sentiment": "positive/neutral/negative",
    "sentiment_score": 0-100的分数（0最负面，100最正面，50中性）,
    "positive_count": 正面新闻数量,
    "neutral_count": 中性新闻数量,
    "negative_count": 负面新闻数量,
    "key_topics": ["主题1", "主题2", "主题3"],
    "summary": "情绪摘要（50字以内）"
}}

注意：
1. 只返回JSON，不要包含其他文字
2. sentiment_score应该综合考虑新闻数量、重要性和情绪倾向
3. key_topics提取最重要的3-5个主题关键词
"""
        
        # 调用DeepSeek API
        try:
            response = self.client.chat.completions.create(
                model=DEEPSEEK_MODEL,
                messages=[
                    {"role": "system", "content": "你是一个专业的金融新闻情绪分析专家。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=DEEPSEEK_MAX_TOKENS,
                temperature=DEEPSEEK_TEMPERATURE
            )
            
            # 解析返回结果
            content = response.choices[0].message.content
            
            # 提取JSON（可能包含代码块标记）
            import json
            content = content.strip()
            if content.startswith('```json'):
                content = content[7:]
            if content.startswith('```'):
                content = content[3:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            result = json.loads(content)
            
            return {
                'score': float(result.get('sentiment_score', 50)),
                'sentiment': result.get('overall_sentiment', 'neutral'),
                'summary': result.get('summary', ''),
                'news_count': len(news_list),
                'positive_count': int(result.get('positive_count', 0)),
                'neutral_count': int(result.get('neutral_count', 0)),
                'negative_count': int(result.get('negative_count', 0)),
                'topics': result.get('key_topics', [])
            }
            
        except Exception as e:
            logger.error(f"DeepSeek API调用失败: {str(e)}")
            raise
    
    def _analyze_with_keywords(self, news_list: List[Dict]) -> Dict:
        """使用关键词匹配分析情绪（降级方案）"""
        positive_count = 0
        negative_count = 0
        neutral_count = 0
        
        for news in news_list:
            text = news.get('title', '') + ' ' + news.get('content', '')
            
            pos_matches = sum(1 for kw in SENTIMENT_KEYWORDS['positive'] if kw in text)
            neg_matches = sum(1 for kw in SENTIMENT_KEYWORDS['negative'] if kw in text)
            
            if pos_matches > neg_matches:
                positive_count += 1
            elif neg_matches > pos_matches:
                negative_count += 1
            else:
                neutral_count += 1
        
        # 计算情绪分数
        total = len(news_list)
        if total == 0:
            return self._get_neutral_result()
        
        # 分数 = (正面数 - 负面数) / 总数 * 50 + 50
        score = ((positive_count - negative_count) / total) * 50 + 50
        score = max(0, min(100, score))
        
        # 判断整体情绪
        if score >= 60:
            sentiment = 'positive'
        elif score <= 40:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        # 提取主题（简单统计高频词）
        topics = self._extract_topics_simple(news_list)
        
        return {
            'score': round(score, 2),
            'sentiment': sentiment,
            'summary': f'基于{total}条新闻的关键词分析，正面{positive_count}条，负面{negative_count}条',
            'news_count': total,
            'positive_count': positive_count,
            'neutral_count': neutral_count,
            'negative_count': negative_count,
            'topics': topics
        }
    
    def _prepare_news_text(self, news_list: List[Dict], max_news: int = 20) -> str:
        """准备新闻文本"""
        texts = []
        for i, news in enumerate(news_list[:max_news], 1):
            title = news.get('title', '')
            content = news.get('content', '')[:200]  # 限制内容长度
            texts.append(f"{i}. {title}\n{content}")
        
        return '\n\n'.join(texts)
    
    def _extract_topics_simple(self, news_list: List[Dict]) -> List[str]:
        """简单提取主题关键词"""
        # 合并所有新闻标题
        all_text = ' '.join([news.get('title', '') for news in news_list])
        
        # 统计关键词频率
        word_freq = {}
        for word_list in SENTIMENT_KEYWORDS.values():
            for word in word_list:
                count = all_text.count(word)
                if count > 0:
                    word_freq[word] = count
        
        # 返回前5个高频词
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, count in sorted_words[:5]]
    
    def _get_neutral_result(self) -> Dict:
        """返回中性结果"""
        return {
            'score': 50.0,
            'sentiment': 'neutral',
            'summary': '暂无新闻数据',
            'news_count': 0,
            'positive_count': 0,
            'neutral_count': 0,
            'negative_count': 0,
            'topics': []
        }
