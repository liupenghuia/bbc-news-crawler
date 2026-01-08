"""
快速测试爬虫（只需requests和beautifulsoup4）
"""
import sys

print("正在测试基础库...")

try:
    import requests
    print("✅ requests已安装")
except:
    print("❌ requests未安装，请运行: pip install requests")
    sys.exit(1)

try:
    from bs4 import BeautifulSoup  
    print("✅ beautifulsoup4已安装")
except:
    print("❌ beautifulsoup4未安装，请运行: pip install beautifulsoup4")
    sys.exit(1)

print("\n开始测试BBC爬虫...")
print("=" * 60)

# 简单测试
url = 'https://www.bbc.com'
headers = {'User-Agent': 'Mozilla/5.0'}

try:
    response = requests.get(url, headers=headers, timeout=10)
    print(f"✅ 成功访问BBC首页，状态码: {response.status_code}")
    
    soup = BeautifulSoup(response.text, 'html.parser')
    title = soup.find('title')
    print(f"✅ 页面标题: {title.text if title else '未找到'}")
    
    # 查找链接
    links = soup.find_all('a', href=True)
    news_links = [link for link in links if '/news/' in link.get('href', '')]
    print(f"✅ 找到 {len(news_links)} 个新闻链接")
    
    if news_links:
        print("\n前5个新闻链接:")
        for i, link in enumerate(news_links[:5], 1):
            print(f"  {i}. {link.get_text(strip=True)[:50]}")
            
    print("\n" + "=" * 60)
    print("✅ 爬虫测试成功！")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
