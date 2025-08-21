"""
用法：
1) 在 Discord 频道里创建 Webhook，复制 URL 到 .env: DISCORD_WEBHOOK_URL=...
2) 运行：python -m bridge.discord_announce "今晚8点发布会 (UTC+8)" "https://your.link" "到场抽内测名额"
"""
import os
import sys
import logging
import httpx
from dotenv import load_dotenv

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 加载环境变量
load_dotenv()

# 环境变量校验
WEBHOOK = os.getenv("DISCORD_WEBHOOK_URL")
if not WEBHOOK:
    logger.error("❌ DISCORD_WEBHOOK_URL 未配置")
    logger.error("请在 .env 中设置 DISCORD_WEBHOOK_URL")
    raise SystemExit("DISCORD_WEBHOOK_URL 未配置")

# 启动时执行 Coze 自检
try:
    from .coze_client import selftest
    logger.info("🔍 启动前执行 Coze 自检...")
    selftest()
    logger.info("✅ Coze 自检通过，Discord 公告服务启动中...")
except Exception as e:
    logger.error(f"❌ Coze 自检失败: {e}")
    raise SystemExit("Coze 自检失败，Discord 公告服务无法启动")

PROMPT_TMPL = """请用中英双语各一段，生成一条活动通知：
- 主题：{title}
- 链接：{link}
- 补充：{extra}
风格：简洁、可复制粘贴；中英各不超过120字；末尾加2-3个相关话题标签。
"""

def gen_text_with_coze(title: str, link: str, extra: str) -> str:
    """使用 Coze 生成公告文案"""
    try:
        from .coze_client import ask_coze
        prompt = PROMPT_TMPL.format(title=title, link=link, extra=extra)
        logger.info(f"🤖 向 Coze 请求生成公告文案 (主题: {title})")
        return ask_coze(prompt, user_id="ops-bot")
    except Exception as e:
        logger.error(f"❌ Coze 文案生成失败: {e}")
        raise Exception(f"Coze 文案生成失败: {e}")

def send(webhook_url: str, text: str):
    """发送消息到 Discord Webhook"""
    if not webhook_url:
        raise SystemExit("请配置 DISCORD_WEBHOOK_URL 到 .env")
    
    # 检查消息长度（Discord 单条限制 2000 字符）
    if len(text) > 2000:
        logger.warning(f"⚠️ 消息过长 ({len(text)} 字符)，进行截断")
        text = text[:1997] + "..."
        logger.info(f"📝 截断后长度: {len(text)} 字符")
    
    try:
        with httpx.Client(timeout=20) as cli:
            r = cli.post(webhook_url, json={"content": text})
            r.raise_for_status()
            
            logger.info(f"✅ Discord 消息发送成功 (状态码: {r.status_code}, 长度: {len(text)})")
            return r.status_code
            
    except httpx.HTTPStatusError as e:
        logger.error(f"❌ Discord API 错误: {e.response.status_code} - {e.response.text}")
        raise Exception(f"Discord API 错误: {e.response.status_code}")
    except Exception as e:
        logger.error(f"❌ Discord 消息发送失败: {e}")
        raise Exception(f"Discord 消息发送失败: {e}")

def main():
    """主函数"""
    if len(sys.argv) < 2:
        logger.error("❌ 请提供公告标题")
        logger.info("用法: python -m bridge.discord_announce '标题' '链接' '补充说明'")
        sys.exit(1)
    
    title = sys.argv[1]
    link = sys.argv[2] if len(sys.argv) > 2 else "https://your.link"
    extra = sys.argv[3] if len(sys.argv) > 3 else "到场抽内测名额"
    
    logger.info(f"📢 开始生成 Discord 公告 (主题: {title})")
    
    try:
        # 生成文案
        text = gen_text_with_coze(title, link, extra)
        logger.info(f"📝 Coze 生成文案成功 (长度: {len(text)})")
        
        # 发送到 Discord
        status_code = send(WEBHOOK, text)
        
        if status_code in [200, 204]:  # 200 和 204 都是成功
            print("✅ 公告已成功发送到 Discord")
            sys.exit(0)
        else:
            logger.error(f"❌ Discord 发送失败，状态码: {status_code}")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"❌ 公告发送失败: {e}")
        print(f"❌ 公告发送失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()