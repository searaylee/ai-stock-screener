from pydantic import BaseModel, Field
from typing import List, Dict


class SettingsResponse(BaseModel):
    """设置响应Schema"""
    user_id: int = Field(..., description="用户ID")
    default_market: str = Field(..., description="默认市场")
    weights: Dict[str, float] = Field(..., description="评分权重配置")
    refresh_interval: int = Field(..., description="刷新间隔（秒）")
    theme: str = Field(..., description="主题")
    favorite_symbols: List[str] = Field(..., description="收藏股票列表")
    
    class Config:
        from_attributes = True


class SettingsUpdate(BaseModel):
    """设置更新Schema"""
    default_market: str = Field(None, description="默认市场")
    weights: Dict[str, float] = Field(None, description="评分权重配置")
    refresh_interval: int = Field(None, ge=60, le=3600, description="刷新间隔（秒）")
    theme: str = Field(None, description="主题：light/dark")
    favorite_symbols: List[str] = Field(None, description="收藏股票列表")
