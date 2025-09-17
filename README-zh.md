# 智能新闻网站全站采集系统
### About 部分：
Description: "🚀 智能新闻网站全站采集系统 - 基于自定义框架的专业级新闻内容采集工具",旨在高效、全面地抓取各类新闻网站的内容。     
该系统具备多层级页面爬取能力，能够自动识别详情页与列表页，智能提取文章标题、发布时间、正文内容等关键信息，并支持并发处理以提高采集效率。     
无论是媒体监测、内容分析还是数据挖掘，本系统都能提供稳定的新闻数据采集支持，帮助用户快速获取全网相关新闻信息。    
### 功能特点
全站深度爬取：支持多层级页面递归采集，深入获取网站所有相关内容  
智能页面识别：自动区分详情页与列表页，针对性处理不同类型页面   
高效并发处理：基于多进程和线程池的并发机制，大幅提升采集效率   
URL 规范化处理：自动将相对 URL 转换为绝对 URL，确保链接有效性    
数据去重机制：避免重复采集相同内容，优化存储和处理效率  
完善的错误处理：详细的日志记录和错误处理机制，确保系统稳定运行  
Redis 队列支持：通过 Redis 实现任务队列，支持分布式部署和任务调度  
### 技术栈
GitHub Topics 建议：    
web-scraping, crawler,newspaper,data-extraction,full-site, drissionpage, beautifulsoup   
核心框架：Python 3.8+     
网页渲染与交互：DrissionPage     
HTML 解析：BeautifulSoup    
文章提取：Newspaper3k     
并发处理：multiprocessing, concurrent.futures     
任务队列：Redis   
url分类：gerapy_auto_extractor  
### 安装指南
#### 前置要求
Python 3.8 或更高版本     
Redis 服务器（用于任务队列）    
Microsoft Edge 浏览器（用于页面渲染）   
Mysql数据库
#### 安装步骤
1、克隆仓库到本地    
git clone https://github.com/zhangzib123/SiteWideNewsCrawler     
2、进入克隆下来的仓库目录    
cd SiteWideNewsCrawler   
3、安装依赖   
将zzsn.zip解压，放到conda虚拟环境下     
4、修改代码中 Redis 相关配置：  
REDIS_HOST = 'your_redis_host'  # Redis主机地址  
REDIS_PORT = 6379  # Redis端口     
REDIS_DB = 0  # Redis数据库编号      
REDIS_PASSWORD = 'your_redis_password'  # Redis密码    
5、安装浏览器  
确保 Microsoft Edge 浏览器已安装在默认路径，或修改代码中的浏览器路径配置：    
co.set_browser_path(r'path_to_your_edge_browser.exe')    
6、配置Mysql数据库     
query_results = MySQL.query_by_column_code(code, 'collection_base')  
获取pSid，infoSourceName，sid，columnName，code，columnAddress（根据需要，可以自定义修改值）   
### 使用方法     
启动 Redis 服务器     
向 Redis 队列添加任务   
使用redis-cli添加任务示例    
redis-cli -h your_redis_host -p 6379     
LPUSH spider_code_queue "your_news_site_code"    
启动采集系统   
python Full-Site-Scraping.py     
系统将自动从 Redis 队列获取任务并开始采集     
### 文件清单     
✅ README.md - 详细的项目说明文档  
✅ zzsn.zip- 虚拟环境     
✅ base- 基础工具类    
✅ .gitignore - Git忽略文件规则     
✅ LICENSE - MIT 开源协议     
✅ CONTRIBUTING.md - 贡献指南     
✅Full-Site-Scraping.py - 核心采集程序  
### 配置说明     
主要可配置参数：     
MAX_CONCURRENT_PROCESSES：最大并发进程数，默认为 6   
QUEUE_NAME：Redis 队列名称，默认为'spider_code_queue'     
浏览器相关配置：可修改浏览器路径和启动参数    
爬取深度：默认最大爬取深度为 6 层，可在代码中调整   
### 注意事项     
请遵守目标网站的 robots.txt 规则和使用条款  
合理设置爬取频率，避免对目标网站造成过大压力   
大规模爬取可能需要获得网站所有者的许可  
本工具仅用于合法用途和学习研究  
### 许可证  
本项目采用 MIT 许可证 - 详见LICENSE文件  
### 贡献指南     
欢迎通过 Issue 或 Pull Request 参与本项目的开发。请先阅读CONTRIBUTING.md了解贡献规范。    
