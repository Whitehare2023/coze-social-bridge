"""
Instagram 机器人（独立版本，不依赖 Coze，适用于 Python 3.9）
直接返回固定回复，不需要 Coze AI
运行：python3 -m bridge.instagram_bot_standalone
"""
import os
import sys
import time
import logging
from typing import Optional
from dotenv import load_dotenv
from datetime import datetime, timedelta

from instagrapi import Client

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

# 固定回复（测试用）
DEFAULT_REPLY = """你好！👋 

我是智能客服机器人。

目前我正在测试模式下运行。如需帮助，请稍后再试或联系人工客服。

感谢你的理解！🙏"""


class InstagramBot:
    """Instagram 机器人类（独立版本）"""
    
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
            try:
                user_info = self.client.account_info()
                logger.info(f"👤 账号信息: {user_info.username} (粉丝: {user_info.follower_count})")
            except Exception as e:
                logger.warning(f"⚠️ 无法获取账号信息: {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Instagram 登录失败: {e}")
            logger.error(f"请检查：")
            logger.error(f"  1. 用户名是否正确（@{self.username}）")
            logger.error(f"  2. 密码是否正确")
            logger.error(f"  3. 账号是否需要验证")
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
                
                # 生成回复（固定回复）
                try:
                    answer = DEFAULT_REPLY
                    
                    # 发送回复
                    self.client.direct_send(answer, thread_ids=[thread_id])
                    logger.info(f"✅ 回复用户 @{sender_username} 成功 (长度: {len(answer)})")
                    
                except Exception as e:
                    logger.error(f"❌ 处理消息失败: {e}")
                    # 发送错误提示
                    error_msg = "抱歉，系统繁忙，请稍后再试 🙏"
                    try:
                        self.client.direct_send(error_msg, thread_ids=[thread_id])
                    except:
                        pass
                
                # 标记为已处理
                self.processed_threads.add(thread_id)
                
        except Exception as e:
            logger.error(f"❌ 检查消息失败: {e}")
    
    def run(self, check_interval: int = 10):
        """运行机器人（轮询模式）"""
        logger.info("🤖 Instagram Bot 开始运行...")
        logger.info(f"🔄 消息检查间隔: {check_interval} 秒")
        logger.info("💡 提示: 按 Ctrl+C 停止机器人")
        logger.info(f"📝 当前模式: 固定回复（测试模式）")
        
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


def main():
    """主函数"""
    try:
        logger.info("=" * 60)
        logger.info("Instagram Bot (独立版本 - 适用于 Python 3.9)")
        logger.info("=" * 60)
        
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
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
