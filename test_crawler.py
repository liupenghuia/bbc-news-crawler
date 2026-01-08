"""
测试爬虫功能（不连接数据库）
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crawler.bbc_spider import BBCNewsCrawler

def test_crawler():
    """测试爬虫"""
    print("=" * 60)
    print("测试BBC新闻爬虫")
    print("=" * 60)
    
    crawler = BBCNewsCrawler()
    
    # 测试爬取首页链接
    print("\n1. 测试爬取首页链接...")
    articles = crawler.crawl_homepage()
    print(f"✅ 找到 {len(articles)} 个文章链接")
    
    if articles:
        print("\n前5个链接:")
        for i, article in enumerate(articles[:5], 1):
            print(f"  {i}. {article['title']}")
            print(f"     URL: {article['url']}")
            print(f"     分类: {article['category']}")
    
    # 测试爬取详情
    if articles:
        print("\n2. 测试爬取文章详情...")
        test_url = articles[0]['url']
        article_detail = crawler.crawl_article_detail(test_url)
        
        if article_detail:
            print(f"✅ 成功爬取文章详情")
            print(f"\n标题: {article_detail['title']}")
            print(f"分类: {article_detail['category']}")
            print(f"摘要: {article_detail['summary'][:100] if article_detail['summary'] else '无'}...")
            print(f"内容长度: {len(article_detail['content'])} 字符")
            print(f"图片: {article_detail['image_url'] or '无'}")
            print(f"发布时间: {article_detail['published_at'] or '未知'}")
        else:
            print("❌ 爬取详情失败")
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == '__main__':
    test_crawler()
