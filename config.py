"""
配置文件
"""
import os

class Config:
    # ============================================
    # 数据库配置（远程数据库）
    # ============================================
    # 请修改为你的实际数据库信息
    DB_HOST = os.getenv('DB_HOST', 'localhost')  # 改为你的远程服务器地址
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'password')
    DB_NAME = os.getenv('DB_NAME', 'bbc_news')
    
    # 数据库连接字符串
    # MySQL远程数据库（暂时注释）
    # DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    # 使用SQLite本地数据库（快速测试）
    DATABASE_URL = "sqlite:///./bbc_news.db"
    
    # ============================================
    # 爬虫配置
    # ============================================
    BBC_BASE_URL = 'https://www.bbc.com'
    USER_AGENT = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    CRAWLER_DELAY = 2  # 请求间隔（秒）
    REQUEST_TIMEOUT = 15  # 请求超时（秒）
    MAX_RETRIES = 3  # 最大重试次数
    
    # 爬取配置
    MAX_ARTICLES_PER_RUN = 50  # 每次爬取最大文章数
    
    # ============================================
    # API配置
    # ============================================
    API_HOST = '0.0.0.0'
    API_PORT = 8000
    API_TITLE = 'BBC新闻数据API'
    API_VERSION = '1.0.0'
    
    # ============================================
    # 定时任务配置
    # ============================================
    # 每天更新时间（小时，24小时制）
    CRAWL_SCHEDULE_HOUR = 8  # 每天早上8点爬取
    
    # ============================================
    # 日志配置
    # ============================================
    LOG_LEVEL = 'INFO'
