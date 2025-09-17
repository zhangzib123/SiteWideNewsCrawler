# Intelligent News Website Full-Site Crawling System

### About Section:

Description: "🚀 Intelligent News Website Full-Site Crawling System - A professional-grade news content crawling tool based on a custom framework", designed to efficiently and comprehensively crawl content from various news websites.     
The system has multi-level page crawling capabilities, can automatically identify detail pages and list pages, intelligently extract key information such as article titles, publication times, and main content, and supports concurrent processing to improve crawling efficiency.     
Whether for media monitoring, content analysis, or data mining, this system can provide stable news data crawling support, helping users quickly obtain relevant news information from the entire network.   
### Features

Full-site deep crawling: Supports multi-level page recursive crawling to deeply obtain all relevant content of the website   
Intelligent page recognition: Automatically distinguishes between detail pages and list pages, and processes different types of pages specifically   
Efficient concurrent processing: Based on multi-process and thread pool concurrent mechanisms, greatly improving crawling efficiency     
URL normalization: Automatically converts relative URLs to absolute URLs to ensure link validity     
Data deduplication mechanism: Avoids repeated crawling of the same content, optimizing storage and processing efficiency     
Comprehensive error handling: Detailed logging and error handling mechanisms to ensure system stability  
Redis queue support: Implements task queues through Redis, supporting distributed deployment and task scheduling     

### Technology Stack

GitHub Topics suggestions:   
web-scraping, crawler, newspaper, data-extraction, full-site, drissionpage, beautifulsoup    
Core framework: Python 3.8+  
Web page rendering and interaction: DrissionPage     
HTML parsing: BeautifulSoup  
Article extraction: Newspaper3k  
Concurrent processing: multiprocessing, concurrent.futures   
Task queue: Redis    
URL classification: gerapy_auto_extractor    

### Installation Guide

#### Prerequisites

Python 3.8 or higher     
Redis server (for task queue)    
Microsoft Edge browser (for page rendering)  
Mysql database   

#### Installation Steps

Clone the repository to local    
git clone https://github.com/zhangzib123/SiteWideNewsCrawler     
Enter the cloned repository directory    
cd SiteWideNewsCrawler   
Install dependencies     
Unzip zzsn.zip and place it in the conda virtual environment     
Modify Redis-related configurations in the code:     
REDIS_HOST = 'your_redis_host' # Redis host address  
REDIS_PORT = 6379 # Redis port   
REDIS_DB = 0 # Redis database number     
REDIS_PASSWORD = 'your_redis_password' # Redis password  
Install the browser  
Ensure that the Microsoft Edge browser is installed in the default path, or modify the browser path configuration in the code:   
co.set_browser_path(r'path_to_your_edge_browser.exe')    
Configure Mysql database     
query_results = MySQL.query_by_column_code(code, 'collection_base')  
Obtain pSid, infoSourceName, sid, columnName, code, columnAddress (values can be modified as needed)     

### Usage

Start the Redis server   
Add tasks to the Redis queue     
Example of adding tasks using redis-cli  
redis-cli -h your_redis_host -p 6379     
LPUSH spider_code_queue "your_news_site_code"    
Start the crawling system    
python Full-Site-Scraping.py    
The system will automatically obtain tasks from the Redis queue and start crawling   

### File List

✅ README.md - Detailed project description document  
✅ zzsn.zip - Virtual environment     
✅ base - Basic tool classes  
✅ .gitignore - Git ignore file rules     
✅ LICENSE - MIT open source license  
✅ CONTRIBUTING.md - Contribution guidelines  
✅ Full-Site-Scraping.py - Core crawling program  

### Configuration Instructions

Main configurable parameters:    
MAX_CONCURRENT_PROCESSES: Maximum number of concurrent processes, default is 6   
QUEUE_NAME: Redis queue name, default is 'spider_code_queue'     
Browser-related configurations: Can modify browser path and startup parameters   
Crawling depth: The default maximum crawling depth is 6 layers, which can be adjusted in the code    

### Notes

Please abide by the robots.txt rules and terms of use of the target website  
Set a reasonable crawling frequency to avoid putting excessive pressure on the target website    
Large-scale crawling may require permission from the website owner   
This tool is only for legal use and learning research    

### License

This project adopts the MIT License - see the LICENSE file for details   

### Contribution Guidelines

Contributions to this project through Issue or Pull Request are welcome. Please read CONTRIBUTING.md first to understand the contribution specifications.    