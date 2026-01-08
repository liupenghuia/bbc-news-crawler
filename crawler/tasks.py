"""
爬虫任务管理 - 爬取并存储到数据库
"""
from sqlalchemy.orm import Session
from .bbc_spider import BBCNewsCrawler
import sys
import os

# 添加父目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.database import SessionLocal
from api.models import Article
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CrawlerTask:
    """爬虫任务管理"""
    
    def __init__(self):
        self.crawler = BBCNewsCrawler()
    
    def save_articles(self, articles_data: list, db: Session):
        """保存文章到数据库"""
        saved_count = 0
        updated_count = 0
        skipped_count = 0
        
        for data in articles_data:
            try:
                # 检查URL是否已存在
                existing = db.query(Article).filter(
                    Article.url == data['url']
                ).first()
                
                if existing:
                    # 更新现有文章（如果内容有变化）
                    if existing.content != data.get('content'):
                        for key, value in data.items():
                            setattr(existing, key, value)
                        updated_count += 1
                        logger.info(f"更新文章: {data['title']}")
                    else:
                        skipped_count += 1
                else:
                    # 创建新文章
                    article = Article(**data)
                    db.add(article)
                    saved_count += 1
                    logger.info(f"新增文章: {data['title']}")
                
            except Exception as e:
                logger.error(f"保存文章失败: {e}")
                continue
        
        try:
            db.commit()
            logger.info(f"数据库保存成功 - 新增: {saved_count}, 更新: {updated_count}, 跳过: {skipped_count}")
        except Exception as e:
            db.rollback()
            logger.error(f"数据库提交失败: {e}")
    
    def run(self, max_articles: int = None):
        """执行爬取任务"""
        logger.info("=" * 50)
        logger.info("开始BBC新闻爬取任务")
        logger.info("=" * 50)
        
        # 1. 爬取文章
        articles = self.crawler.crawl(max_articles=max_articles)
        
        if not articles:
            logger.warning("未爬取到任何文章")
            return
        
        # 2. 保存到数据库
        db = SessionLocal()
        try:
            self.save_articles(articles, db)
        finally:
            db.close()
        
        logger.info("=" * 50)
        logger.info("爬取任务完成")
        logger.info("=" * 50)
    
    def schedule(self):
        """设置定时任务"""
        from apscheduler.schedulers.background import BackgroundScheduler
        
        scheduler = BackgroundScheduler()
        
        # 每天指定时间爬取
        scheduler.add_job(
            self.run,
            'cron',
            hour=Config.CRAWL_SCHEDULE_HOUR,
            minute=0
        )
        
        # 立即执行一次
        scheduler.add_job(self.run, 'date')
        
        scheduler.start()
        logger.info(f"定时任务已启动，将在每天 {Config.CRAWL_SCHEDULE_HOUR}:00 执行爬取")
        
        return scheduler


if __name__ == '__main__':
    # 直接运行爬虫任务
    task = CrawlerTask()
    task.run(max_articles=10)
