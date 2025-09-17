import html
import multiprocessing
import os
import re
import shutil  # 用于文件操作
import sys
import time
from typing import Union, List
from urllib.parse import urljoin, urlparse, urlunparse
import redis
import requests
from DrissionPage import ChromiumPage, ChromiumOptions
from bs4 import BeautifulSoup
from newspaper import Article
from gerapy_auto_extractor import is_detail
import warnings
import concurrent.futures
from requests import RequestException
from sklearn.exceptions import InconsistentVersionWarning

# 抑制特定警告
warnings.filterwarnings("ignore", category=InconsistentVersionWarning)

"""导入自定义模块 """
sys.path.append('..\\base')
# from comp import comp
# from comp import MySQL
from utils import utils
from Logger import logger


class Full_stack_collection:
    def __init__(self, code=None):
        """初始化方法，移除了锁相关代码"""
        try:
            if code is None:
                raise ValueError("编码参数不能为空")

            # 信息源配置信息查询
            query_results = MySQL.query_by_column_code(code, 'collection_base')
            if not query_results:
                raise ValueError(f"未找到编码为 {code} 的配置信息")

            detail_info = query_results[0]

            # 设置信息源属性
            self.pSid = detail_info['b.id']
            self.infoSourceName = detail_info['info_name']

            # 设置栏目属性
            self.sid = detail_info['id']
            self.columnName = detail_info['column_name']
            self.code = detail_info['code']
            self.columnAddress = detail_info['column_address']

            # 设置基础目录
            self.base_dir = os.getcwd()

        except ValueError as ve:
            logger.error(f"初始化失败: {str(ve)}")
            raise
        except Exception as e:
            logger.error(f"初始化过程中发生意外错误: {str(e)}", exc_info=True)
            raise

    def get_driver(self):
        """创建浏览器驱动"""
        try:
            co = ChromiumOptions().auto_port()
            # 设置Edge浏览器路径
            co.set_browser_path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
            # 添加禁止下载的设置
            co.set_argument('--disable-automatic-downloads')  # 禁止自动下载
            # 初始化浏览器页面
            driver = ChromiumPage(addr_or_opts=co)
            time.sleep(5)
            # 打开新标签页
            driver = driver.new_tab()
            logger.info("浏览器驱动创建成功")
            return driver
        except Exception as e:
            logger.error(f"浏览器驱动创建失败: {str(e)}", exc_info=True)
            raise

    def get_all_links(self, url, driver=None, html=None, same_domain_only=False):
        """提取页面所有链接"""
        try:
            if not url:
                logger.error("get_all_links：必须传入url参数")
                return []

            if html is not None:
                soup = BeautifulSoup(html, 'html.parser')
                hrefs = [tag.get('href', '') for tag in soup.find_all('a')]
            else:
                if not driver:
                    logger.error("get_all_links：不传入html时必须提供driver")
                    return []

                driver.get(url)
                time.sleep(5)
                a_elements = driver.eles('t:a')
                hrefs = [element.attr('href') for element in a_elements]

            # 链接过滤与绝对化
            links = []
            for href in hrefs:
                if not href or href.startswith(('#', 'javascript:', 'mailto:', 'tel:')):
                    continue
                absolute_url = self.convert_relative_to_absolute(url, href)
                if absolute_url:
                    links.append(absolute_url)

            if same_domain_only:
                try:
                    parsed_base = urlparse(url)
                    base_domain = parsed_base.netloc
                    links = [link for link in links if urlparse(str(link)).netloc == base_domain]
                except Exception as e:
                    logger.warning(f"域名过滤过程中发生错误: {str(e)}")

            unique_links = list(set(links))
            logger.info(f"从URL[{url}]提取到去重后链接{len(unique_links)}个")
            return unique_links
        except Exception as e:
            logger.error(f"get_all_links处理URL[{url}]失败: {str(e)}", exc_info=True)
            return []

    def convert_relative_to_absolute(self, base_url, relative_url):
        """将相对URL转换为绝对URL"""
        COMMON_FILE_SUFFIXES = (
            '.html', '.htm', '.php', '.jsp', '.asp', '.aspx',
            '.shtml', '.xhtml', '.xml', '.json', '.txt',
            '.pdf', '.doc', '.docx', '.xls', '.xlsx'
        )

        def is_file_url(parsed_url):
            path = parsed_url.path.strip()
            if not path:
                return False
            return any(path.endswith(suffix) for suffix in COMMON_FILE_SUFFIXES)

        def normalize_url(parsed_url):
            path = parsed_url.path.strip()
            if not path:
                return parsed_url
            if is_file_url(parsed_url):
                if path.endswith('/'):
                    path = path[:-1]
            else:
                if not path.endswith('/'):
                    path = path + '/'
            return parsed_url._replace(path=path)

        try:
            if base_url and relative_url:
                parsed_base = urlparse(base_url)
                normalized_base = normalize_url(parsed_base)
                normalized_base_url = urlunparse(normalized_base)
                absolute_url = urljoin(normalized_base_url, relative_url)
                parsed_absolute = urlparse(absolute_url)
                normalized_absolute = normalize_url(parsed_absolute)
                absolute_url = urlunparse(normalized_absolute)
                return absolute_url
            elif relative_url:
                parsed_url = urlparse(relative_url)
                normalized_url = normalize_url(parsed_url)
                return urlunparse(normalized_url)
            else:
                return ""
        except (ValueError, AttributeError) as e:
            logger.warning(f"URL处理失败：base_url[{base_url}], relative_url[{relative_url}], 错误[{str(e)}]")
            return ""

    def classify_urls(self, url_list):
        """分类URL为详情页和列表/首页"""
        detail_pages = []
        list_or_home_pages = []
        failed_pages = []  # 记录访问失败的页面

        # 配置requests会话，可复用连接
        session = requests.Session()
        # 设置请求头，模拟浏览器
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive'
        }
        session.headers.update(headers)

        # 单个URL处理函数
        def process_url(url):
            nonlocal detail_pages, list_or_home_pages, failed_pages

            try:
                # 发送GET请求获取页面内容
                response = session.get(url, timeout=10)

                # 检查响应状态码，非200则视为失败
                if response.status_code != 200:
                    logger.warning(f"URL {url} 返回状态码: {response.status_code}，跳过处理")
                    failed_pages.append((url, response.status_code))
                    return

                # 获取页面HTML并判断类型
                html = response.text
                if is_detail(html):
                    detail_pages.append(url)
                else:
                    list_or_home_pages.append(url)
            except RequestException as e:
                # 捕获所有请求相关异常
                logger.warning(f"URL {url} 请求失败: {str(e)}")
                failed_pages.append((url, str(e)))
            except Exception as e:
                logger.warning(f"处理URL {url} 时发生未知错误: {str(e)}")

        try:
            # 使用线程池并发处理URL
            with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
                # 批量提交任务
                batch_size = 50
                for i in range(0, len(url_list), batch_size):
                    batch = url_list[i:i + batch_size]
                    executor.map(process_url, batch)

                    if i + batch_size < len(url_list):
                        time.sleep(1)

        finally:
            session.close()

        logger.info(
            f"URL分类完成：详情页{len(detail_pages)}个，列表/首页{len(list_or_home_pages)}个，访问失败{len(failed_pages)}个")
        return detail_pages, list_or_home_pages

    def article_parsing(self, article_driver, article_url, page_html=None, article_url_button=False):
        """解析文章内容"""
        try:
            if not article_url:
                logger.error("article_parsing：必须传入article_url参数")
                return []

            article = Article(article_url, keep_article_html=True)
            if not page_html:
                article_driver.get(article.url)
                time.sleep(5)
                raw_html = article_driver.html
                processed_html = html.unescape(raw_html)
                article.set_html(processed_html)
            else:
                processed_html = html.unescape(page_html)
                article.set_html(processed_html)
            article.parse()

            # 提取文章信息
            title = article.title or ""
            publish_date = article.publish_date.strftime("%Y-%m-%d %H:%M:%S") if article.publish_date else None
            content = article.text.strip()
            raw_html = article.article_html or ""
            content_with_tag = html.unescape(raw_html)
            content_with_tag = re.sub(r'[\u2003\u3000]', ' ', content_with_tag)
            article_source = article.article_source or ""
            pdf = article.pdf_urls or []

            # 检查标题和内容是否为空
            if not title or not content:
                logger.warning(f"文章标题或内容为空，不发送到kafka：URL[{article_url}]")
                return []

            # 构建文档信息
            doc_info = {
                'pSid': self.pSid,
                'uniqueCode': utils.get_uniqueCode(),
                'webSiteName': self.infoSourceName,
                'sid': self.sid,
                'code': self.code,
                'siteName': self.columnName,
                'columnAddress': self.columnAddress,
                'title': title,
                'sourceAddress': article_url,
                'publishDate': publish_date,
                'content': content,
                'contentWithTag': content_with_tag,
                'article_source': article_source,
                "fileList": [{"fileAddress": url} for url in pdf]
            }
            logger.info(f"成功解析文章：标题[{title}], URL[{article_url}]")

            # 发送到kafka并加入去重库
            # comp.send_kafka('crawlerInfo', doc_info)
            # comp.add_to_set(self.code, doc_info.get('title'))

            # 如需从文章页提取链接
            if article_url_button:
                list_urls = []
                urls = self.get_all_links(article_url, html=raw_html, same_domain_only=True)
                for classfiy_url in urls:
                    if isinstance(classfiy_url, bytes):
                        classfiy_url = classfiy_url.decode('utf-8')
                    # 访问分类URL
                    article_driver.get(classfiy_url)
                    # 判断是否为详情页
                    if is_detail(article_driver.html):
                        # 如果是详情页，解析文章
                        article_list_urls = self.article_parsing(article_driver, classfiy_url, article_driver.html,
                                                                 False)
                        list_urls.extend(article_list_urls)
                    else:
                        # 如果是列表页，添加到列表URL列表
                        list_urls.append(classfiy_url)
                return list_urls
            else:
                return []

        except Exception as e:
            logger.error(f"解析文章URL[{article_url}]失败: {str(e)}", exc_info=True)
            return []

    def list_create_or_override(self, depth: int) -> None:
        """创建或覆盖列表页文件（移除了锁）"""
        try:
            target_dir = os.path.join(self.base_dir, 'data_url', 'list')
            os.makedirs(target_dir, exist_ok=True)
            filename = f"{self.columnName}_list_data.txt"
            target_path = os.path.join(target_dir, filename)

            # 直接写入文件，不使用原子操作
            content = [
                f"种子url第{depth}层获取到的url",
                self.columnAddress
            ]
            with open(target_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(content))

            logger.info(f"列表页文件创建/覆盖成功：路径[{target_path}], 层级[{depth}]")
        except Exception as e:
            logger.error(f"列表页文件创建/覆盖失败（层级[{depth}]）: {str(e)}", exc_info=True)
            raise

    def list_read_prev_and_append_title(self, depth: int) -> List[str]:
        """读取上一层URL并追加标题（移除了锁）"""
        try:
            target_dir = os.path.join(self.base_dir, 'data_url', 'list')
            filename = f"{self.columnName}_list_data.txt"
            target_path = os.path.join(target_dir, filename)

            # 读取上一层URL
            prev_urls = self._get_previous_urls(target_path, "列表页")

            # 追加新层级标题
            if os.path.exists(target_path):
                with open(target_path, 'a', encoding='utf-8') as f:
                    f.write(f"\n种子url第{depth}层获取到的url")
                logger.info(f"列表页追加层级标题成功：路径[{target_path}], 层级[{depth}]")
            else:
                logger.warning(f"列表页文件不存在，无法追加标题（层级[{depth}]）：路径[{target_path}]")

            return prev_urls
        except Exception as e:
            logger.error(f"列表页读取/追加标题失败（层级[{depth}]）: {str(e)}", exc_info=True)
            return []

    def list_append_unique_urls(self, url_data: Union[str, List[str]]) -> None:
        """追加唯一URL到列表文件"""
        target_dir = os.path.join(self.base_dir, 'data_url', 'list')
        filename = f"{self.columnName}_list_data.txt"
        self._append_unique_urls(target_dir, filename, url_data, "列表页")

    def _get_previous_urls(self, file_path: str, page_type: str) -> List[str]:
        """读取上一层级的URL"""
        try:
            if not os.path.exists(file_path):
                logger.warning(f"{page_type}文件不存在：{file_path}")
                return []

            with open(file_path, 'r', encoding='utf-8') as f:
                lines = [line.strip() for line in f if line.strip()]

            title_pattern = re.compile(r'^种子url第\d+层获取到的url$')
            title_indices = [i for i, line in enumerate(lines) if title_pattern.match(line)]

            if not title_indices:
                logger.warning(f"{page_type}文件[{file_path}]中未找到层级标题")
                return []

            last_title_index = title_indices[-1]
            prev_urls = lines[last_title_index + 1:]
            logger.info(f"{page_type}文件[{file_path}]读取到上一层级URL共{len(prev_urls)}个")
            return prev_urls
        except Exception as e:
            logger.error(f"{page_type}文件[{file_path}]读取失败: {str(e)}", exc_info=True)
            return []

    def _append_unique_urls(self, target_dir: str, filename: str,
                            url_data: Union[str, List[str]], page_type: str) -> None:
        """追加唯一URL到文件（移除了锁）"""
        try:
            os.makedirs(target_dir, exist_ok=True)
            target_path = os.path.join(target_dir, filename)

            if not os.path.exists(target_path):
                logger.warning(f"{page_type}文件不存在，无法追加URL：{target_path}")
                return

            # 处理URL数据
            if isinstance(url_data, str):
                url_list = [url_data.strip()] if url_data.strip() else []
            elif isinstance(url_data, list):
                url_list = [url.strip() for url in url_data if url.strip()]
            else:
                raise ValueError(f"{page_type}URL数据类型错误，必须是字符串或列表")

            if not url_list:
                logger.warning(f"{page_type}没有有效的URL可追加")
                return

            # 读取已有URL并去重
            with open(target_path, 'r', encoding='utf-8') as f:
                lines = [line.strip() for line in f if line.strip()]
            title_pattern = re.compile(r'^种子url第\d+层获取到的url$')
            existing_urls = {line for line in lines if not title_pattern.match(line)}
            new_urls = [url for url in url_list if url not in existing_urls]

            if not new_urls:
                logger.info(f"{page_type}所有URL均已存在，无需追加：{target_path}")
                return

            # 直接追加新URL
            with open(target_path, 'a', encoding='utf-8') as f:
                f.write('\n' + '\n'.join(new_urls))

            logger.info(f"{page_type}已追加{len(new_urls)}个新URL：{target_path}")
        except Exception as e:
            logger.error(f"{page_type}URL追加失败: {str(e)}", exc_info=True)


