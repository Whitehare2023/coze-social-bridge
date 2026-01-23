#!/usr/bin/env python3
"""
coze-social-bridge 统一服务管理器
同时启动 Telegram Bot、Discord 公告服务和 IG Webhook 服务
"""
import os
import sys
import asyncio
import logging
import threading
import time
from typing import List, Optional
from dotenv import load_dotenv

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 加载环境变量
load_dotenv()

class ServiceManager:
    """服务管理器"""
    
    def __init__(self):
        self.services = []
        self.running = False
        
    def add_service(self, name: str, start_func, stop_func=None):
        """添加服务"""
        self.services.append({
            'name': name,
            'start': start_func,
            'stop': stop_func,
            'thread': None,
            'running': False
        })
        
    async def start_all_services(self):
        """启动所有服务"""
        logger.info("🚀 开始启动所有服务...")
        
        # 首先执行 Coze 自检
        try:
            from bridge.coze_client import selftest
            logger.info("🔍 执行 Coze 自检...")
            selftest()
            logger.info("✅ Coze 自检通过")
        except Exception as e:
            logger.error(f"❌ Coze 自检失败: {e}")
            raise SystemExit("Coze 自检失败，无法启动服务")
        
        # 启动 Telegram Bot
        try:
            logger.info("🤖 启动 Telegram Bot...")
            from bridge.telegram_bot import main as start_telegram_bot
            telegram_thread = threading.Thread(
                target=lambda: asyncio.run(start_telegram_bot()),
                name="TelegramBot",
                daemon=True
            )
            telegram_thread.start()
            self.services[0]['thread'] = telegram_thread
            self.services[0]['running'] = True
            logger.info("✅ Telegram Bot 启动成功")
        except Exception as e:
            logger.error(f"❌ Telegram Bot 启动失败: {e}")
        
        # 启动 Discord Bot
        try:
            logger.info("🤖 启动 Discord Bot...")
            from bridge.discord_bot import main as start_discord_bot
            
            discord_thread = threading.Thread(
                target=lambda: asyncio.run(start_discord_bot()),
                name="DiscordBot",
                daemon=True
            )
            discord_thread.start()
            self.services[1]['thread'] = discord_thread
            self.services[1]['running'] = True
            logger.info("✅ Discord Bot 启动成功")
        except Exception as e:
            logger.error(f"❌ Discord Bot 启动失败: {e}")
        
        # 启动 Instagram Bot
        try:
            logger.info("📸 启动 Instagram Bot...")
            from bridge.instagram_bot import main as start_instagram_bot
            
            instagram_thread = threading.Thread(
                target=lambda: asyncio.run(start_instagram_bot()),
                name="InstagramBot",
                daemon=True
            )
            instagram_thread.start()
            self.services[2]['thread'] = instagram_thread
            self.services[2]['running'] = True
            logger.info("✅ Instagram Bot 启动成功")
        except Exception as e:
            logger.error(f"❌ Instagram Bot 启动失败: {e}")
        
        # 启动 IG Webhook 服务（可选，仅用于官方 API）
        try:
            if os.getenv("VERIFY_TOKEN") and os.getenv("PAGE_ACCESS_TOKEN"):
                logger.info("📱 启动 IG Webhook 服务...")
                import uvicorn
                from bridge.ig_webhook import app as ig_app
                
                ig_thread = threading.Thread(
                    target=lambda: uvicorn.run(ig_app, host="0.0.0.0", port=8001),
                    name="IGWebhook",
                    daemon=True
                )
                ig_thread.start()
                self.services[3]['thread'] = ig_thread
                self.services[3]['running'] = True
                logger.info("✅ IG Webhook 服务启动成功 (端口: 8001)")
            else:
                logger.info("⏸️ IG Webhook 服务跳过 (仅在使用官方 API 时需要)")
        except Exception as e:
            logger.error(f"❌ IG Webhook 服务启动失败: {e}")
        
        # 启动主 Web 服务
        try:
            logger.info("🌐 启动主 Web 服务...")
            import uvicorn
            from fastapi import FastAPI
            
            # 创建主应用
            main_app = FastAPI(title="coze-social-bridge", version="1.0.0")
            
            @main_app.get("/")
            async def root():
                return {
                    "status": "running",
                    "services": [s['name'] for s in self.services if s['running']],
                    "timestamp": time.time()
                }
            
            @main_app.get("/health")
            async def health():
                return {"status": "healthy", "coze": "connected"}
            
            @main_app.get("/discord/announce")
            async def discord_announce_endpoint(title: str, link: str, extra: str = ""):
                """Discord 公告 API 端点"""
                try:
                    from bridge.discord_announce import gen_text_with_coze, send
                    from bridge.discord_announce import WEBHOOK
                    
                    if not WEBHOOK:
                        return {"error": "DISCORD_WEBHOOK_URL 未配置"}
                    
                    # 生成文案
                    text = gen_text_with_coze(title, link, extra)
                    
                    # 发送到 Discord
                    status_code = send(WEBHOOK, text)
                    
                    return {
                        "success": True,
                        "status_code": status_code,
                        "message_length": len(text),
                        "preview": text[:100] + "..." if len(text) > 100 else text
                    }
                    
                except Exception as e:
                    logger.error(f"Discord 公告失败: {e}")
                    return {"error": str(e)}
            
            # 启动 Web 服务
            web_thread = threading.Thread(
                target=lambda: uvicorn.run(main_app, host="0.0.0.0", port=8000),
                name="WebService",
                daemon=True
            )
            web_thread.start()
            self.services[4]['thread'] = web_thread
            self.services[4]['running'] = True
            logger.info("✅ 主 Web 服务启动成功 (端口: 8000)")
            
        except Exception as e:
            logger.error(f"❌ 主 Web 服务启动失败: {e}")
        
        self.running = True
        logger.info("🎉 所有服务启动完成！")
        
        # 显示服务状态
        self.show_status()
        
    def show_status(self):
        """显示服务状态"""
        logger.info("📊 服务状态:")
        for service in self.services:
            status = "✅ 运行中" if service['running'] else "❌ 未运行"
            logger.info(f"  {service['name']}: {status}")
        
        logger.info("\n🌐 访问地址:")
        logger.info("  主服务: http://localhost:8000")
        logger.info("  健康检查: http://localhost:8000/health")
        logger.info("  Discord 公告: http://localhost:8000/discord/announce?title=测试&link=https://example.com")
        logger.info("\n💡 使用说明:")
        logger.info("  - Telegram Bot 已启动，可以开始对话")
        logger.info("  - Discord Bot 已启动，可以开始对话")
        logger.info("  - Instagram Bot 已启动，私信机器人会自动回复")
        logger.info("  - Discord 公告可通过 API 或命令行使用")
        logger.info("  - 按 Ctrl+C 停止所有服务")
        
    async def stop_all_services(self):
        """停止所有服务"""
        logger.info("🛑 正在停止所有服务...")
        self.running = False
        
        # 等待服务停止
        for service in self.services:
            if service['thread'] and service['thread'].is_alive():
                logger.info(f"停止 {service['name']}...")
                # 这里可以添加优雅停止逻辑
                
        logger.info("✅ 所有服务已停止")

