"""
数据库模型 - BBC新闻文章
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from datetime import datetime
from .database import Base

class Article(Base):
    """BBC新闻文章模型"""
    __tablename__ = 'articles'
    
    # 主键
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # 文章信息
    title = Column(String(500), nullable=False, index=True)  # 标题
    url = Column(String(1000), unique=True, nullable=False)  # 文章链接（唯一）
    summary = Column(Text)  # 摘要
    content = Column(Text)  # 正文内容
    
    # 分类和标签
    category = Column(String(100), index=True)  # 分类（如News, Sport, Tech）
    section = Column(String(100))  # 子分类
    
    # 媒体
    image_url = Column(String(1000))  # 头图链接
    video_url = Column(String(1000))  # 视频链接（如果有）
    
    # 作者和来源
    author = Column(String(200))  # 作者
    source = Column(String(100), default='BBC')  # 来源
    
    # 时间信息
    published_at = Column(DateTime)  # 发布时间
    created_at = Column(DateTime, default=datetime.now, index=True)  # 爬取时间
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)  # 更新时间
    
    # 状态
    is_active = Column(Boolean, default=True)  # 是否有效
    
    def __repr__(self):
        return f"<Article {self.id}: {self.title[:50]}>"
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'title': self.title,
            'url': self.url,
            'summary': self.summary,
            'content': self.content,
            'category': self.category,
            'section': self.section,
            'image_url': self.image_url,
            'author': self.author,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