# Redis配置
REDIS_HOST = '1.95.69.2'  # Redis主机地址
REDIS_PORT = 6380  # Redis端口
REDIS_DB = 0  # Redis数据库编号
QUEUE_NAME = 'spider_code_queue'  # 队列名称
MAX_CONCURRENT_PROCESSES = 6  # 最多同时运行6个爬虫进程


def process_spider(code):
    """处理单个code的爬虫函数（移除了线程）"""
    driver = None
    article_driver = None
    try:
        logger.info(f"开始处理code: {code}")
        spider = Full_stack_collection(code=code)
        driver = spider.get_driver()
        #article_driver = spider.get_driver()
        depth = 1
        # 初始化文件
        spider.list_create_or_override(depth)

        # 移除了线程函数，改为直接处理
        def process_list_urls(url_list, driver):
            """处理列表页URL（不再使用线程）"""
            for url in url_list:
                new_list_urls = []
                # 获取当前页面所有链接
                urls = spider.get_all_links(url, driver=driver, same_domain_only=True)
                for classfiy_url in urls:
                    if isinstance(classfiy_url, bytes):
                        classfiy_url = classfiy_url.decode('utf-8')
                    # 访问分类URL
                    driver.get(classfiy_url)
                    content_html = driver.html
                    # 判断是否为详情页
                    if is_detail(content_html):
                        # 如果是详情页，解析文章
                        article_list_urls = spider.article_parsing(article_driver, classfiy_url, content_html)
                        spider.list_append_unique_urls(article_list_urls)
                    else:
                        # 如果是列表页，添加到列表URL列表
                        new_list_urls.append(classfiy_url)
                # 批量添加去重后的URL
                spider.list_append_unique_urls(new_list_urls)

        # 多层级爬取
        while depth <= 6:
            depth += 1
            logger.info(f"code: {code} 开始处理第{depth - 1}层级数据")
            url_list = spider.list_read_prev_and_append_title(depth)
            # 直接调用函数，不再使用线程
            process_list_urls(url_list, driver)
            logger.info(f"code: {code} 第{depth - 1}层级数据处理完成")

        logger.info(f"code: {code} 处理完成")

    except Exception as e:
        logger.critical(f"code: {code} 爬虫异常终止: {str(e)}", exc_info=True)
    finally:
        # 确保资源释放
        try:
            if driver:
                driver.browser.quit()
                logger.info(f"code: {code} 列表页浏览器驱动已关闭")
            if article_driver:
                article_driver.browser.quit()
                logger.info(f"code: {code} 详情页浏览器驱动已关闭")
        except Exception as e:
            logger.error(f"code: {code} 关闭浏览器驱动失败: {str(e)}", exc_info=True)


