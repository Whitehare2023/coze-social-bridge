"""
Instagram 机器人（使用 instagrapi）
支持自动回复私信，所有回复通过 Coze AI 生成
运行：
  INSTAGRAM_USERNAME=xxx INSTAGRAM_PASSWORD=xxx python -m bridge.instagram_bot
或：
  配置 .env 文件后运行 python -m bridge.instagram_bot
"""
import os
import sys
import time
import logging
import asyncio
from typing import Optional, Union
from dotenv import load_dotenv
from datetime import datetime, timedelta

from instagrapi import Client
from instagrapi.exceptions import (
    LoginRequired, 
    ChallengeRequired,
    TwoFactorRequired,
    PleaseWaitFewMinutes
)

from .coze_client import ask_coze, selftest

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 环境变量
INSTAGRAM_USERNAME = os.getenv("INSTAGRAM_USERNAME")
INSTAGRAM_PASSWORD = os.getenv("INSTAGRAM_PASSWORD")

if not INSTAGRAM_USERNAME or not INSTAGRAM_PASSWORD:
    logger.error("❌ Instagram 配置缺失")
    logger.error("请在 .env 中设置：")
    logger.error("  INSTAGRAM_USERNAME=你的Instagram用户名")
    logger.error("  INSTAGRAM_PASSWORD=你的Instagram密码")
    raise SystemExit("Instagram 配置不完整，进程退出")

# 启动时执行 Coze 自检
try:
    logger.info("🔍 启动前执行 Coze 自检...")
    selftest()
    logger.info("✅ Coze 自检通过，Instagram Bot 启动中...")
except Exception as e:
    logger.error(f"❌ Coze 自检失败: {e}")
    raise SystemExit("Coze 自检失败，Instagram Bot 无法启动")


class InstagramBot:
    """Instagram 机器人类"""
    
    def __init__(self, username: str, password: str):
        self.username = username
        self.password = password
        self.client = Client()
        self.running = False
        self.processed_threads = set()  # 记录已处理的对话
        
        # 会话文件路径
        self.session_file = f"/tmp/instagram_session_{username}.json"
        
    def login(self) -> bool:
        """登录 Instagram"""
        try:
            logger.info(f"🔐 正在登录 Instagram 账号: {self.username}")
            
            # 尝试加载会话
            if os.path.exists(self.session_file):
                try:
                    logger.info("📁 尝试从会话文件登录...")
                    self.client.load_settings(self.session_file)
                    self.client.login(self.username, self.password)
                    logger.info("✅ 使用会话文件登录成功")
                    return True
                except Exception as e:
                    logger.warning(f"⚠️ 会话文件登录失败: {e}，尝试重新登录...")
            
            # 全新登录
            self.client.login(self.username, self.password)
            
            # 保存会话
            self.client.dump_settings(self.session_file)
            logger.info(f"✅ Instagram 登录成功！会话已保存")
            
            # 获取账号信息
            user_info = self.client.account_info()
            logger.info(f"👤 账号信息: {user_info.username} (粉丝: {user_info.follower_count})")
            
            return True
            
        except TwoFactorRequired:
            logger.error("❌ 需要两步验证，请在 Instagram 应用中确认登录")
            return False
        except ChallengeRequired as e:
            logger.error(f"❌ 需要验证码挑战: {e}")
            logger.error("请在浏览器中登录一次该账号，完成验证后再试")
            return False
        except PleaseWaitFewMinutes:
            logger.error("❌ 登录频繁，请等待几分钟后重试")
            return False
        except Exception as e:
            logger.error(f"❌ Instagram 登录失败: {e}")
            return False
    
    def check_new_messages(self):
        """检查新消息"""
        try:
            # 获取所有私信对话（最近 20 个）
            threads = self.client.direct_threads(amount=20)
            
            for thread in threads:
                thread_id = thread.id
                
                # 跳过已处理的对话（本次启动后）
                if thread_id in self.processed_threads:
                    continue
                
                # 获取对话中的消息
                messages = thread.messages
                if not messages:
                    continue
                
                # 获取最新消息
                latest_message = messages[0]
                
                # 只处理对方发送的消息（不是自己发的）
                if latest_message.user_id == self.client.user_id:
                    self.processed_threads.add(thread_id)
                    continue
                
                # 检查消息时间（只处理最近 5 分钟内的消息）
                message_time = latest_message.timestamp
                if datetime.now() - message_time > timedelta(minutes=5):
                    self.processed_threads.add(thread_id)
                    continue
                
                # 获取消息内容
                message_text = latest_message.text
                if not message_text or message_text.strip() == "":
                    self.processed_threads.add(thread_id)
                    continue
                
                # 获取发送者信息
                sender_id = latest_message.user_id
                sender_username = thread.users[0].username if thread.users else "unknown"
                
                logger.info(f"💬 收到新消息 from @{sender_username} (ID: {sender_id}): {message_text[:50]}...")
                
                # 使用 Coze 生成回复
                try:
                    answer = ask_coze(message_text, user_id=f"ig-{sender_id}")
                    
                    # Instagram 消息长度限制约 1000 字符
                    if len(answer) > 900:
                        answer = answer[:897] + "..."
                        logger.warning(f"⚠️ 回复过长，已截断至 900 字符")
                    
                    # 发送回复
                    self.client.direct_send(answer, thread_ids=[thread_id])
                    logger.info(f"✅ 回复用户 @{sender_username} 成功 (长度: {len(answer)})")
                    
                except Exception as e:
                    logger.error(f"❌ 处理消息失败: {e}")
                    # 发送错误提示
                    error_msg = "抱歉，系统繁忙，请稍后再试 🙏"
                    self.client.direct_send(error_msg, thread_ids=[thread_id])
                
                # 标记为已处理
                self.processed_threads.add(thread_id)
                
        except LoginRequired:
            logger.error("❌ 登录已过期，尝试重新登录...")
            self.login()
        except Exception as e:
            logger.error(f"❌ 检查消息失败: {e}")
    
    def run(self, check_interval: int = 10):
        """运行机器人（轮询模式）"""
        logger.info("🤖 Instagram Bot 开始运行...")
        logger.info(f"🔄 消息检查间隔: {check_interval} 秒")
        logger.info("💡 提示: 按 Ctrl+C 停止机器人")
        
        self.running = True
        
        while self.running:
            try:
                self.check_new_messages()
                time.sleep(check_interval)
                
            except KeyboardInterrupt:
                logger.info("🛑 收到停止信号")
                self.running = False
                break
            except Exception as e:
                logger.error(f"❌ 运行异常: {e}")
                time.sleep(30)  # 出错后等待 30 秒再继续
        
        logger.info("👋 Instagram Bot 已停止")


async def main():
    """主函数"""
    try:
        # 创建机器人实例
        bot = InstagramBot(INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD)
        
        # 登录
        if not bot.login():
            logger.error("❌ 登录失败，无法启动机器人")
            sys.exit(1)
        
        # 运行机器人（轮询间隔 10 秒）
        bot.run(check_interval=10)
        
    except KeyboardInterrupt:
        logger.info("🛑 Bot 已停止")
    except Exception as e:
        logger.error(f"❌ Bot 运行异常: {e}")
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except Exception as e:
        logger.error(f"❌ 程序异常退出: {e}")
        sys.exit(1)
