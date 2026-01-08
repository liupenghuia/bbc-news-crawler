"""
初始化数据库
"""
from api.database import engine, Base
from api import models
from config import Config

def init_db():
    """创建所有数据库表"""
    print("=" * 60)
    print("初始化数据库...")
    print(f"数据库URL: {Config.DATABASE_URL}")
    print("=" * 60)
    
    try:
        # 创建所有表
        Base.metadata.create_all(bind=engine)
        print("✅ 数据库表创建成功！")
        print("\n创建的表:")
        print("  - articles (BBC新闻文章表)")
        print("=" * 60)
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        print("\n请检查:")
        print("  1. 数据库服务是否启动")
        print("  2. config.py中的数据库配置是否正确")
        print("  3. 数据库用户是否有权限")
        print("=" * 60)

if __name__ == "__main__":
    init_db()
