"""
Pydantic模型 - API数据验证
"""
from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import Optional

class ArticleBase(BaseModel):
    """文章基础模型"""
    title: str
    url: str
    summary: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    section: Optional[str] = None
    image_url: Optional[str] = None
    video_url: Optional[str] = None
    author: Optional[str] = None
    published_at: Optional[datetime] = None

class ArticleCreate(ArticleBase):
    """创建文章"""
    pass

class ArticleResponse(ArticleBase):
    """文章响应（包含ID和时间戳）"""
    id: int
    created_at: datetime
    updated_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True

class ArticleListResponse(BaseModel):
    """文章列表响应"""
    total: int
    page: int
    page_size: int
    articles: list[ArticleResponse]

class StatisticsResponse(BaseModel):
    """统计信息响应"""
    total_articles: int
    categories: dict[str, int]
    latest_update: Optional[datetime] = None
