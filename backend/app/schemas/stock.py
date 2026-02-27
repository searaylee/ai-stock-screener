from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional


class StockBase(BaseModel):
    """股票基础信息Schema"""
    symbol: str = Field(..., description="股票代码")
    name: str = Field(..., description="股票名称")
    market: str = Field(..., description="市场类型：US/HK/CN")
    industry: Optional[str] = Field(None, description="所属行业")
    sector: Optional[str] = Field(None, description="所属板块")
    listing_date: Optional[datetime] = Field(None, description="上市日期")
    is_active: bool = Field(True, description="是否活跃")


class StockResponse(StockBase):
    """股票响应Schema"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class StockListResponse(BaseModel):
    """股票列表响应Schema（含分页）"""
    total: int = Field(..., description="总数量")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    items: List[StockResponse] = Field(..., description="股票列表")
    
    class Config:
        from_attributes = True


class StockSearchParams(BaseModel):
    """股票搜索参数"""
    market: Optional[str] = Field(None, description="市场筛选")
    search: Optional[str] = Field(None, description="搜索关键词（代码或名称）")
    industry: Optional[str] = Field(None, description="行业筛选")
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(20, ge=1, le=100, description="每页数量")
