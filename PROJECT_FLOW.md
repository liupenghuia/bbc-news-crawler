# BBC新闻爬虫系统 - 完整流程梳理 📚

## 📋 目录
1. [系统架构总览](#系统架构总览)
2. [数据流转全流程](#数据流转全流程)
3. [核心模块详解](#核心模块详解)
4. [代码执行路径](#代码执行路径)
5. [实际运行示例](#实际运行示例)

---

## 🏗️ 系统架构总览

```
┌─────────────────────────────────────────────────────────────────┐
│                     BBC新闻爬虫系统架构图                        │
└─────────────────────────────────────────────────────────────────┘

【外部】        【爬虫层】         【数据层】        【服务层】      【客户端】
  BBC            Spider           Database            API           User
   │                │                 │                │              │
   │                │                 │                │              │
┌──▼──┐        ┌───▼────┐       ┌────▼─────┐     ┌───▼────┐    ┌───▼───┐
│     │        │        │       │          │     │        │    │       │
│ 网页 │───────▶│ 爬虫   │──────▶│ SQLite   │◀────│FastAPI │◀───│浏览器 │
│     │  HTTP  │        │ ORM   │ 数据库   │ SQL │        │JSON│       │
│HTML │        │解析提取 │       │articles表│     │RESTful │    │Python │
│     │        │        │       │          │     │        │    │JS等   │
└─────┘        └────────┘       └──────────┘     └────────┘    └───────┘
   │                │                 │                │              │
   │                │                 │                │              │
   └────────────────┴─────────────────┴────────────────┴──────────────┘
                    完整的数据采集→存储→提供服务链路
```

---

## 🔄 数据流转全流程

### 完整生命周期

```
【阶段1：爬虫采集】
   ↓
BBC网站
   ↓
HTTP请求 (requests库)
   ↓
HTML响应
   ↓
BeautifulSoup解析
   ↓
提取数据 (标题、内容、URL等)
   ↓
【阶段2：数据存储】
   ↓
SQLAlchemy ORM
   ↓
生成SQL INSERT语句
   ↓
SQLite数据库 (bbc_news.db)
   ↓
articles表
   ↓
【阶段3：数据服务】
   ↓
FastAPI路由
   ↓
SQLAlchemy查询
   ↓
Pydantic数据验证
   ↓
JSON响应
   ↓
【阶段4：客户端使用】
   ↓
HTTP客户端调用API
   ↓
获取JSON数据
   ↓
前端展示/后续处理
```

---

## 🧩 核心模块详解

### 模块1️⃣：配置管理 (`config.py`)

**作用**：集中管理所有配置参数

```python
# config.py
class Config:
    # 数据库配置
    DATABASE_URL = "sqlite:///./bbc_news.db"
    
    # 爬虫配置
    BBC_BASE_URL = 'https://www.bbc.com'
    CRAWLER_DELAY = 2  # 请求间隔
    MAX_ARTICLES_PER_RUN = 50  # 每次爬取数量
    
    # API配置
    API_PORT = 8000
```

**关键点**：
- ✅ 修改配置只需改一个文件
- ✅ 环境变量支持（生产/开发分离）
- ✅ 类型安全

---

### 模块2️⃣：数据库层

#### 2.1 数据库连接 (`api/database.py`)

```python
from sqlalchemy import create_engine
from config import Config

# 创建数据库引擎
engine = create_engine(Config.DATABASE_URL)

# 会话工厂
SessionLocal = sessionmaker(bind=engine)

# 依赖注入：每次请求获取新会话
def get_db():
    db = SessionLocal()
    try:
        yield db  # 给视图函数使用
    finally:
        db.close()  # 自动关闭
```

**职责**：
- 管理数据库连接
- 提供会话工厂
- 自动资源清理

---

#### 2.2 数据模型 (`api/models.py`)

```python
from sqlalchemy import Column, Integer, String, Text, DateTime

class Article(Base):
    __tablename__ = 'articles'
    
    # 字段定义
    id = Column(Integer, primary_key=True)
    title = Column(String(500), nullable=False)
    url = Column(String(1000), unique=True)  # 唯一约束
    content = Column(Text)
    category = Column(String(100))
    created_at = Column(DateTime, default=datetime.now)
```

**ORM映射**：
```
Python类 Article  →  数据库表 articles
类属性 title      →  字段 title VARCHAR(500)
实例 article      →  表中一行数据
```

**操作示例**：
```python
# 创建
article = Article(title="新闻标题", url="https://...")
db.add(article)
db.commit()

# 查询
articles = db.query(Article).filter(Article.category == 'News').all()

# 更新
article.title = "新标题"
db.commit()

# 删除
db.delete(article)
db.commit()
```

---

#### 2.3 数据验证 (`api/schemas.py`)

```python
from pydantic import BaseModel

class ArticleResponse(BaseModel):
    id: int
    title: str
    url: str
    content: str | None
    created_at: datetime
    
    class Config:
        from_attributes = True  # 允许从ORM对象创建
```

**作用**：
- ✅ API响应数据验证
- ✅ 自动类型转换
- ✅ 生成API文档
- ✅ 数据序列化（ORM对象→JSON）

---

### 模块3️⃣：爬虫层

#### 3.1 爬虫核心 (`crawler/bbc_spider.py`)

**完整爬取流程**：

```python
class BBCNewsCrawler:
    def crawl(self, max_articles=10):
        """主爬取流程"""
        
        # 步骤1：爬取首页，获取文章链接列表
        article_links = self.crawl_homepage()
        # 返回: [
        #   {'url': 'https://...', 'title': '...', 'category': 'News'},
        #   ...
        # ]
        
        articles = []
        for link in article_links[:max_articles]:
            # 步骤2：逐个爬取文章详情
            article = self.crawl_article_detail(link['url'])
            
            if article:
                articles.append(article)
            
            # 步骤3：礼貌延迟
            time.sleep(Config.CRAWLER_DELAY)
        
        return articles
    
    def crawl_homepage(self):
        """爬取首页链接"""
        # 1. 发送HTTP请求
        response = requests.get(
            'https://www.bbc.com',
            headers={'User-Agent': Config.USER_AGENT},
            timeout=15
        )
        
        # 2. 解析HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 3. 提取链接
        links = soup.find_all('a', href=True)
        
        # 4. 过滤和去重
        article_links = []
        for link in links:
            href = link.get('href')
            if self._is_article_url(href):
                article_links.append({
                    'url': self._normalize_url(href),
                    'title': link.get_text(strip=True),
                    'category': self._extract_category(href)
                })
        
        return article_links
    
    def crawl_article_detail(self, url):
        """爬取文章详情"""
        # 1. 获取页面
        html = self.get_page(url)
        soup = BeautifulSoup(html, 'html.parser')
        
        # 2. 提取各个字段
        return {
            'url': url,
            'title': self._extract_title(soup),
            'summary': self._extract_summary(soup),
            'content': self._extract_content(soup),
            'image_url': self._extract_image(soup),
            'published_at': self._extract_published_time(soup),
            'category': self._extract_category_from_url(url),
        }
```

**关键技术点**：

1. **HTML解析**：
```python
# 查找元素
title = soup.find('h1', {'id': 'main-heading'})
paragraphs = soup.find_all('p')

# 提取文本
text = element.get_text(strip=True)

# 获取属性
href = link.get('href')
src = img.get('src')
```

2. **数据清洗**：
```python
def _extract_content(self, soup):
    """提取正文"""
    content_parts = []
    
    # 查找主内容区
    main = soup.find('article') or soup.find('main')
    
    if main:
        # 提取所有段落
        for p in main.find_all('p'):
            text = p.get_text(strip=True)
            # 过滤太短的段落（可能是垃圾信息）
            if len(text) > 20:
                content_parts.append(text)
    
    return '\n\n'.join(content_parts)
```

---

#### 3.2 任务管理 (`crawler/tasks.py`)

```python
class CrawlerTask:
    def run(self, max_articles=10):
        """执行爬取任务"""
        
        # 1️⃣ 爬取数据
        spider = BBCNewsCrawler()
        articles = spider.crawl(max_articles)
        # 返回: [{title, url, content, ...}, ...]
        
        # 2️⃣ 保存到数据库
        db = SessionLocal()
        try:
            self.save_articles(articles, db)
        finally:
            db.close()
    
    def save_articles(self, articles_data, db):
        """保存文章到数据库"""
        for data in articles_data:
            # 检查是否已存在（根据URL去重）
            existing = db.query(Article).filter(
                Article.url == data['url']
            ).first()
            
            if existing:
                # 更新现有记录
                for key, value in data.items():
                    setattr(existing, key, value)
            else:
                # 创建新记录
                article = Article(**data)
                db.add(article)
        
        # 提交事务
        db.commit()
```

**数据入库流程**：

```
爬取的原始数据
   ↓
{
  'title': 'BBC新闻标题',
  'url': 'https://...',
  'content': '正文...',
  'category': 'News'
}
   ↓
检查URL是否已存在
   ↓
如果存在 → 更新记录 (UPDATE)
如果不存在 → 创建记录 (INSERT)
   ↓
Article对象 (ORM)
   ↓
db.add(article)
   ↓
db.commit()
   ↓
SQLAlchemy生成SQL
   ↓
INSERT INTO articles (title, url, content, category, created_at)
VALUES ('BBC新闻标题', 'https://...', '正文...', 'News', '2026-01-07 19:07:32')
   ↓
SQLite执行SQL
   ↓
数据写入 bbc_news.db
```

---

### 模块4️⃣：API服务层

#### 4.1 数据库操作 (`api/crud.py`)

```python
def get_articles(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    keyword: str = None,
    category: str = None
):
    """获取文章列表（带筛选和分页）"""
    
    # 1. 构建基础查询
    query = db.query(Article).filter(Article.is_active == True)
    
    # 2. 添加筛选条件
    if keyword:
        query = query.filter(
            Article.title.contains(keyword) |
            Article.content.contains(keyword)
        )
    
    if category:
        query = query.filter(Article.category == category)
    
    # 3. 分页和排序
    return query.order_by(
        desc(Article.created_at)
    ).offset(skip).limit(limit).all()
```

**SQL生成示例**：
```python
# Python调用
articles = get_articles(db, skip=0, limit=10, keyword='politics', category='News')

# 生成的SQL
"""
SELECT * FROM articles
WHERE is_active = 1
  AND (title LIKE '%politics%' OR content LIKE '%politics%')
  AND category = 'News'
ORDER BY created_at DESC
LIMIT 10 OFFSET 0;
"""
```

---

#### 4.2 FastAPI路由 (`api/main.py`)

```python
@app.get("/api/articles", response_model=ArticleListResponse)
def list_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str = Query(None),
    category: str = Query(None),
    db: Session = Depends(get_db)  # 依赖注入
):
    """
    获取文章列表API
    """
    # 1. 计算分页参数
    skip = (page - 1) * page_size
    
    # 2. 查询数据库
    articles = crud.get_articles(
        db=db,
        skip=skip,
        limit=page_size,
        keyword=keyword,
        category=category
    )
    # 返回: [Article对象1, Article对象2, ...]
    
    # 3. 获取总数
    total = crud.get_total_count(db, keyword, category)
    
    # 4. 返回响应（Pydantic自动验证和序列化）
    return {
        'total': total,
        'page': page,
        'page_size': page_size,
        'articles': articles  # ORM对象自动转JSON
    }
```

**API请求处理流程**：

```
客户端请求
   ↓
GET /api/articles?page=1&keyword=tech&category=News
   ↓
FastAPI路由匹配
   ↓
@app.get("/api/articles")
   ↓
参数验证（Query）
   ↓
依赖注入（get_db()提供数据库会话）
   ↓
list_articles()函数执行
   ↓
调用 crud.get_articles()
   ↓
SQLAlchemy查询数据库
   ↓
返回 [Article对象1, Article对象2, ...]
   ↓
Pydantic序列化
   ↓
Article对象 → ArticleResponse(Pydantic模型)
   ↓
转换为JSON
   ↓
{
  "total": 50,
  "page": 1,
  "page_size": 20,
  "articles": [
    {"id": 1, "title": "...", "url": "...", ...},
    {"id": 2, "title": "...", "url": "...", ...}
  ]
}
   ↓
HTTP响应
   ↓
Content-Type: application/json
   ↓
客户端接收JSON数据
```

---

## 🔀 代码执行路径

### 场景1：运行爬虫任务

**命令**：
```bash
python -m crawler.tasks
```

**执行路径**：

```
1. crawler/tasks.py __main__
   ↓
2. CrawlerTask().run()
   ↓
3. BBCNewsCrawler().crawl()
   ├─ 3.1 crawl_homepage()
   │   ├─ requests.get('https://www.bbc.com')
   │   ├─ BeautifulSoup解析HTML
   │   └─ 返回文章链接列表
   │
   └─ 3.2 对每个链接: crawl_article_detail()
       ├─ requests.get(article_url)
       ├─ 提取title, content, image等
       └─ 返回文章数据字典
   ↓
4. save_articles(articles, db)
   ├─ for each article:
   │   ├─ 检查URL是否存在
   │   ├─ Article(**data) 创建ORM对象
   │   └─ db.add(article)
   │
   └─ db.commit()  # 执行SQL INSERT
   ↓
5. SQLite写入数据
   ↓
6. 完成
```

**文件调用关系**：
```
crawler/tasks.py
  └─ import BBCNewsCrawler from crawler.bbc_spider
       └─ import Config from config
  └─ import SessionLocal from api.database
  └─ import Article from api.models
```

---

### 场景2：启动API服务

**命令**：
```bash
python run.py
```

**执行路径**：

```
1. run.py
   ↓
2. uvicorn.run("api.main:app")
   ↓
3. 加载 api/main.py
   ↓
4. FastAPI应用初始化
   ├─ 导入路由
   ├─ 加载中间件（CORS等）
   └─ 创建数据库表（models.Base.metadata.create_all）
   ↓
5. 监听 http://0.0.0.0:8000
   ↓
6. 等待HTTP请求...
```

---

### 场景3：API请求处理

**用户操作**：
```bash
curl http://localhost:8000/api/articles?keyword=tech
```

**执行路径**：

```
1. HTTP请求到达
   GET /api/articles?keyword=tech
   ↓
2. Uvicorn接收请求
   ↓
3. FastAPI路由匹配
   @app.get("/api/articles")
   ↓
4. 执行 list_articles()
   ├─ 参数解析: keyword = "tech"
   ├─ 依赖注入: db = get_db() → SessionLocal()
   │   ↓
   │   api/database.py: get_db()
   │   └─ yield db会话
   │
   ├─ 调用 crud.get_articles(db, keyword="tech")
   │   ↓
   │   api/crud.py: get_articles()
   │   ├─ query = db.query(Article)
   │   ├─ query = query.filter(Article.title.contains("tech"))
   │   └─ return query.all()  # 执行SQL
   │       ↓
   │       SQLAlchemy → SQLite
   │       SELECT * FROM articles WHERE title LIKE '%tech%'
   │       ↓
   │       返回 [Article对象1, Article对象2]
   │
   └─ 返回数据
       ↓
5. Pydantic验证和序列化
   [Article对象] → [ArticleResponse模型] → JSON
   ↓
6. HTTP响应
   Content-Type: application/json
   {
     "total": 10,
     "articles": [...]
   }
   ↓
7. 客户端接收JSON
```

**涉及文件**：
```
api/main.py (路由定义)
  ↓
api/crud.py (数据库查询)
  ↓
api/models.py (ORM模型)
  ↓
api/database.py (数据库连接)
  ↓
api/schemas.py (数据验证)
```

---

## 🎬 实际运行示例

### 示例1：完整爬取流程

**执行命令**：
```bash
python -m crawler.tasks
```

**日志输出解析**：
```
INFO:__main__:开始BBC新闻爬取任务
  ↑ 任务启动

INFO:crawler.bbc_spider:开始爬取BBC首页...
  ↑ 访问 https://www.bbc.com

INFO:crawler.bbc_spider:从首页找到 50 篇文章链接
  ↑ HTML解析完成，提取到50个链接

INFO:crawler.bbc_spider:进度: 1/10
INFO:crawler.bbc_spider:爬取文章: https://www.bbc.com/...
  ↑ 开始爬取第1篇文章详情

INFO:crawler.bbc_spider:成功爬取: The US ran a war game...
  ↑ 文章解析成功

[2秒延迟]  ← Config.CRAWLER_DELAY

INFO:crawler.bbc_spider:进度: 2/10
  ↑ 继续下一篇...

INFO:crawler.bbc_spider:爬取完成，成功获取 10 篇文章
  ↑ 爬虫工作完成

INFO:__main__:新增文章: The US ran a war game...
INFO:__main__:新增文章: Innovation
  ↑ 开始保存到数据库

INFO:__main__:数据库保存成功 - 新增: 10, 更新: 0, 跳过: 0
  ↑ 数据库写入完成
  
INFO:__main__:爬取任务完成
  ↑ 整个任务结束
```

**数据库变化**：
```sql
-- 爬取前
SELECT COUNT(*) FROM articles;  -- 0

-- 爬取后
SELECT COUNT(*) FROM articles;  -- 10

-- 查看新增数据
SELECT id, title, category FROM articles;
/*
1 | The US ran a war game... | General
2 | Innovation | General
3 | NewsNews | News
...
*/
```

---

### 示例2：API查询流程

**客户端请求**：
```bash
curl "http://localhost:8000/api/articles?page=1&page_size=3&category=News"
```

**服务端处理**：

1. **接收请求**
```
GET /api/articles?page=1&page_size=3&category=News
```

2. **参数解析**
```python
page = 1
page_size = 3
category = "News"
```

3. **计算分页**
```python
skip = (1 - 1) * 3 = 0
```

4. **查询数据库**
```python
articles = crud.get_articles(
    db=db,
    skip=0,
    limit=3,
    category="News"
)
```

5. **生成SQL**
```sql
SELECT * FROM articles
WHERE is_active = 1 AND category = 'News'
ORDER BY created_at DESC
LIMIT 3 OFFSET 0;
```

6. **数据库返回**
```python
[
  <Article id=10 title="NewsNews">,
  <Article id=9 title="NewsNews">,
  <Article id=8 title="NewsNews">
]
```

7. **序列化输出**
```json
{
  "total": 8,
  "page": 1,
  "page_size": 3,
  "articles": [
    {
      "id": 10,
      "title": "NewsNews",
      "url": "https://www.bbc.com/news/wales/wales_politics",
      "content": "...",
      "category": "News",
      "created_at": "2026-01-07T19:07:32.088399"
    },
    ...
  ]
}
```

8. **HTTP响应**
```
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 2048

{上面的JSON数据}
```

---

## 📊 关键技术栈总结

| 层级 | 技术 | 作用 | 文件 |
|------|------|------|------|
| **爬虫层** | requests | HTTP请求 | bbc_spider.py |
| | BeautifulSoup4 | HTML解析 | bbc_spider.py |
| | lxml | 高性能解析器 | bbc_spider.py |
| **数据层** | SQLAlchemy | ORM框架 | database.py, models.py |
| | SQLite | 数据库 | bbc_news.db |
| **服务层** | FastAPI | Web框架 | main.py |
| | Pydantic | 数据验证 | schemas.py |
| | Uvicorn | ASGI服务器 | run.py |
| **工具层** | APScheduler | 定时任务 | tasks.py |
| | python-dotenv | 环境变量 | config.py |

---

## 🎯 数据流转核心要点

### 1. 爬取阶段
```python
BBC网站 → HTTP请求 → HTML响应 → BeautifulSoup解析 → 数据字典
```

### 2. 入库阶段
```python
数据字典 → Article对象 → db.add() → db.commit() → SQL INSERT → SQLite
```

### 3. 查询阶段
```python
API请求 → FastAPI路由 → CRUD函数 → SQLAlchemy查询 → ORM对象 → Pydantic → JSON
```

### 4. 去重机制
```python
# 基于URL唯一性
existing = db.query(Article).filter(Article.url == new_url).first()
if existing:
    更新记录
else:
    创建新记录
```

---

## 🔧 调试技巧

### 1. 查看爬取的原始数据
```python
# 在 bbc_spider.py 的 crawl() 中添加
print(json.dumps(articles, indent=2, ensure_ascii=False))
```

### 2. 查看生成的SQL
```python
# 在 config.py 中设置
engine = create_engine(DATABASE_URL, echo=True)
# 会输出所有SQL语句
```

### 3. 测试单个API端点
```bash
# 直接访问
curl http://localhost:8000/api/articles | python3 -m json.tool

# 查看响应头
curl -I http://localhost:8000/api/articles
```

### 4. 检查数据库内容
```bash
sqlite3 bbc_news.db
> .schema articles  # 查看表结构
> SELECT * FROM articles LIMIT 3;  # 查看数据
> .quit
```

---

## 📚 延伸阅读

1. **SQLAlchemy ORM文档**：理解对象关系映射
2. **FastAPI官方文档**：学习依赖注入和路由
3. **BeautifulSoup文档**：掌握HTML解析技巧
4. **Pydantic文档**：了解数据验证机制

---

**本文档完整梳理了从爬虫、入库到查询的全流程，希望能帮助你深入理解项目架构！** 🚀
