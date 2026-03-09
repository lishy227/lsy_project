"""
RSS 新闻抓取模块
"""
import logging
from typing import List, Dict, Any
import feedparser
import aiohttp
from datetime import datetime

from config import RSS_SOURCES, NEWS_LIMIT

logger = logging.getLogger(__name__)


class RSSFetcher:
    """RSS 新闻抓取器"""
    
    def __init__(self):
        self.sources = RSS_SOURCES
        self.seen_links = set()  # 用于去重
    
    def get_sources(self) -> Dict[str, Dict]:
        """获取所有新闻源配置"""
        return self.sources
    
    async def fetch_all_news(self) -> List[Dict[str, Any]]:
        """
        从所有启用的源获取新闻
        
        Returns:
            新闻条目列表
        """
        all_news = []
        
        for source_id, source_info in self.sources.items():
            if not source_info.get("enabled", True):
                continue
            
            try:
                news = await self._fetch_source(source_id, source_info)
                all_news.extend(news)
            except Exception as e:
                logger.error(f"抓取新闻源 {source_id} 失败: {e}")
        
        # 按发布时间排序（如果有的话）
        all_news.sort(key=lambda x: x.get("published", ""), reverse=True)
        
        # 限制数量
        return all_news[:NEWS_LIMIT * 2]  # 多取一些用于去重后筛选
    
    async def _fetch_source(self, source_id: str, source_info: Dict) -> List[Dict[str, Any]]:
        """
        从单个源获取新闻
        
        Args:
            source_id: 源 ID
            source_info: 源配置信息
            
        Returns:
            新闻条目列表
        """
        url = source_info["url"]
        source_name = source_info["name"]
        
        logger.info(f"正在抓取: {source_name}")
        
        # 使用 feedparser 解析 RSS
        feed = feedparser.parse(url)
        
        if feed.bozo:
            logger.warning(f"解析 {source_name} 时出现问题: {feed.bozo_exception}")
        
        news_items = []
        
        for entry in feed.entries[:NEWS_LIMIT]:
            # 提取链接并去重
            link = entry.get("link", "")
            if link in self.seen_links:
                continue
            self.seen_links.add(link)
            
            # 提取发布时间
            published = ""
            if hasattr(entry, "published"):
                published = entry.published
            elif hasattr(entry, "updated"):
                published = entry.updated
            
            news_item = {
                "title": entry.get("title", "无标题"),
                "link": link,
                "source": source_name,
                "published": published,
                "summary": entry.get("summary", "")[:200]  # 限制摘要长度
            }
            news_items.append(news_item)
        
        logger.info(f"从 {source_name} 获取了 {len(news_items)} 条新闻")
        return news_items
    
    async def fetch_single_source(self, source_id: str) -> List[Dict[str, Any]]:
        """
        获取单个新闻源的新闻
        
        Args:
            source_id: 源 ID
            
        Returns:
            新闻条目列表
        """
        if source_id not in self.sources:
            logger.error(f"未知的新闻源: {source_id}")
            return []
        
        source_info = self.sources[source_id]
        return await self._fetch_source(source_id, source_info)
