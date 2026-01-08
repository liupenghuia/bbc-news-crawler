"""
数据库CRUD操作
"""
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional
from . import models


def get_articles(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    keyword: Optional[str] = None,
    category: Optional[str] = None,
) -> List[models.Article]:
    """获取文章列表"""
    query = db.query(models.Article).filter(models.Article.is_active == True)
    
    # 关键词搜索
    if keyword:
        query = query.filter(
            models.Article.title.contains(keyword) |
            models.Article.content.contains(keyword)
        )
    
    # 分类筛选
    if category:
        query = query.filter(models.Article.category == category)
    
    return query.order_by(desc(models.Article.created_at)).offset(skip).limit(limit).all()


def get_article_by_id(db: Session, article_id: int) -> Optional[models.Article]:
    """根据ID获取文章"""
    return db.query(models.Article).filter(models.Article.id == article_id).first()


def get_total_count(
    db: Session,
    keyword: Optional[str] = None,
    category: Optional[str] = None,
) -> int:
    """获取文章总数"""
    query = db.query(models.Article).filter(models.Article.is_active == True)
    
    if keyword:
        query = query.filter(
            models.Article.title.contains(keyword) |
            models.Article.content.contains(keyword)
        )
    
    if category:
        query = query.filter(models.Article.category == category)
    
    return query.count()


def get_categories(db: Session) -> List[str]:
    """获取所有分类"""
    result = db.query(models.Article.category).distinct().all()
    return [r[0] for r in result if r[0]]


def get_statistics(db: Session) -> dict:
    """获取统计信息"""
    total = db.query(models.Article).filter(models.Article.is_active == True).count()
    
    # 按分类统计
    category_stats = db.query(
        models.Article.category,
        func.count(models.Article.id)
    ).filter(
        models.Article.is_active == True
    ).group_by(models.Article.category).all()
    
    categories_dict = {cat: count for cat, count in category_stats if cat}
    
    # 最新更新时间
    latest = db.query(models.Article).order_by(desc(models.Article.created_at)).first()
    latest_update = latest.created_at if latest else None
    
    return {
        'total_articles': total,
        'categories': categories_dict,
        'latest_update': latest_update,
    }
