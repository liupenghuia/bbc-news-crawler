"""
数据库连接配置
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config import Config

# 创建数据库引擎
engine = create_engine(
    Config.DATABASE_URL,
    pool_pre_ping=True,  # 自动检测连接是否有效
    echo=False,  # 生产环境设为False
    pool_recycle=3600,  # 连接回收时间
)

# 会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 模型基类
Base = declarative_base()

# 依赖注入：获取数据库会话
def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
