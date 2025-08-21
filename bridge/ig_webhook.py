"""
IG Webhook 服务（B 方案暂缓）
启用前请补充 IG 环境变量及 Webhook 校验（X-Hub-Signature）
"""
import os
import logging
from typing import Dict, Any

from dotenv import load_dotenv
import httpx
from fastapi import FastAPI, Request, Response

from .coze_client import ask_coze

load_dotenv()

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "")
PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN", "")
GRAPH_VERSION = os.getenv("FB_GRAPH_VERSION", "v19.0")

SEND_URL = f"https://graph.facebook.com/{GRAPH_VERSION}/me/messages?access_token={PAGE_ACCESS_TOKEN}"

app = FastAPI(title="coze-social-bridge IG webhook")
log = logging.getLogger("uvicorn.error")

@app.get("/healthz")
def healthz():
    return {"ok": True}

# 1) Webhook 验证（hub.challenge）
@app.get("/ig/webhook")
def verify(hub_mode: str = "", hub_verify_token: str = "", hub_challenge: str = ""):
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        return Response(content=hub_challenge, media_type="text/plain")
    return Response(status_code=403)

# 2) 接收消息事件
@app.post("/ig/webhook")
async def webhook(req: Request):
    body: Dict[str, Any] = await req.json()
    try:
        if body.get("object") != "instagram":
            return {"status": "ignored"}

        for entry in body.get("entry", []):
            for msg in entry.get("messaging", []):
                sender_id = (msg.get("sender") or {}).get("id")
                if not sender_id:
                    continue

                # 忽略 echo（平台会把自己发的消息回显）
                message = msg.get("message") or {}
                if message.get("is_echo"):
                    continue

                text = (message.get("text") or "").strip()
                postback = msg.get("postback") or {}
                payload = postback.get("payload")
                user_input = text or payload or ""
                if not user_input:
                    continue

                answer = ask_coze(user_input, user_id=f"ig-{sender_id}")
                answer = (answer[:900]) if len(answer) > 900 else answer  # IG 单条上限 ~1k

                await send_ig_text(sender_id, answer)

    except Exception as e:
        log.exception("webhook error: %s", e)

    # 必须 200，否则 Meta 会重试
    return {"status": "ok"}

async def send_ig_text(ig_scoped_id: str, text: str):
    if not PAGE_ACCESS_TOKEN:
        log.warning("PAGE_ACCESS_TOKEN not set; skip sending.")
        return

    payload = {
        "recipient": {"id": ig_scoped_id},
        "messaging_type": "RESPONSE",
        "message": {"text": text},
    }
    async with httpx.AsyncClient(timeout=20) as cli:
        r = await cli.post(SEND_URL, json=payload)
        try:
            r.raise_for_status()
        except httpx.HTTPStatusError as e:
            log.error("Send API error %s: %s", e.response.status_code, e.response.text)
            