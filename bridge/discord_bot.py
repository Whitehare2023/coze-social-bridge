"""
Discord Bot 双向对话服务
支持用户消息接收和 Coze AI 回复
"""
import os
import asyncio
import logging
import sys
from typing import Optional
from dotenv import load_dotenv

import discord
from discord.ext import commands

from .coze_client import ask_coze, selftest

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 环境变量
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
if not DISCORD_BOT_TOKEN:
    raise SystemExit("请在 .env 中设置 DISCORD_BOT_TOKEN")

# 创建 Bot 实例 - 使用最基本的配置
intents = discord.Intents.default()
intents.message_content = True  # 重新启用，读取消息内容
intents.members = False
intents.presences = False

bot = discord.Client(intents=intents)

@bot.event
async def on_ready():
    """Bot 启动事件"""
    logger.info(f"🤖 Discord Bot 已登录: {bot.user.name}")
    logger.info(f"🆔 Bot ID: {bot.user.id}")
    logger.info(f"🌐 已加入 {len(bot.guilds)} 个服务器")
    
    # 显示服务器信息
    for guild in bot.guilds:
        logger.info(f"  - {guild.name} (ID: {guild.id})")

@bot.event
async def on_message(message):
    """处理用户消息"""
    # 忽略 Bot 自己的消息
    if message.author == bot.user:
        return
    
    # 处理命令
    if message.content.startswith('!'):
        if message.content == '!start':
            await cmd_start(message)
        elif message.content == '!ping':
            await cmd_ping(message)
        return
    
    # 处理普通文本消息
    try:
        user_id = f"discord-{message.author.id}"
        user_name = message.author.display_name
        
        # 添加调试日志
        logger.info(f"💬 收到用户 {user_name}({user_id}) 的消息: '{message.content}' (长度: {len(message.content)})")
        
        # 检查消息内容
        if not message.content or message.content.strip() == "":
            logger.warning(f"⚠️ 消息内容为空，跳过处理")
            return
        
        # 显示输入状态
        async with message.channel.typing():
            # 调用 Coze 获取回复
            answer = ask_coze(message.content, user_id=user_id)
            
            # Discord 单条消息限制 2000 字符
            if len(answer) > 2000:
                answer = answer[:1997] + "..."
                logger.warning(f"⚠️ 回复过长，已截断至 2000 字符 (用户: {user_id})")
            
            # 发送回复
            await message.reply(answer)
            logger.info(f"✅ 回复用户 {user_name} 成功 (长度: {len(answer)})")
            
    except Exception as e:
        logger.error(f"❌ 处理用户 {message.author.display_name} 消息失败: {e}")
        error_msg = "系统繁忙，请稍后重试或联系管理员"
        await message.reply(error_msg)

async def cmd_start(message):
    """开始命令"""
    user_name = message.author.display_name
    logger.info(f"👋 用户 {user_name} 发送 !start 命令")
    
    welcome = (
        f"嗨 {user_name}！我是 AI 客服助手 🤖\n"
        "直接发消息给我即可，我会尽力解答；如不确定会建议转人工。\n\n"
        "支持的命令：\n"
        "  `!start` - 显示此帮助信息\n"
        "  `!ping` - 测试连接状态"
    )
    
    await message.reply(welcome)

async def cmd_ping(message):
    """测试命令"""
    user_name = message.author.display_name
    logger.info(f"🏓 用户 {user_name} 发送 !ping 命令")
    
    # 测试 Coze 连接
    try:
        result = selftest()
        await message.reply(f"🏓 Pong! Coze 连接正常 ✅\n预览: {result[:100]}...")
    except Exception as e:
        await message.reply(f"❌ Coze 连接异常: {e}")

async def main():
    """主函数"""
    try:
        # 启动前执行 Coze 自检
        logger.info("🔍 启动前执行 Coze 自检...")
        selftest()
        logger.info("✅ Coze 自检通过，Discord Bot 启动中...")
        
        # 启动 Bot
        logger.info("🚀 正在连接 Discord...")
        await bot.start(DISCORD_BOT_TOKEN)
        
    except Exception as e:
        logger.error(f"❌ Discord Bot 启动失败: {e}")
        raise SystemExit("Discord Bot 启动失败")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Bot 已停止")
    except Exception as e:
        logger.error(f"❌ Bot 运行异常: {e}")
        sys.exit(1)
