# BBC新闻爬虫+API系统 🌐

完整的BBC新闻数据采集和API服务系统，自动爬取BBC新闻并提供RESTful API接口。

## 🎯 功能特性

- ✅ **自动爬取BBC新闻** - 标题、内容、分类、图片、发布时间等
- ✅ **数据存储** - 支持MySQL/PostgreSQL远程数据库
- ✅ **RESTful API** - 完整的数据查询接口
- ✅ **自动去重** - 智能识别已爬取文章，避免重复
- ✅ **定时更新** - 支持定时自动爬取最新新闻
- ✅ **分类管理** - 按新闻分类（News, Sport, Tech等）
- ✅ **搜索功能** - 支持关键词搜索
- ✅ **API文档** - 自动生成Swagger文档

## 📦 技术栈

- **爬虫**: requests + BeautifulSoup4
- **后端**: FastAPI
- **数据库**: MySQL/PostgreSQL (SQLAlchemy ORM)
- **定时任务**: APScheduler

## 🚀 快速开始

### 1. 安装依赖

```bash
cd bbc-news-crawler
pip install -r requirements.txt
```

### 2. 配置数据库

#### 方式A：使用远程数据库（推荐）

编辑 `config.py`，修改数据库配置：

```python
DB_HOST = 'your-remote-server.com'  # 远程数据库地址
DB_PORT = 3306
DB_USER = 'your_username'
DB_PASSWORD = 'your_password'
DB_NAME = 'bbc_news'
```

#### 方式B：使用本地SQLite（快速测试）

在 `config.py` 中，注释掉MySQL配置，启用SQLite：

```python
# MySQL配置（注释掉）
# DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# SQLite配置（启用）
DATABASE_URL = "sqlite:///./bbc_news.db"
```

### 3. 初始化数据库

```bash
python init_db.py
```

### 4. 运行爬虫（首次采集数据）

```bash
python -m crawler.tasks
```

### 5. 启动API服务

```bash
python run.py
```

服务启动后访问：
- API文档: http://localhost:8000/docs
- API接口: http://localhost:8000/api/articles

## 📚 API接口文档

### 1. 获取文章列表

```http
GET /api/articles?page=1&page_size=20&keyword=tech&category=Technology
```

**参数说明：**
- `page`: 页码（默认1）
- `page_size`: 每页数量（默认20，最大100）
- `keyword`: 搜索关键词（可选）
- `category`: 分类筛选（可选）

**响应示例：**
```json
{
  "total": 150,
  "page": 1,
  "page_size": 20,
  "articles": [
    {
      "id": 1,
      "title": "BBC新闻标题",
      "url": "https://www.bbc.com/news/...",
      "summary": "新闻摘要...",
      "content": "完整内容...",
      "category": "Technology",
      "image_url": "https://...",
      "published_at": "2026-01-07T10:30:00",
      "created_at": "2026-01-07T17:00:00"
    }
  ]
}
```

### 2. 获取单篇文章

```http
GET /api/articles/{article_id}
```

### 3. 获取所有分类

```http
GET /api/categories
```

**响应：**
```json
{
  "categories": ["News", "Sport", "Business", "Technology", "Science"]
}
```

### 4. 获取统计信息

```http
GET /api/statistics
```

**响应：**
```json
{
  "total_articles": 500,
  "categories": {
    "News": 200,
    "Sport": 150,
    "Technology": 100,
    "Business": 50
  },
  "latest_update": "2026-01-07T17:00:00"
}
```

### 5. 手动触发爬虫

```http
POST /api/crawler/trigger?max_articles=20
```

## 🔄 定时任务

### 启用自动定时爬取

编辑 `crawler/tasks.py`，运行：

```python
from crawler.tasks import CrawlerTask

task = CrawlerTask()
scheduler = task.schedule()  # 启动定时任务

# 阻止程序退出
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    scheduler.shutdown()
```

默认每天早上8点自动爬取，可在 `config.py` 中修改 `CRAWL_SCHEDULE_HOUR`。

