"""
项目启动脚本
"""
import uvicorn
from config import Config

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 启动BBC新闻爬虫+API系统")
    print("=" * 60)
    print(f"📡 API服务: http://{Config.API_HOST}:{Config.API_PORT}")
    print(f"📚 API文档: http://{Config.API_HOST}:{Config.API_PORT}/docs")
    print("=" * 60)
    
    uvicorn.run(
        "api.main:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=True,  # 开发模式：代码改动自动重载
        log_level="info"
    )
