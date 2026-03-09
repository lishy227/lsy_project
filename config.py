"""
配置文件
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# Telegram 配置
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
ADMIN_USER_ID = os.getenv("ADMIN_USER_ID", "")

# 推送设置
PUSH_HOURS = [int(h.strip()) for h in os.getenv("PUSH_HOURS", "9,18").split(",")]
NEWS_LIMIT = int(os.getenv("NEWS_LIMIT", "5"))

# RSS 新闻源配置
RSS_SOURCES = {
    "hackernews": {
        "name": "Hacker News",
        "url": "https://news.ycombinator.com/rss",
        "enabled": True
    },
    "techcrunch": {
        "name": "TechCrunch",
        "url": "https://techcrunch.com/feed/",
        "enabled": True
    },
    "github_trending": {
        "name": "GitHub Trending",
        "url": "https://github.com/trending/python?since=daily",
        "enabled": False  # GitHub 没有标准 RSS，需要额外处理
    }
}

# 数据存储路径
DATA_DIR = "data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
SEEN_NEWS_FILE = os.path.join(DATA_DIR, "seen_news.json")