## 📄 数据库表结构

### articles 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| title | VARCHAR(500) | 标题 |
| url | VARCHAR(1000) | 文章链接（唯一） |
| summary | TEXT | 摘要 |
| content | TEXT | 正文内容 |
| category | VARCHAR(100) | 分类 |
| section | VARCHAR(100) | 子分类 |
| image_url | VARCHAR(1000) | 头图链接 |
| author | VARCHAR(200) | 作者 |
| published_at | DATETIME | 发布时间 |
| created_at | DATETIME | 爬取时间 |
| updated_at | DATETIME | 更新时间 |
| is_active | BOOLEAN | 是否有效 |

## 🛠️ 使用示例

### Python调用API

```python
import requests

# 获取最新新闻
response = requests.get('http://localhost:8000/api/articles')
data = response.json()

for article in data['articles']:
    print(f"{article['title']} - {article['category']}")

# 搜索特定关键词
response = requests.get('http://localhost:8000/api/articles?keyword=technology')
```

### JavaScript调用API

```javascript
// 获取文章列表
fetch('http://localhost:8000/api/articles?page=1&page_size=10')
  .then(res => res.json())
  .then(data => {
    console.log(`共${data.total}篇文章`);
    data.articles.forEach(article => {
      console.log(article.title);
    });
  });
```

### cURL调用API

```bash
# 获取文章列表
curl "http://localhost:8000/api/articles"

# 搜索文章
curl "http://localhost:8000/api/articles?keyword=climate"

# 触发爬虫
curl -X POST "http://localhost:8000/api/crawler/trigger?max_articles=10"
```

## ⚙️ 配置说明

在 `config.py` 中可以配置：

```python
# 爬虫配置
CRAWLER_DELAY = 2              # 请求间隔（秒）
REQUEST_TIMEOUT = 15           # 请求超时（秒）
MAX_ARTICLES_PER_RUN = 50      # 每次最大爬取数

# API配置
API_HOST = '0.0.0.0'           # API监听地址
API_PORT = 8000                # API端口

# 定时任务
CRAWL_SCHEDULE_HOUR = 8        # 每天爬取时间（小时）
```

## 🔍 常见问题

### 1. 数据库连接失败？

检查 `config.py` 中的数据库配置是否正确，确保：
- 数据库服务已启动
- 用户名和密码正确
- 数据库已创建
- 防火墙允许连接

### 2. 爬取不到文章？

- 检查网络连接
- BBC网站可能会封锁频繁请求，建议增加 `CRAWLER_DELAY`
- 网站结构可能变化，需要更新选择器

### 3. 如何部署到服务器？

```bash
# 使用supervisor或systemd管理进程
# 示例：使用nohup后台运行
nohup python run.py > app.log 2>&1 &
```

## 📝 项目结构

```
bbc-news-crawler/
├── api/                    # API模块
│   ├── __init__.py
│   ├── database.py        # 数据库连接
│   ├── models.py          # 数据模型
│   ├── schemas.py         # Pydantic模型
│   ├── crud.py            # 数据库操作
│   └── main.py            # FastAPI应用
├── crawler/               # 爬虫模块
│   ├── __init__.py
│   ├── bbc_spider.py     # BBC爬虫
│   └── tasks.py          # 任务管理
├── config.py             # 配置文件
├── init_db.py            # 数据库初始化
├── run.py                # 启动脚本
└── requirements.txt      # 依赖包
```

## 📋 TODO

- [ ] 增加更多新闻来源
- [ ] 支持图片下载和本地存储
- [ ] 添加文章去重算法优化
- [ ] 支持分布式爬取
- [ ] 添加数据导出功能（CSV/Excel）
- [ ] 增加API认证功能

## ⚖️ 免责声明

本项目仅用于学习和研究目的。使用时请遵守：
- BBC网站的 robots.txt 规则
- 合理控制爬取频率
- 不用于商业用途
- 尊重版权和数据隐私

## 📞 联系方式

如有问题或建议，欢迎提Issue！
