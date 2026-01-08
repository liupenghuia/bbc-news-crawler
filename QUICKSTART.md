# 🚀 快速使用指南

## 📋 项目已创建完成！

项目位置: `/Users/a58/.gemini/antigravity/scratch/bbc-news-crawler`

## ⚡ 快速开始（3步走）

### 步骤1：安装依赖

```bash
cd /Users/a58/.gemini/antigravity/scratch/bbc-news-crawler
pip install -r requirements.txt
```

### 步骤2：配置数据库

#### 选项A：使用SQLite（最简单，无需配置）

编辑 `config.py` 第14行左右，改为：

```python
# MySQL配置（注释掉）
# DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# SQLite配置（本地文件数据库）
DATABASE_URL = "sqlite:///./bbc_news.db"
```

#### 选项B：使用远程MySQL

编辑 `config.py` 的数据库配置：

```python
DB_HOST = 'your-server.com'     # 改成你的服务器地址
DB_USER = 'your_username'        # 改成你的用户名
DB_PASSWORD = 'your_password'    # 改成你的密码  
DB_NAME = 'bbc_news'             # 数据库名
```

### 步骤3：初始化数据库

```bash
python init_db.py
```

## 🎯 使用方式

### 方式1：测试爬虫（不连数据库）

```bash
python test_crawler.py
```

### 方式2：完整爬取并存储

```bash
# 爬取10篇文章并存入数据库
python -m crawler.tasks
```

### 方式3：启动API服务

```bash
# 启动FastAPI服务
python run.py
```

然后访问：
- **API文档**: http://localhost:8000/docs （Swagger界面）
- **获取文章**: http://localhost:8000/api/articles
- **获取统计**: http://localhost:8000/api/statistics

## 📡 API接口示例

### 1. 获取文章列表

```bash
# 获取前20篇
curl http://localhost:8000/api/articles

# 搜索关键词
curl "http://localhost:8000/api/articles?keyword=technology"

# 按分类筛选
curl "http://localhost:8000/api/articles?category=Sport"

# 分页
curl "http://localhost:8000/api/articles?page=2&page_size=10"
```

### 2. 获取单篇文章

```bash
curl http://localhost:8000/api/articles/1
```

### 3. 获取所有分类

```bash
curl http://localhost:8000/api/categories
```

### 4. 获取统计信息

```bash
curl http://localhost:8000/api/statistics
```

### 5. 手动触发爬虫

```bash
curl -X POST "http://localhost:8000/api/crawler/trigger?max_articles=20"
```

## 🔧 定制化配置

编辑 `config.py`:

```python
# 爬虫设置
CRAWLER_DELAY = 2              # 爬取间隔（秒）
MAX_ARTICLES_PER_RUN = 50      # 每次最大爬取数

# API设置
API_PORT = 8000                # API端口

# 定时任务
CRAWL_SCHEDULE_HOUR = 8        # 每天几点自动爬取
```

## 📊 数据查看

### 使用API查看

浏览器访问: http://localhost:8000/docs

### 使用Python查看

```python
import requests

# 获取数据
response = requests.get('http://localhost:8000/api/articles')
data = response.json()

print(f"共有 {data['total']} 篇文章")
for article in data['articles']:
    print(f"- {article['title']}")
```

### 直接查看数据库（SQLite）

```bash
sqlite3 bbc_news.db
> SELECT COUNT(*) FROM articles;
> SELECT title, category FROM articles LIMIT 5;
```

## ⚠️ 注意事项

1. **首次使用建议**：先用SQLite测试，确保爬虫正常工作
2. **爬取频率**：不要设置太短的 CRAWLER_DELAY，避免被封IP
3. **数据量**：首次测试建议少爬几篇（5-10篇）
4. **合法使用**：仅用于学习研究，不用于商业用途

## 🐛 常见问题

### 爬虫测试失败？
- 检查网络连接
- BBC可能临时不可访问
- 增加 REQUEST_TIMEOUT

### 数据库连接失败？
- 检查 config.py 配置
- 确保数据库服务已启动
- SQLite无需配置，直接可用

### API启动失败？
- 检查端口8000是否被占用
- 修改 config.py 中的 API_PORT

## 📞 需要帮助？

查看详细文档: `README.md`
