import os
import logging
from typing import Iterable
from dotenv import load_dotenv

# Coze 官方 Python SDK
from cozepy import Coze, TokenAuth, Message, ChatEventType, COZE_COM_BASE_URL

load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 环境变量校验
COZE_API_TOKEN = os.getenv("COZE_API_TOKEN")
COZE_BOT_ID = os.getenv("COZE_BOT_ID")

if not COZE_API_TOKEN or not COZE_BOT_ID:
    logger.error("❌ Coze 配置缺失")
    logger.error("请在 .env 中设置：")
    logger.error("  COZE_API_TOKEN=你的Coze个人访问令牌")
    logger.error("  COZE_BOT_ID=你的Coze机器人ID")
    raise SystemExit("Coze 配置不完整，进程退出")

# 初始化 Coze 客户端
try:
    _coze = Coze(auth=TokenAuth(COZE_API_TOKEN), base_url=COZE_COM_BASE_URL)
    logger.info("✅ Coze 客户端初始化成功")
except Exception as e:
    logger.error(f"❌ Coze 客户端初始化失败: {e}")
    raise SystemExit("Coze 客户端初始化失败")

def selftest() -> str:
    """向 Coze 发送测试消息，返回前60字符预览"""
    try:
        logger.info("🔍 开始 Coze 自检...")
        chunks = []
        stream: Iterable = _coze.chat.stream(
            bot_id=COZE_BOT_ID,
            user_id="selftest",
            additional_messages=[Message.build_user_question_text("ping")],
        )
        
        for ev in stream:
            if ev.event == ChatEventType.CONVERSATION_MESSAGE_DELTA:
                if ev.message and ev.message.content:
                    chunks.append(ev.message.content)
        
        text = "".join(chunks).strip()
        if not text:
            raise Exception("收到空回复")
        
        preview = text[:60] + "..." if len(text) > 60 else text
        logger.info(f"✅ Coze 自检成功: {preview}")
        return text
        
    except Exception as e:
        logger.error(f"❌ Coze 自检失败: {e}")
        raise Exception(f"Coze 自检失败: {e}")

def ask_coze(question: str, user_id: str = "user") -> str:
    """向 Coze Agent 提问，返回文本答案"""
    try:
        logger.info(f"🤖 向 Coze 提问 (user_id: {user_id}, 长度: {len(question)})")
        
        chunks = []
        stream: Iterable = _coze.chat.stream(
            bot_id=COZE_BOT_ID,
            user_id=user_id,
            additional_messages=[Message.build_user_question_text(question)],
        )
        
        for ev in stream:
            if ev.event == ChatEventType.CONVERSATION_MESSAGE_DELTA:
                if ev.message and ev.message.content:
                    chunks.append(ev.message.content)

        text = "".join(chunks).strip()
        if not text:
            raise Exception("收到空回复")
            
        logger.info(f"✅ Coze 回复成功 (长度: {len(text)})")
        return text
        
    except Exception as e:
        logger.error(f"❌ Coze 调用失败 (user_id: {user_id}): {e}")
        raise Exception(f"Coze 调用失败: {e}")
    