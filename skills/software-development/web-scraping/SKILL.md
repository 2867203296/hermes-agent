---
name: web-scraping
description: 网页抓取：requests/BeautifulSoup/Scrapy/Selenium/反爬对策.
triggers:
  - 爬虫 / 抓取 / 采集
  - BeautifulSoup / Scrapy
  - 反爬 / 验证码
  - 数据采集
---

# 网页抓取

## 工具选型

```
静态页面 → requests + BeautifulSoup
动态页面 → Playwright/Selenium（渲染JS）
大规模抓取 → Scrapy（框架）
API 抓取 → requests + 复制 cURL
```

## BeautifulSoup

```python
from bs4 import BeautifulSoup
import requests

soup = BeautifulSoup(html, 'html.parser')

# 选择器
soup.find('div', class_='content')
soup.find_all('a')                    # 所有链接
soup.select('div.content > p')       # CSS选择器
soup.select_one('#main-title')       # 第一个匹配

# 提取
tag.text          # 文本内容
tag['href']       # 属性
tag.get('data-id')# 安全获取属性
```

## 请求头伪装

```python
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
    'Accept': 'text/html,application/xhtml+xml',
    'Accept-Language': 'zh-CN,zh;q=0.9',
    'Referer': 'https://www.google.com/',
}
resp = requests.get(url, headers=headers, timeout=10)
```

## 反爬对策

```
1. User-Agent 伪装
2. 请求间隔（time.sleep(random.uniform(1,3))）
3. IP 代理池
4. Cookie 维持会话
5. 验证码识别（简单的手动，复杂的用服务）
6. 逆向 API（比爬网页更稳定）

你的强项：逆向 API！
与其爬网页 → 不如抓 API（即梦/豆包的经验直接用）
```

## Scrapy 框架

```python
import scrapy

class MySpider(scrapy.Spider):
    name = 'myspider'
    start_urls = ['http://example.com']

    def parse(self, response):
        for item in response.css('div.item'):
            yield {
                'title': item.css('h2::text').get(),
                'price': item.css('.price::text').get(),
            }
        next_page = response.css('a.next::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)
```

## 你的优势方向

```
你已有的"逆向 API"技能 → 比传统爬虫高级

传统爬虫：解析HTML → 结构变就挂 → 维护成本高
逆向 API：抓取内部接口 → 数据结构化 → 稳定

即梦逆向 API 的经验可以复用：
- F12 → Network → 找 XHR 请求
- 复制 cURL → 转 Python requests
- Cookie 维持 → 频率控制
```
