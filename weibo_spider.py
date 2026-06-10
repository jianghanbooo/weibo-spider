"""
微博爬虫程序 - 增强版
功能：爬取微博用户信息、内容、评论，并下载图片到本地
注意：微博有反爬虫机制，请合理使用，遵守robots.txt规则
"""

import requests
import re
import json
import time
import csv
import random
import os
from datetime import datetime
from typing import List, Dict, Optional


class WeiboSpider:
    def __init__(self, cookies: str = None, proxy: str = None):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Referer': 'https://weibo.com',
            'Cookie': cookies or ''
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        if proxy:
            self.session.proxies = {'http': proxy, 'https': proxy}

    def _request(self, url: str, params: dict = None, method: str = 'GET') -> Optional[requests.Response]:
        max_retries = 3
        timeout = 15
        
        for attempt in range(max_retries):
            try:
                if method.upper() == 'POST':
                    response = self.session.post(url, data=params, timeout=timeout)
                else:
                    response = self.session.get(url, params=params, timeout=timeout)
                
                if response.status_code == 200:
                    return response
                elif response.status_code == 403:
                    print(f'错误: 403 Forbidden')
                    return None
                elif response.status_code == 418:
                    print(f'错误: 被识别为爬虫')
                    return None
                else:
                    print(f'HTTP错误 {response.status_code}，尝试次数 {attempt + 1}/{max_retries}')
                    
            except requests.exceptions.RequestException as e:
                print(f'请求异常: {e}，尝试次数 {attempt + 1}/{max_retries}')
            
            time.sleep(random.uniform(2, 5))
        
        return None

    def get_user_info(self, user_id: str) -> Optional[Dict]:
        url = f'https://weibo.com/ajax/profile/info?uid={user_id}'
        response = self._request(url)
        
        if response:
            try:
                data = response.json()
                if data.get('ok') == 1:
                    return data.get('data', {}).get('user', {})
                else:
                    print(f'API返回错误: {data.get("msg", "未知错误")}')
            except json.JSONDecodeError:
                print('响应不是有效的JSON')
        
        return None

    def get_user_weibos(self, user_id: str, page: int = 1, page_size: int = 10) -> List[Dict]:
        url = 'https://weibo.com/ajax/statuses/mymblog'
        params = {'uid': user_id, 'page': page, 'page_size': page_size, 'feature': 0}
        response = self._request(url, params=params)
        
        if response:
            try:
                data = response.json()
                if data.get('ok') == 1:
                    return data.get('data', {}).get('list', [])
                else:
                    print(f'API返回错误: {data.get("msg", "未知错误")}')
            except json.JSONDecodeError:
                print('响应不是有效的JSON')
        
        return []

    def parse_weibo_content(self, weibo: Dict) -> Dict:
        text = weibo.get('text', '')
        text = re.sub(r'<[^>]+>', '', text)

        pics = []
        if 'pic_ids' in weibo and weibo['pic_ids']:
            pics = [f"https://wx4.sinaimg.cn/large/{pic_id}.jpg" for pic_id in weibo['pic_ids']]

        return {
            'weibo_id': weibo.get('idstr', ''),
            'text': text,
            'pics': pics,
            'reposts_count': weibo.get('reposts_count', 0),
            'comments_count': weibo.get('comments_count', 0),
            'attitudes_count': weibo.get('attitudes_count', 0),
            'created_at': weibo.get('created_at', ''),
            'source': weibo.get('source', '')
        }

    def download_image(self, url: str, save_path: str) -> bool:
        """下载单张图片"""
        if os.path.exists(save_path):
            return True
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                with open(save_path, 'wb') as f:
                    f.write(response.content)
                return True
            else:
                print(f'  图片下载失败 {url} - {response.status_code}')
                return False
        except Exception as e:
            print(f'  图片下载异常 {url} - {e}')
            return False

    def sanitize_filename(self, filename: str) -> str:
        """清理文件名中的非法字符"""
        illegal_chars = r'[\\/:*?"<>|]'
        return re.sub(illegal_chars, '_', filename)

    def generate_html_report(self, user_info: Dict, weibos: List[Dict], output_dir: str):
        """生成美化的HTML报告"""
        html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{user_info.get('screen_name', '微博用户')} - 微博内容</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
        }}
        .header {{
            background: white;
            border-radius: 16px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            text-align: center;
        }}
        .avatar {{
            width: 120px;
            height: 120px;
            border-radius: 50%;
            margin-bottom: 15px;
            border: 5px solid #f0f0f0;
        }}
        .username {{
            font-size: 28px;
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
        }}
        .stats {{
            display: flex;
            justify-content: center;
            gap: 40px;
            margin-top: 20px;
            padding-top: 20px;
            border-top: 1px solid #eee;
        }}
        .stat-item {{
            text-align: center;
        }}
        .stat-value {{
            font-size: 24px;
            font-weight: bold;
            color: #667eea;
        }}
        .stat-label {{
            font-size: 14px;
            color: #999;
            margin-top: 5px;
        }}
        .weibo-card {{
            background: white;
            border-radius: 16px;
            padding: 25px;
            margin-bottom: 20px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        .weibo-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 30px rgba(0,0,0,0.12);
        }}
        .weibo-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
            padding-bottom: 15px;
            border-bottom: 1px solid #f0f0f0;
        }}
        .weibo-time {{
            color: #999;
            font-size: 14px;
        }}
        .weibo-source {{
            color: #667eea;
            font-size: 12px;
            background: #f0f4ff;
            padding: 4px 10px;
            border-radius: 20px;
        }}
        .weibo-text {{
            font-size: 16px;
            line-height: 1.8;
            color: #333;
            margin-bottom: 20px;
            white-space: pre-wrap;
            word-break: break-word;
        }}
        .weibo-images {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
            gap: 10px;
            margin-bottom: 20px;
        }}
        .weibo-image {{
            width: 100%;
            aspect-ratio: 1;
            object-fit: cover;
            border-radius: 8px;
            cursor: pointer;
            transition: transform 0.2s;
        }}
        .weibo-image:hover {{
            transform: scale(1.05);
        }}
        .weibo-stats {{
            display: flex;
            justify-content: center;
            gap: 50px;
            padding-top: 15px;
            border-top: 1px solid #f0f0f0;
        }}
        .stat-icon {{
            font-size: 18px;
            margin-right: 5px;
        }}
        .weibo-count {{
            color: #666;
            font-size: 14px;
        }}
        .footer {{
            text-align: center;
            color: rgba(255,255,255,0.8);
            font-size: 14px;
            margin-top: 30px;
            padding: 20px;
        }}
        .modal {{
            display: none;
            position: fixed;
            z-index: 1000;
            padding-top: 100px;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            overflow: auto;
            background-color: rgba(0,0,0,0.9);
        }}
        .modal-content {{
            margin: auto;
            display: block;
            max-width: 90%;
            max-height: 90vh;
        }}
        .close {{
            position: absolute;
            top: 15px;
            right: 35px;
            color: #f1f1f1;
            font-size: 40px;
            font-weight: bold;
            cursor: pointer;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <img src="{user_info.get('avatar_large', '')}" class="avatar" alt="头像">
            <div class="username">{user_info.get('screen_name', '')}</div>
            <div class="stats">
                <div class="stat-item">
                    <div class="stat-value">{user_info.get('statuses_count', 0):,}</div>
                    <div class="stat-label">微博</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{user_info.get('followers_count', 0):,}</div>
                    <div class="stat-label">粉丝</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{user_info.get('friends_count', 0):,}</div>
                    <div class="stat-label">关注</div>
                </div>
            </div>
        </div>
"""

        for idx, weibo in enumerate(weibos, 1):
            images_html = ''
            if weibo.get('local_pics'):
                for pic in weibo['local_pics']:
                    images_html += f'<img src="{pic}" class="weibo-image" onclick="openModal(this.src)">'
            
            html_content += f"""
        <div class="weibo-card">
            <div class="weibo-header">
                <span class="weibo-time">{weibo.get('created_at', '')}</span>
                <span class="weibo-source">{weibo.get('source', '')}</span>
            </div>
            <div class="weibo-text">{weibo.get('text', '')}</div>
            {f'<div class="weibo-images">{images_html}</div>' if images_html else ''}
            <div class="weibo-stats">
                <span class="weibo-count"><span class="stat-icon">🔄</span>{weibo.get('reposts_count', 0)}</span>
                <span class="weibo-count"><span class="stat-icon">💬</span>{weibo.get('comments_count', 0)}</span>
                <span class="weibo-count"><span class="stat-icon">❤️</span>{weibo.get('attitudes_count', 0)}</span>
            </div>
        </div>
"""

        html_content += f"""
        <div class="footer">
            共 {len(weibos)} 条微博 | 爬取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </div>
    <div class="modal" id="myModal">
        <span class="close" onclick="closeModal()">&times;</span>
        <img class="modal-content" id="modalImg">
    </div>
    <script>
        function openModal(src) {{
            document.getElementById('myModal').style.display = 'block';
            document.getElementById('modalImg').src = src;
        }}
        function closeModal() {{
            document.getElementById('myModal').style.display = 'none';
        }}
        window.onclick = function(event) {{
            var modal = document.getElementById('myModal');
            if (event.target == modal) {{
                closeModal();
            }}
        }}
    </script>
</body>
</html>
"""
        report_path = os.path.join(output_dir, 'weibo_report.html')
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f'HTML报告已生成: {report_path}')

    def crawl_user(self, user_id: str, pages: int = 3, save_format: str = 'json', download_images: bool = True):
        print(f'开始爬取用户 {user_id} 的微博...')
        print('=' * 60)

        # 创建统一的输出文件夹
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_dir = f'weibo_data_{user_id}_{timestamp}'
        os.makedirs(output_dir, exist_ok=True)
        images_dir = os.path.join(output_dir, 'images')
        os.makedirs(images_dir, exist_ok=True)

        # 获取用户信息
        user_info = self.get_user_info(user_id)
        if user_info:
            print(f"用户名: {user_info.get('screen_name', '')}")
            print(f"粉丝数: {user_info.get('followers_count', ''):,}")
            print(f"微博数: {user_info.get('statuses_count', ''):,}")
        else:
            print('警告：无法获取用户信息')

        all_weibos = []
        total_images = 0
        downloaded_images = 0

        for page in range(1, pages + 1):
            print(f'\n正在获取第 {page} 页...')
            weibos = self.get_user_weibos(user_id, page=page)
            
            if not weibos:
                print('未获取到微博数据')
                if page == 1:
                    print('提示：请检查cookies是否正确')
                break

            for weibo in weibos:
                parsed = self.parse_weibo_content(weibo)
                parsed['local_pics'] = []
                
                if download_images and parsed.get('pics'):
                    total_images += len(parsed['pics'])
                    for pic_url in parsed['pics']:
                        pic_name = pic_url.split('/')[-1]
                        pic_path = os.path.join('images', pic_name)
                        full_path = os.path.join(output_dir, pic_path)
                        
                        if self.download_image(pic_url, full_path):
                            parsed['local_pics'].append(pic_path)
                            downloaded_images += 1
                            print(f'  ✓ 图片已下载: {pic_name}')
                        time.sleep(random.uniform(0.5, 1.5))
                
                all_weibos.append(parsed)
                print(f'  ✓ 微博 {parsed["weibo_id"][:10]}... - {len(parsed["text"])}字 - {len(parsed["pics"])}张图')

            time.sleep(random.uniform(1, 3))

        if all_weibos:
            # 保存JSON数据
            json_path = os.path.join(output_dir, 'weibos.json')
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(all_weibos, f, ensure_ascii=False, indent=2)
            
            # 保存CSV数据
            csv_path = os.path.join(output_dir, 'weibos.csv')
            with open(csv_path, 'w', encoding='utf-8', newline='') as f:
                flat_data = []
                for item in all_weibos:
                    flat_item = item.copy()
                    if 'pics' in flat_item:
                        flat_item['pics'] = '|'.join(flat_item['pics']) if flat_item['pics'] else ''
                    if 'local_pics' in flat_item:
                        flat_item['local_pics'] = '|'.join(flat_item['local_pics']) if flat_item['local_pics'] else ''
                    flat_data.append(flat_item)
                fieldnames = flat_data[0].keys()
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(flat_data)

            # 生成HTML报告
            self.generate_html_report(user_info or {}, all_weibos, output_dir)

            print(f'\n{"=" * 60}')
            print(f'爬取完成！')
            print(f'输出目录: {output_dir}')
            print(f'微博数量: {len(all_weibos)}')
            print(f'图片下载: {downloaded_images}/{total_images}')
            print(f'文件列表:')
            print(f'  - weibos.json (原始数据)')
            print(f'  - weibos.csv (表格数据)')
            print(f'  - weibo_report.html (可视化报告)')
            print(f'  - images/ (图片文件夹)')
        else:
            print('\n警告：未爬取到任何微博数据')
            os.rmdir(output_dir)

        return all_weibos


def main():
    # ==================== 配置区域 ====================
    COOKIES = ''  # 替换为你的微博cookies
    
    USER_ID = ''  # 要爬取的用户ID
    
    PAGES =   # 爬取页数
    
    SAVE_FORMAT = 'json'  # 'json' 或 'csv'
    
    DOWNLOAD_IMAGES = True  # 是否下载图片
    
    PROXY = None  # 代理地址，如: 'http://127.0.0.1:1080'
    # ================================================

    print('微博爬虫启动...')
    print('=' * 60)
    
    spider = WeiboSpider(cookies=COOKIES, proxy=PROXY)
    spider.crawl_user(USER_ID, pages=PAGES, save_format=SAVE_FORMAT, download_images=DOWNLOAD_IMAGES)


if __name__ == '__main__':
    main()
