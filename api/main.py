"""
FastAPI主应用 - BBC新闻数据API
"""
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import List, Optional
import sys
import os

# 添加父目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api import models, schemas, crud
from api.database import engine, get_db
from config import Config

# 创建数据库表
models.Base.metadata.create_all(bind=engine)

# 创建FastAPI应用
app = FastAPI(
    title=Config.API_TITLE,
    description="提供BBC新闻数据查询接口，数据来源于爬虫自动采集",
    version=Config.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS中间件（允许前端跨域访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件
static_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(static_path):
    app.mount("/static", StaticFiles(directory=static_path), name="static")


# ============================================
# API路由
# ============================================

@app.get("/", tags=["Root"])
def root():
    """API根路径"""
    return {
        "message": "BBC新闻数据API",
        "version": Config.API_VERSION,
        "docs": "/docs",
        "frontend": "/static/index.html",
    }


@app.get("/api/articles", response_model=schemas.ArticleListResponse, tags=["Articles"])
def list_articles(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    category: Optional[str] = Query(None, description="分类筛选"),
    db: Session = Depends(get_db)
):
    """
    获取文章列表
    
    - **page**: 页码（从1开始）
    - **page_size**: 每页文章数量
    - **keyword**: 搜索关键词（匹配标题和内容）
    - **category**: 按分类筛选
    """
    skip = (page - 1) * page_size
    
    articles = crud.get_articles(
        db=db,
        skip=skip,
        limit=page_size,
        keyword=keyword,
        category=category
    )
    
    total = crud.get_total_count(db=db, keyword=keyword, category=category)
    
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "articles": articles
    }


@app.get("/api/articles/{article_id}", response_model=schemas.ArticleResponse, tags=["Articles"])
def get_article(article_id: int, db: Session = Depends(get_db)):
    """
    获取单篇文章详情
    
    - **article_id**: 文章ID
    """
    article = crud.get_article_by_id(db, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    return article


@app.get("/api/categories", tags=["Categories"])
def list_categories(db: Session = Depends(get_db)):
    """获取所有文章分类"""
    categories = crud.get_categories(db)
    return {"categories": categories}


@app.get("/api/statistics", response_model=schemas.StatisticsResponse, tags=["Statistics"])
def get_statistics(db: Session = Depends(get_db)):
    """
    获取统计信息
    
    - 文章总数
    - 各分类文章数量
    - 最新更新时间
    """
    stats = crud.get_statistics(db)
    return stats


@app.post("/api/crawler/trigger", tags=["Crawler"])
def trigger_crawler(
    max_articles: int = Query(10, ge=1, le=50, description="最大爬取文章数")
):
    """
    手动触发爬虫任务
    
    - **max_articles**: 本次爬取的最大文章数
    """
    try:
        from crawler.tasks import CrawlerTask
        task = CrawlerTask()
        task.run(max_articles=max_articles)
        return {"status": "success", "message": f"爬取任务已完成"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"爬取失败: {str(e)}")


# 启动事件
@app.on_event("startup")
def startup_event():
    print("=" * 60)
    print(f"🚀 {Config.API_TITLE} 启动成功")
    print(f"📚 API文档: http://{Config.API_HOST}:{Config.API_PORT}/docs")
    print(f"🌐 前端页面: http://{Config.API_HOST}:{Config.API_PORT}/static/index.html")
    print("=" * 60)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=True
    )
