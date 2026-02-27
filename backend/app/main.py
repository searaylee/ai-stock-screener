from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from contextlib import asynccontextmanager

from app.config import get_settings
from app.database import init_db
from app.tasks.scheduler import init_scheduler, shutdown_scheduler
from app.api.v1 import stocks, market, screener, technical, sentiment, settings

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    启动时初始化数据库和调度器，关闭时清理资源
    """
    # 启动时执行
    logger.info("正在启动应用...")
    
    # 初始化数据库
    try:
        init_db()
        logger.info("数据库初始化成功")
    except Exception as e:
        logger.error(f"数据库初始化失败: {str(e)}")
    
    # 初始化任务调度器
    try:
        init_scheduler()
        logger.info("任务调度器初始化成功")
    except Exception as e:
        logger.error(f"任务调度器初始化失败: {str(e)}")
    
    logger.info("应用启动完成")
    
    yield
    
    # 关闭时执行
    logger.info("正在关闭应用...")
    
    try:
        shutdown_scheduler()
        logger.info("任务调度器已关闭")
    except Exception as e:
        logger.error(f"关闭调度器失败: {str(e)}")
    
    logger.info("应用已关闭")


# 创建FastAPI应用
settings_config = get_settings()

app = FastAPI(
    title=settings_config.PROJECT_NAME,
    version=settings_config.VERSION,
    description="AI自动选股系统后端API",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite默认端口
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(stocks.router, prefix=settings_config.API_V1_PREFIX)
app.include_router(market.router, prefix=settings_config.API_V1_PREFIX)
app.include_router(screener.router, prefix=settings_config.API_V1_PREFIX)
app.include_router(technical.router, prefix=settings_config.API_V1_PREFIX)
app.include_router(sentiment.router, prefix=settings_config.API_V1_PREFIX)
app.include_router(settings.router, prefix=settings_config.API_V1_PREFIX)


# 根路由
@app.get("/")
def root():
    """
    API根路径
    返回API基本信息
    """
    return {
        "name": settings_config.PROJECT_NAME,
        "version": settings_config.VERSION,
        "description": "AI自动选股系统后端API",
        "docs": "/docs",
        "redoc": "/redoc",
        "api_v1": settings_config.API_V1_PREFIX
    }


# 健康检查
@app.get("/health")
def health_check():
    """
    健康检查接口
    """
    return {
        "status": "healthy",
        "service": settings_config.PROJECT_NAME,
        "version": settings_config.VERSION
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
