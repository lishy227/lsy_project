# Telegram 新闻聚合机器人

一个简单易用的 Telegram 机器人，用于聚合和推送 RSS 新闻源。

## 功能特性

- 📰 支持多个 RSS 新闻源
- 🔔 定时自动推送新闻
- ⭐ 用户订阅/取消订阅管理
- 📝 自定义推送频率
- 🔍 查看当前订阅源

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/yourusername/telegram-news-bot.git
cd telegram-news-bot
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env` 并填写你的配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：
- `TELEGRAM_BOT_TOKEN`: 从 [@BotFather](https://t.me/botfather) 获取
- `ADMIN_USER_ID`: 你的 Telegram 用户 ID（可选，用于管理）

### 4. 运行机器人

```bash
python main.py
```

## 使用方法

在 Telegram 中搜索你的机器人，开始对话后使用以下命令：

| 命令 | 说明 |
|------|------|
| `/start` | 开始使用，显示帮助信息 |
| `/subscribe` | 订阅新闻推送 |
| `/unsubscribe` | 取消订阅 |
| `/sources` | 查看可用新闻源 |
| `/status` | 查看订阅状态 |

## 添加自定义新闻源

编辑 `config.py` 中的 `RSS_SOURCES` 字典：

```python
RSS_SOURCES = {
    "source_id": {
        "name": "显示名称",
        "url": "https://example.com/feed.xml",
        "enabled": True
    }
}
```

## 项目结构

```
telegram-news-bot/
├── main.py           # 主程序入口
├── config.py         # 配置文件
├── requirements.txt  # 依赖列表
├── .env.example      # 环境变量示例
├── .gitignore        # Git 忽略文件
├── README.md         # 项目说明
└── src/
    ├── __init__.py
    ├── bot.py        # 机器人核心逻辑
    ├── rss_fetcher.py # RSS 抓取模块
    └── database.py   # 用户数据管理
```

## 技术栈

- [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) - Telegram Bot API 封装
- [feedparser](https://pypi.org/project/feedparser/) - RSS 解析
- [APScheduler](https://apscheduler.readthedocs.io/) - 定时任务
- [python-dotenv](https://pypi.org/project/python-dotenv/) - 环境变量管理

## 许可证

MIT License
