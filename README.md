# 微博爬虫程序

一个功能完善的Python微博数据爬虫，支持爬取用户信息、微博内容、评论和图片下载。

## 功能特性

- 获取用户基本信息（昵称、粉丝数、关注数等）
- 爬取用户微博列表
- 下载微博图片到本地
- 支持JSON和CSV格式导出
- 生成美化的HTML可视化报告
- 统一文件夹管理输出文件

## 目录结构

```
weibo_data_用户ID_时间戳/
├── weibos.json      # 原始JSON数据
├── weibos.csv       # 表格数据
├── weibo_report.html # 可视化报告（用浏览器打开）
└── images/          # 图片文件夹
    ├── xxxxxx.jpg
    └── xxxxxx.jpg
```

## 安装依赖

```bash
pip install requests
```

## 快速开始

### 1. 获取微博Cookies

1. 打开浏览器，登录微博账号
2. 按 F12 打开开发者工具
3. 切换到 Network 面板
4. 刷新页面，找到 weibo.com 的请求
5. 在 Headers 中复制 Cookie 值

### 2. 配置爬虫

编辑 `weibo_spider.py` 中的配置区域：

```python
# ==================== 配置区域 ====================
COOKIES = 'YOUR_COOKIES_HERE'  # 替换为你的微博cookies

USER_ID = '5591207101'  # 要爬取的用户ID

PAGES = 3  # 爬取页数

SAVE_FORMAT = 'json'  # 'json' 或 'csv'

DOWNLOAD_IMAGES = True  # 是否下载图片

PROXY = None  # 代理地址，如: 'http://127.0.0.1:1080'
# ================================================
```

### 3. 运行爬虫

```bash
python weibo_spider.py
```

## 配置参数说明

| 参数 | 类型 | 说明 |
|------|------|------|
| COOKIES | str | 微博登录后的cookies，用于访问需要登录的数据 |
| USER_ID | str | 要爬取的用户ID（微博URL中的数字ID） |
| PAGES | int | 爬取的页数，每页约10条微博 |
| SAVE_FORMAT | str | 数据保存格式，支持 'json' 或 'csv' |
| DOWNLOAD_IMAGES | bool | 是否下载微博图片到本地 |
| PROXY | str | 代理地址，不使用代理则设为 None |

## 获取用户ID

在微博用户主页 URL 中可以找到用户ID：

- PC端：`https://weibo.com/u/1234567890` → 用户ID: `1234567890`
- 移动端：`https://m.weibo.com/profile/1234567890` → 用户ID: `1234567890`

## 输出文件说明

### weibos.json
微博原始数据，包含以下字段：
- `weibo_id`: 微博ID
- `text`: 微博文本内容
- `pics`: 原始图片URL列表
- `local_pics`: 本地图片路径列表
- `reposts_count`: 转发数
- `comments_count`: 评论数
- `attitudes_count`: 点赞数
- `created_at`: 发布时间
- `source`: 发布来源

### weibos.csv
表格格式的微博数据，方便在Excel中查看和编辑。

### weibo_report.html
美化的HTML可视化报告，可在浏览器中打开查看，包含：
- 用户头像和基本信息
- 微博卡片列表
- 图片网格展示（点击可放大）
- 转发/评论/点赞统计

## 注意事项

1. ** Cookies有效期**：微博cookies有时效性，过期后需要重新获取
2. **请求频率**：程序内置了随机延迟，避免请求过快被封禁
3. **反爬机制**：微博有严格的反爬机制，建议使用代理IP
4. **隐私保护**：请勿爬取私密账号或用于商业用途
5. **合理使用**：遵守微博使用条款和爬虫伦理

## 常见问题

### Q: 提示"获取用户信息失败"
A: 可能原因：cookies无效或过期、用户ID不存在、网络连接问题。请检查cookies是否正确。

### Q: 图片下载失败
A: 部分图片可能因为版权或隐私设置无法下载，这是正常现象。

### Q: 爬取数据为空
A: 检查cookies是否有权限访问该用户，或该用户是否为私密账号。

## 环境要求

- Python 3.6+
- requests 库

## License

MIT License
