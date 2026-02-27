from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
import os

from app.config import get_settings

settings = get_settings()

# 创建数据库引擎
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
    echo=False
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建declarative base
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    数据库依赖注入函数
    用于FastAPI路由中获取数据库会话
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    初始化数据库
    创建所有表和必要的目录
    """
    # 创建数据目录（如果使用SQLite）
    if "sqlite" in settings.DATABASE_URL:
        db_path = settings.DATABASE_URL.replace("sqlite:///", "")
        db_dir = os.path.dirname(db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
    
    # 导入所有模型以注册到Base.metadata
    from app.models import stock, market_data, fundamental, technical, sentiment, score, user_settings
    
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    
    # 创建默认用户设置
    db = SessionLocal()
    try:
        from app.models.user_settings import UserSettings
        existing_settings = db.query(UserSettings).filter_by(user_id=1).first()
        if not existing_settings:
            default_settings = UserSettings(
                user_id=1,
                default_market="CN",
                weights={"fundamental": 0.4, "technical": 0.3, "sentiment": 0.3},
                refresh_interval=300,
                theme="light",
                favorite_symbols=[]
            )
            db.add(default_settings)
            db.commit()
    except Exception as e:
        print(f"创建默认设置时出错: {e}")
        db.rollback()
    finally:
        db.close()
