"""
BBC新闻爬虫
"""
import requests
from bs4 import BeautifulSoup
import time
from datetime import datetime
from typing import List, Dict, Optional
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BBCNewsCrawler:
    """BBC新闻爬虫"""
    
    def __init__(self):
        self.base_url = Config.BBC_BASE_URL
        self.headers = {
            'User-Agent': Config.USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def get_page(self, url: str) -> Optional[str]:
        """获取页面HTML"""
        try:
            response = self.session.get(
                url,
                timeout=Config.REQUEST_TIMEOUT,
                allow_redirects=True
            )
            response.raise_for_status()
            return response.text
        except Exception as e:
            logger.error(f"获取页面失败 {url}: {e}")
            return None
    
    def crawl_homepage(self) -> List[Dict]:
        """爬取BBC首页的新闻链接"""
        logger.info("开始爬取BBC首页...")
        
        html = self.get_page(self.base_url)
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        articles = []
        
        # 查找所有文章链接
        # BBC使用多种链接格式，需要灵活处理
        link_elements = soup.find_all('a', href=True)
        
        seen_urls = set()
        
        for link in link_elements:
            href = link.get('href', '')
            
            # 过滤有效的新闻链接
            if not href:
                continue
            
            # 补全URL
            if href.startswith('/'):
                full_url = self.base_url + href
            elif href.startswith('http'):
                full_url = href
            else:
                continue
            
            # 只爬取BBC新闻文章
            if 'bbc.com' not in full_url:
                continue
            
            # 过滤非文章页面
            exclude_patterns = ['#', 'mailto:', 'javascript:', '/weather/', '/sport/football/tables']
            if any(pattern in full_url for pattern in exclude_patterns):
                continue
            
            # 去重
            if full_url in seen_urls:
                continue
            seen_urls.add(full_url)
            
            # 尝试提取标题
            title = link.get_text(strip=True)
            if not title or len(title) < 10:  # 标题太短，可能不是文章
                continue
            
            # 尝试提取分类
            category = self._extract_category_from_url(full_url)
            
            articles.append({
                'url': full_url,
                'title': title,
                'category': category,
            })
            
            if len(articles) >= Config.MAX_ARTICLES_PER_RUN:
                break
        
        logger.info(f"从首页找到 {len(articles)} 篇文章链接")
        return articles
    
    def crawl_article_detail(self, url: str) -> Optional[Dict]:
        """爬取文章详情"""
        logger.info(f"爬取文章: {url}")
        
        html = self.get_page(url)
        if not html:
            return None
        
        soup = BeautifulSoup(html, 'html.parser')
        
        try:
            # 提取标题
            title = self._extract_title(soup)
            
            # 提取摘要
            summary = self._extract_summary(soup)
            
            # 提取正文
            content = self._extract_content(soup)
            
            # 提取图片
            image_url = self._extract_image(soup)
            
            # 提取时间
            published_at = self._extract_published_time(soup)
            
            # 提取分类
            category = self._extract_category_from_url(url)
            
            article_data = {
                'url': url,
                'title': title,
                'summary': summary,
                'content': content,
                'image_url': image_url,
                'published_at': published_at,
                'category': category,
                'source': 'BBC',
            }
            
            logger.info(f"成功爬取: {title}")
            return article_data
            
        except Exception as e:
            logger.error(f"解析文章失败 {url}: {e}")
            return None
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """提取标题"""
        # 尝试多种选择器
        selectors = [
            ('h1', {'id': 'main-heading'}),
            ('h1', {}),
            ('title', {}),
        ]
        
        for tag, attrs in selectors:
            element = soup.find(tag, attrs)
            if element:
                return element.get_text(strip=True)
        
        return "无标题"
    
    def _extract_summary(self, soup: BeautifulSoup) -> str:
        """提取摘要"""
        # BBC的摘要通常在特定位置
        summary_selectors = [
            ('p', {'class': 'ssrcss-1q0x1qg-Paragraph'}),
            ('div', {'data-component': 'text-block'}),
            ('p', {'class': 'summary'}),
        ]
        
        for tag, attrs in summary_selectors:
            element = soup.find(tag, attrs)
            if element:
                return element.get_text(strip=True)
        
        # 如果没找到，返回第一个段落
        first_p = soup.find('p')
        return first_p.get_text(strip=True) if first_p else ""
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """提取正文内容"""
        content_parts = []
        
        # BBC文章通常在article标签或main标签中
        article_container = soup.find('article') or soup.find('main')
        
        if article_container:
            paragraphs = article_container.find_all('p')
            for p in paragraphs:
                text = p.get_text(strip=True)
                if text and len(text) > 20:  # 过滤太短的段落
                    content_parts.append(text)
        
        return '\n\n'.join(content_parts)
    
    def _extract_image(self, soup: BeautifulSoup) -> Optional[str]:
        """提取头图"""
        # 查找第一张有意义的图片
        img_selectors = [
            ('img', {'data-testid': 'image'}),
            ('img', {'class': 'ssrcss-evoj7m-Image'}),
            ('img', {}),
        ]
        
        for tag, attrs in img_selectors:
            img = soup.find(tag, attrs)
            if img:
                src = img.get('src') or img.get('data-src')
                if src and src.startswith('http'):
                    return src
        
        return None
    
    def _extract_published_time(self, soup: BeautifulSoup) -> Optional[datetime]:
        """提取发布时间"""
        time_element = soup.find('time')
        if time_element:
            datetime_str = time_element.get('datetime')
            if datetime_str:
                try:
                    return datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
                except:
                    pass
        return None
    
    def _extract_category_from_url(self, url: str) -> str:
        """从URL提取分类"""
        url_lower = url.lower()
        
        categories = {
            '/news/': 'News',
            '/sport/': 'Sport',
            '/business/': 'Business',
            '/technology/': 'Technology',
            '/science/': 'Science',
            '/entertainment/': 'Entertainment',
            '/health/': 'Health',
            '/world/': 'World',
            '/uk/': 'UK',
        }
        
        for pattern, category in categories.items():
            if pattern in url_lower:
                return category
        
        return 'General'
    
    def crawl(self, max_articles: int = None) -> List[Dict]:
        """
        执行完整爬取流程
        1. 爬取首页链接
        2. 爬取每篇文章详情
        """
        max_articles = max_articles or Config.MAX_ARTICLES_PER_RUN
        
        # 1. 获取文章链接
        article_links = self.crawl_homepage()
        
        # 2. 爬取详情
        articles = []
        for i, link_info in enumerate(article_links[:max_articles], 1):
            logger.info(f"进度: {i}/{len(article_links[:max_articles])}")
            
            article = self.crawl_article_detail(link_info['url'])
            if article:
                articles.append(article)
            
            # 礼貌爬取
            time.sleep(Config.CRAWLER_DELAY)
        
        logger.info(f"爬取完成，成功获取 {len(articles)} 篇文章")
        return articles


if __name__ == '__main__':
    # 测试爬虫
    crawler = BBCNewsCrawler()
    articles = crawler.crawl(max_articles=5)
    
    print(f"\n成功爬取 {len(articles)} 篇文章:")
    for article in articles:
        print(f"- {article['title']}")
