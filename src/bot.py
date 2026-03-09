"""
机器人核心逻辑
"""
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
)

from config import TELEGRAM_BOT_TOKEN, PUSH_HOURS
from src.database import UserDatabase
from src.rss_fetcher import RSSFetcher

# 配置日志
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# 初始化组件
db = UserDatabase()
fetcher = RSSFetcher()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """发送欢迎消息"""
    user = update.effective_user
    welcome_text = f"""
👋 你好，{user.first_name}！

我是新闻聚合机器人，可以为你推送最新的科技资讯。

📋 可用命令：
/subscribe - 订阅新闻推送
/unsubscribe - 取消订阅
/sources - 查看新闻源
/status - 查看订阅状态
/help - 显示帮助

每天会在 {', '.join(f'{h}:00' for h in PUSH_HOURS)} 推送新闻。
    """
    await update.message.reply_text(welcome_text)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """显示帮助信息"""
    help_text = f"""
📖 使用帮助

/subscribe - 开始接收新闻推送
/unsubscribe - 停止接收新闻推送
/sources - 查看所有可用的新闻源
/status - 查看你的订阅状态

推送时间：每天 {', '.join(f'{h}:00' for h in PUSH_HOURS)}
    """
    await update.message.reply_text(help_text)


async def subscribe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """订阅新闻推送"""
    user_id = update.effective_user.id
    username = update.effective_user.username or update.effective_user.first_name
    
    if db.add_user(user_id, username):
        await update.message.reply_text(
            "✅ 订阅成功！\n\n"
            f"你会在每天 {', '.join(f'{h}:00' for h in PUSH_HOURS)} 收到新闻推送。\n"
            "使用 /sources 查看新闻源，/unsubscribe 取消订阅。"
        )
        logger.info(f"用户 {user_id} ({username}) 订阅了新闻")
    else:
        await update.message.reply_text("ℹ️ 你已经订阅了新闻推送。")


async def unsubscribe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """取消订阅"""
    user_id = update.effective_user.id
    
    if db.remove_user(user_id):
        await update.message.reply_text(
            "✅ 已取消订阅。\n\n"
            "你将不再收到新闻推送。\n"
            "使用 /subscribe 重新订阅。"
        )
        logger.info(f"用户 {user_id} 取消了订阅")
    else:
        await update.message.reply_text("ℹ️ 你还没有订阅新闻推送。")


async def show_sources(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """显示可用的新闻源"""
    sources = fetcher.get_sources()
    
    text = "📰 可用新闻源：\n\n"
    for source_id, info in sources.items():
        status = "✅" if info["enabled"] else "❌"
        text += f"{status} {info['name']}\n"
    
    text += "\n所有启用的源都会包含在推送中。"
    await update.message.reply_text(text)


async def show_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """显示用户订阅状态"""
    user_id = update.effective_user.id
    is_subscribed = db.is_subscribed(user_id)
    
    if is_subscribed:
        text = f"""
📊 订阅状态

状态：✅ 已订阅
推送时间：{', '.join(f'{h}:00' for h in PUSH_HOURS)}

使用 /unsubscribe 取消订阅
        """
    else:
        text = """
📊 订阅状态

状态：❌ 未订阅

使用 /subscribe 开始订阅
        """
    
    await update.message.reply_text(text)


async def push_news_job(context: ContextTypes.DEFAULT_TYPE) -> None:
    """定时推送新闻任务"""
    logger.info("开始执行新闻推送任务")
    
    subscribed_users = db.get_subscribed_users()
    if not subscribed_users:
        logger.info("没有订阅用户，跳过推送")
        return
    
    # 获取新闻
    news_items = await fetcher.fetch_all_news()
    
    if not news_items:
        logger.info("没有新新闻")
        return
    
    # 格式化消息
    message = "📰 今日新闻\n\n"
    for i, item in enumerate(news_items[:5], 1):
        message += f"{i}. [{item['title']}]({item['link']})\n"
        message += f"   来源：{item['source']}\n\n"
    
    # 发送给所有订阅用户
    for user_id in subscribed_users:
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=message,
                parse_mode="Markdown",
                disable_web_page_preview=True
            )
        except Exception as e:
            logger.error(f"发送消息给用户 {user_id} 失败: {e}")
    
    logger.info(f"新闻推送完成，共发送给 {len(subscribed_users)} 个用户")


def main() -> None:
    """启动机器人"""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("错误：请设置 TELEGRAM_BOT_TOKEN 环境变量")
        return
    
    # 创建应用
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # 添加命令处理器
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("subscribe", subscribe))
    application.add_handler(CommandHandler("unsubscribe", unsubscribe))
    application.add_handler(CommandHandler("sources", show_sources))
    application.add_handler(CommandHandler("status", show_status))
    
    # 设置定时任务
    job_queue = application.job_queue
    for hour in PUSH_HOURS:
        job_queue.run_daily(
            push_news_job,
            time=datetime.time(hour=hour, minute=0),
            name=f"news_push_{hour}"
        )
        logger.info(f"已设置 {hour}:00 的新闻推送任务")
    
    # 启动机器人
    logger.info("机器人启动中...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    from datetime import datetime
    main()
