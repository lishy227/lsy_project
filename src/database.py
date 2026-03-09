"""
用户数据管理
使用 JSON 文件存储订阅用户
"""
import json
import os
import logging
from typing import List, Dict, Optional

from config import DATA_DIR, USERS_FILE

logger = logging.getLogger(__name__)


class UserDatabase:
    """用户数据库管理类"""
    
    def __init__(self):
        self.data_dir = DATA_DIR
        self.users_file = USERS_FILE
        self._ensure_data_dir()
        self.users = self._load_users()
    
    def _ensure_data_dir(self):
        """确保数据目录存在"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            logger.info(f"创建数据目录: {self.data_dir}")
    
    def _load_users(self) -> Dict:
        """从文件加载用户数据"""
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载用户数据失败: {e}")
                return {}
        return {}
    
    def _save_users(self):
        """保存用户数据到文件"""
        try:
            with open(self.users_file, 'w', encoding='utf-8') as f:
                json.dump(self.users, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存用户数据失败: {e}")
    
    def add_user(self, user_id: int, username: str) -> bool:
        """
        添加订阅用户
        
        Args:
            user_id: Telegram 用户 ID
            username: 用户名
            
        Returns:
            True 如果是新用户，False 如果用户已存在
        """
        user_id_str = str(user_id)
        
        if user_id_str in self.users:
            return False
        
        self.users[user_id_str] = {
            "username": username,
            "subscribed": True,
            "subscribed_at": self._get_timestamp()
        }
        self._save_users()
        return True
    
    def remove_user(self, user_id: int) -> bool:
        """
        移除订阅用户
        
        Args:
            user_id: Telegram 用户 ID
            
        Returns:
            True 如果成功移除，False 如果用户不存在
        """
        user_id_str = str(user_id)
        
        if user_id_str not in self.users:
            return False
        
        # 标记为取消订阅而不是删除，保留历史记录
        self.users[user_id_str]["subscribed"] = False
        self.users[user_id_str]["unsubscribed_at"] = self._get_timestamp()
        self._save_users()
        return True
    
    def is_subscribed(self, user_id: int) -> bool:
        """检查用户是否已订阅"""
        user_id_str = str(user_id)
        
        if user_id_str not in self.users:
            return False
        
        return self.users[user_id_str].get("subscribed", False)
    
    def get_subscribed_users(self) -> List[int]:
        """获取所有订阅用户的 ID 列表"""
        return [
            int(user_id)
            for user_id, data in self.users.items()
            if data.get("subscribed", False)
        ]
    
    def get_user_count(self) -> int:
        """获取订阅用户数量"""
        return len(self.get_subscribed_users())
    
    @staticmethod
    def _get_timestamp() -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()
