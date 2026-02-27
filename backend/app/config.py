from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置"""
    
    # DeepSeek API配置
    DEEPSEEK_API_KEY: str = ""
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com/v1"
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./data/stocks.db"
    
    # API配置
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "AI Stock Screener"
    VERSION: str = "1.0.0"
    
    # 数据更新配置
    DATA_UPDATE_HOUR: int = 18  # 每天18点更新数据
    SCORE_CALCULATION_HOUR: int = 19  # 每天19点计算评分
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """获取配置实例（单例）"""
    return Settings()