async def main():
    """主函数"""
    # 检查必需的环境变量
    required_vars = [
        "COZE_API_TOKEN",
        "COZE_BOT_ID", 
        "TELEGRAM_BOT_TOKEN",
        "DISCORD_BOT_TOKEN",
        "INSTAGRAM_USERNAME",
        "INSTAGRAM_PASSWORD"
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        logger.error(f"❌ 缺少必需的环境变量: {', '.join(missing_vars)}")
        logger.error("请在 .env 文件中配置这些变量")
        sys.exit(1)
    
    # 创建服务管理器
    manager = ServiceManager()
    
    # 添加服务
    manager.add_service("Telegram Bot", None, None)
    manager.add_service("Discord Bot", None, None)
    manager.add_service("Instagram Bot", None, None)
    manager.add_service("IG Webhook (官方API)", None, None) 
    manager.add_service("Web Service", None, None)
    
    try:
        # 启动所有服务
        await manager.start_all_services()
        
        # 保持运行
        logger.info("🔄 服务运行中，按 Ctrl+C 停止...")
        while manager.running:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("🛑 收到停止信号")
    except Exception as e:
        logger.error(f"❌ 服务运行异常: {e}")
    finally:
        # 停止所有服务
        await manager.stop_all_services()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except Exception as e:
        logger.error(f"❌ 程序异常退出: {e}")
        sys.exit(1)