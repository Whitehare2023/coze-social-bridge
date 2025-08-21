"""
Telegram 机器人（使用 python-telegram-bot v20+）
- /start 显示欢迎
- 用户任意文本 -> 交给 Coze -> 回复
运行：
  TELEGRAM_BOT_TOKEN=xxxx  python -m bridge.telegram_bot
或：
  cp .env.example .env   # 并填好 TELEGRAM_BOT_TOKEN
  python -m bridge.telegram_bot
"""
import os
import asyncio
import logging
import sys
from dotenv import load_dotenv

from telegram import Update
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    ContextTypes, filters
)

from .coze_client import ask_coze, selftest

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 环境变量校验
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    logger.error("❌ TELEGRAM_BOT_TOKEN 未配置")
    logger.error("请在 .env 中设置 TELEGRAM_BOT_TOKEN")
    raise SystemExit("TELEGRAM_BOT_TOKEN 未配置")

# 启动时执行 Coze 自检
try:
    logger.info("🔍 启动前执行 Coze 自检...")
    selftest()
    logger.info("✅ Coze 自检通过，Telegram Bot 启动中...")
except Exception as e:
    logger.error(f"❌ Coze 自检失败: {e}")
    raise SystemExit("Coze 自检失败，Telegram Bot 无法启动")

WELCOME = (
    "嗨，我是客服助手 🤖\n"
    "直接发消息给我即可，我会尽力解答；如不确定会建议转人工。"
)

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """处理 /start 命令"""
    user_id = update.effective_user.id
    logger.info(f"👋 用户 {user_id} 发送 /start 命令")
    await update.message.reply_text(WELCOME)

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """处理用户文本消息"""
    text = (update.message.text or "").strip()
    if not text:
        return
        
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name or "未知用户"
    logger.info(f"💬 收到用户 {user_id}({user_name}) 的消息: {text[:50]}...")
    
    try:
        # 显示输入状态
        await update.message.chat.send_action(action="typing")
        
        # 调用 Coze 获取回复
        answer = ask_coze(text, user_id=f"tg-{user_id}")
        
        # Telegram 单条文字消息最大 4096 字符
        if len(answer) > 4000:
            answer = answer[:4000] + "…"
            logger.warning(f"⚠️ 回复过长，已截断至 4000 字符 (用户: {user_id})")
        
        # 发送回复
        await update.message.reply_text(answer)
        logger.info(f"✅ 回复用户 {user_id} 成功 (长度: {len(answer)})")
        
    except Exception as e:
        logger.error(f"❌ 处理用户 {user_id} 消息失败: {e}")
        error_msg = "系统繁忙，请稍后重试或转人工客服"
        await update.message.reply_text(error_msg)

async def main():
    """主函数"""
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    await app.initialize()
    await app.start()
    logger.info("🚀 Telegram Bot 启动成功")
    
    await app.updater.start_polling(allowed_updates=Update.ALL_TYPES)
    
    # 保持运行
    await asyncio.Event().wait()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("🛑 Bot 已停止")
    except Exception as e:
        logger.error(f"❌ Bot 运行异常: {e}")
        sys.exit(1)