def redis_listener():
    """Redis队列监听器（核心修改：达最大进程数时停止从Redis取数）"""
    # 连接Redis
    r = redis.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        db=REDIS_DB,
        password=''添加自己的密码
    )
    logger.info(f"已连接到Redis: {REDIS_HOST}:{REDIS_PORT}, 监听队列: {QUEUE_NAME}")

    # 存储正在运行的进程
    running_processes = []

    while True:
        try:
            # 1. 先清理已结束的进程（避免僵尸进程占用计数）
            running_processes = [p for p in running_processes if p.is_alive()]
            current_process_count = len(running_processes)
            logger.debug(f"当前活跃爬虫进程数: {current_process_count}/{MAX_CONCURRENT_PROCESSES}")

            # 2. 核心判断：仅当活跃进程数＜最大进程数时，才从Redis取数据
            if current_process_count < MAX_CONCURRENT_PROCESSES:
                # 从Redis阻塞读取数据（timeout=5：5秒无数据则返回None，避免永久阻塞）
                result = r.brpop(QUEUE_NAME, timeout=5)
                if result:
                    code = result[1].decode('utf-8')
                    logger.info(f"从Redis队列获取到code: {code}")

                    # 创建并启动新的爬虫进程
                    process = multiprocessing.Process(target=process_spider, args=(code,))
                    process.start()
                    running_processes.append(process)

                    logger.info(
                        f"已启动code: {code} 的爬虫进程（PID: {process.pid}），"
                        f"当前运行中进程数: {len(running_processes)}/{MAX_CONCURRENT_PROCESSES}"
                    )
                else:
                    # 无数据时短暂等待，避免循环过快占用CPU
                    logger.info("Redis队列暂无新数据，10秒后重试")
                    time.sleep(10)
            else:
                # 已达最大进程数：不读取Redis，仅等待并定期清理进程
                logger.info(f"已达最大并发进程数({MAX_CONCURRENT_PROCESSES})，停止从Redis取数，等待进程释放...")
                time.sleep(60)  # 等待60秒后重新检查进程状态

        except Exception as e:
            logger.error(f"Redis监听器异常: {str(e)}", exc_info=True)
            time.sleep(5)  # 异常时短暂等待，避免频繁报错


def main():
    """程序主入口"""
    try:
        redis_listener()
    except KeyboardInterrupt:
        logger.info("爬虫被用户中断")
    except Exception as e:
        logger.critical(f"爬虫致命错误: {str(e)}", exc_info=True)


if __name__ == "__main__":
    main()
