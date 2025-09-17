import time
from urllib.parse import urljoin
from datetime import datetime
import requests
from DrissionPage import ChromiumPage,ChromiumOptions
from Logger import logger
import socket
import random
import string
from datetime import datetime
from lxml import etree
class utils:

    # 将相对URL转换为绝对URL base_url-基础URL  relative_path-需要转换的相对路径
    @staticmethod
    def url_convert_to_absolute(base_url, relative_path):
        return urljoin(base_url, relative_path)

    # 日期格式化 将任意格式的时间字符串转换为标准格式（YYYY-MM-DD HH:MM:SS）
    # time_str (str): 原始时间字符串（如"03/06/2025"）  format_str (str): 原始时间格式（如"%d/%m/%Y"）
    @staticmethod
    def date_format(time_str: str, format_str: str) -> str:
        if time_str is None or not time_str.strip():
            return ''
        try:
            # 使用datetime.strptime解析输入的时间字符串
            dt = datetime.strptime(time_str, format_str)
            # 格式化为标准输出格式
            str = dt.strftime("%Y-%m-%d %H:%M:%S")
            return str
        except Exception:
            return ''

    @staticmethod
    def get_driver(max_retries=3, retry_delay=3):
        for retry in range(max_retries):
            try:
                co = ChromiumOptions().auto_port().set_browser_path(
                    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')

                # 创建驱动实例
                driver = ChromiumPage(addr_or_opts=co)

                # 验证驱动是否可用
                driver.set.timeouts(page_load=20)

                # 额外的可用性检查：尝试访问一个简单页面
                driver.get("about:blank")
                return driver
            except Exception as e:
                logger.warning(f"第{retry + 1}次获取驱动失败: {str(e)}")
                # 如果不是最后一次重试，等待后继续
                if retry < max_retries - 1:
                    time.sleep(retry_delay)
        # 所有重试都失败时抛出异常
        raise RuntimeError(f"经过{max_retries}次尝试后仍无法获取有效的驱动实例")

    @staticmethod
    def requests_get(url):
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 Edg/138.0.0.0',

        }
        try:
            # 发送GET请求，设置超时时间为20秒
            response = requests.get(
                url=url,
                headers=headers,
                timeout=20,
                verify=True  # 验证SSL证书
            )
            #检查响应状态码，200表示成功
            response.raise_for_status()
            return response

        except requests.exceptions.HTTPError as e:
            logger.info(f"HTTP错误: {e}")
        except requests.exceptions.ConnectionError as e:
            logger.info(f"连接错误: {e}")
        except requests.exceptions.Timeout as e:
            logger.info(f"请求超时: {e}")
        except requests.exceptions.RequestException as e:
            logger.info(f"请求发生异常: {e}")

        return ''

    @staticmethod
    def get_uniqueCode():
        # 1. 固定前缀"dy"，转换为大写
        prefix = "DZ"
        # 2. 获取当前日期，格式为年份后两位+月份+日期（如250731表示2025年7月31日）
        current_date = datetime.now().strftime("%y%m%d")

        # 3. 获取服务器IP的最后三位
        def get_last_three_ip():
            try:
                # 获取主机名对应的IP地址列表
                host_name = socket.gethostname()
                ip_list = socket.gethostbyname_ex(host_name)[2]
                # 过滤掉本地回环地址，优先选择非本地IP
                for ip in ip_list:
                    if not ip.startswith('127.'):
                        return ip.split('.')[-1].zfill(3)

                # 如果所有都是本地地址，使用第一个IP
                if ip_list:
                    return ip_list[0].split('.')[-1].zfill(3)

                # 如果无法获取IP，返回默认值
                return "000"
            except:
                # 发生异常时返回默认值
                return "000"

        last_three_ip = get_last_three_ip()

        # 4. 生成8位随机大小写字母和数字
        characters = string.ascii_letters + string.digits
        random_str = ''.join(random.choice(characters) for _ in range(8))

        # 5. 组合所有部分
        unique_code = f"{prefix}{current_date}{last_three_ip}{random_str}"

        return unique_code


    @staticmethod
    def extract_field(response, xpath_expr):
        result = response.xpath(xpath_expr)
        if result:
            return result[0].strip()
        return ''

    @staticmethod
    def extract_content(response, xpath_expr):
        # 提取纯文本内容
        content_elements = response.xpath(f'{xpath_expr}//text()')
        content = '\n'.join([text.strip() for text in content_elements if text.strip()])
        # 提取带标签的内容
        elements_with_tag = response.xpath(xpath_expr)
        if elements_with_tag:
            content_with_tag = etree.tostring(elements_with_tag[0], encoding='unicode')
        else:
            content_with_tag = ''  # 如果没有找到匹配的元素，返回空字符串
            #包含两个元素的元组，第一个是纯文本内容，第二个是带标签的HTML内容
        return content, content_with_tag

