# coze-social-bridge

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Discord](https://img.shields.io/badge/Discord-Bot-blue.svg)](https://discord.com/)
[![Telegram](https://img.shields.io/badge/Telegram-Bot-blue.svg)](https://telegram.org/)

一个强大的多平台 AI 客服机器人，基于 Coze 平台，支持 Telegram 和 Discord 双向对话。

## ✨ 功能特性

- 🤖 **Telegram Bot**: 智能客服对话，支持任意文本问答
- 💬 **Discord Bot**: 双向对话机器人，支持命令和自由对话
- 📸 **Instagram Bot**: 私信自动回复，支持实时对话
- 🎯 **Coze 集成**: 所有回复都通过 Coze AI 生成，确保高质量
- 🔒 **安全可靠**: 强制依赖 Coze，无兜底逻辑，确保 AI 质量
- 🚀 **一键启动**: 统一服务管理，同时启动所有平台
- 📊 **实时监控**: 结构化日志，便于调试和监控

## 🚨 重要说明

**本项目所有功能必须依赖 Coze，未配置 Coze 时进程将直接退出，不会提供任何兜底回复。**

## 🛠️ 环境要求

- **Python**: 3.10 或更高版本
- **操作系统**: macOS, Linux, Windows
- **网络**: 能访问 Coze API 和 Discord/Telegram API

## 📦 快速开始

### 1. 克隆项目

```bash
git clone git@github.com:Whitehare2023/coze-social-bridge.git
cd coze-social-bridge
```

### 2. 安装依赖

```bash
# 使用 pip 安装
pip install -r requirements.txt

# 或者使用 --user 标志（推荐）
pip install --user -r requirements.txt

# 如果遇到权限问题，使用
pip install --break-system-packages -r requirements.txt
```

### 3. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入以下配置
```

```bash
# Coze 配置（必需）
COZE_API_TOKEN=你的Coze个人访问令牌
COZE_BOT_ID=你的Coze机器人ID

# Telegram 配置（必需）
TELEGRAM_BOT_TOKEN=你的Telegram机器人Token

# Discord 配置（必需）
DISCORD_BOT_TOKEN=你的Discord_Bot_Token

# Instagram 配置（必需）
INSTAGRAM_USERNAME=你的Instagram用户名
INSTAGRAM_PASSWORD=你的Instagram密码

# IG Webhook 配置（可选，仅用于官方 API）
# VERIFY_TOKEN=你的Instagram_webhook_verify_token
# PAGE_ACCESS_TOKEN=你的Instagram_page_access_token
```

### 4. 启动服务

```bash
# 启动所有服务
python3 main.py
```

## 🔧 详细配置指南

### Coze 配置

1. 访问 [Coze](https://www.coze.com)
2. 登录后进入 Settings → Tokens
3. 创建新的 Personal Access Token
4. 在 Bot 页面找到你的 Bot ID

### Telegram Bot 配置

1. 在 Telegram 中找到 @BotFather
2. 发送 `/newbot` 创建新机器人
3. 获得 Bot Token

### Discord Bot 配置

1. 访问 [Discord Developer Portal](https://discord.com/developers/applications)
2. 创建新应用
3. 在 Bot 页面创建 Bot
4. 复制 Bot Token
5. 启用 **Message Content Intent** 权限
6. 生成邀请链接，邀请 Bot 到你的服务器

### Instagram Bot 配置

1. 使用你的 Instagram 账号（建议使用专门的客服账号）
2. 确保账号可以正常登录
3. 填入用户名和密码到 `.env` 文件
4. **重要提示**：
   - 首次登录可能需要验证（收验证码或在 App 中确认）
   - 建议使用已稳定使用的账号，避免触发风控
   - 机器人会自动回复所有私信消息

## 🚀 使用方法

### 启动所有服务

```bash
python3 main.py
```

启动后你会看到：
```
🚀 开始启动所有服务...
✅ Coze 自检通过
✅ Telegram Bot 启动成功
✅ Discord Bot 启动成功
✅ Instagram Bot 启动成功
✅ 主 Web 服务启动成功
🎉 所有服务启动完成！
```

**⚠️ 注意**：由于 Python 版本兼容性问题（需要 Python 3.10+），Instagram Bot 有两个版本：
- `instagram_bot.py` - 完整版（需要 Python 3.10+，集成 Coze AI）
- `instagram_bot_standalone.py` - 独立版（支持 Python 3.9，固定回复模式）

如果遇到依赖冲突，请使用独立版本：
```bash
python3 -m bridge.instagram_bot_standalone
```

### 单独启动服务

```bash
# 只启动 Telegram Bot
python3 -m bridge.telegram_bot

# 只启动 Discord Bot
python3 -m bridge.discord_bot

# 只启动 Instagram Bot
python3 -m bridge.instagram_bot

# 只启动 Coze 自检
python3 -m bridge.coze_selftest

# Discord 公告（命令行）
python3 -m bridge.discord_announce "标题" "链接" "补充说明"
```

### Web API 服务

启动后可以访问：
- **主页面**: http://localhost:8000
- **健康检查**: http://localhost:8000/health
- **Discord 公告 API**: http://localhost:8000/discord/announce

## 💬 机器人使用

### Telegram Bot

- 发送 `/start` 获取欢迎信息
- 直接发送任意文本进行智能问答
- 支持长文本自动截断（≤4096字符）

### Discord Bot

- 发送 `!start` 获取帮助信息
- 发送 `!ping` 测试连接状态
- 直接发送任意文本进行智能问答
- 支持长文本自动截断（≤2000字符）

### Instagram Bot

- 直接在 Instagram 私信机器人账号即可
- 机器人会自动回复所有私信（通过 Coze AI）
- 支持长文本自动截断（≤900字符）
- 轮询间隔 10 秒（可在代码中调整）

**详细配置说明**：
- 查看 [INSTAGRAM_SETUP.md](INSTAGRAM_SETUP.md) - 完整配置指南和故障排除
- 查看 [QUICKSTART_INSTAGRAM.md](QUICKSTART_INSTAGRAM.md) - 快速开始指南

## 📊 验收标准

- ✅ `python3 -m bridge.coze_selftest` 输出 "Coze OK: …" 且退出码 0
- ✅ Telegram: `/start` 正常，随意文本 2s 内返回 Coze 生成的答案
- ✅ Discord: `!start` 正常，随意文本返回 Coze 生成的答案
- ✅ Instagram: 私信机器人账号，10-20 秒内收到 Coze 生成的回复
- ✅ 任何未配置 Coze 的入口都不会返回兜底文本，而是退出并提示如何配置

## 🔒 安全提醒

- **不要把 `.env` 文件提交到 Git**
- 如果密钥泄露，请立即撤销并重新生成
- 所有网络请求使用 20s 超时
- 日志记录不包含敏感信息

## 🚫 故障排除

### Coze 连接失败
- 检查 `COZE_API_TOKEN` 和 `COZE_BOT_ID` 是否正确
- 确认 Coze 账户状态和 Agent 是否可用
- 检查网络连接和防火墙设置

### Telegram Bot 无响应
- 验证 `TELEGRAM_BOT_TOKEN` 是否有效
- 确认 Bot 是否已启动并在线
- 检查日志中的错误信息

### Discord Bot 无响应
- 验证 `DISCORD_BOT_TOKEN` 是否有效
- 确认 Bot 是否已加入服务器
- 检查是否启用了 Message Content Intent 权限

### Instagram Bot 无响应
- 检查 `INSTAGRAM_USERNAME` 和 `INSTAGRAM_PASSWORD` 是否正确
- 查看日志是否提示需要验证（两步验证、验证码等）
- 首次登录可能需要在 Instagram App 中确认
- 检查账号是否被限制（发送频率过高可能触发风控）

### 权限问题
- macOS 用户可能需要使用 `--break-system-packages` 标志
- 或者使用虚拟环境：`python3 -m venv .venv`

## 🏗️ 项目结构

```
coze-social-bridge/
├── bridge/                    # 核心模块
│   ├── coze_client.py        # Coze 客户端
│   ├── coze_selftest.py      # Coze 自检
│   ├── telegram_bot.py       # Telegram Bot
│   ├── discord_bot.py        # Discord Bot
│   ├── instagram_bot.py      # Instagram Bot（新增）
│   ├── discord_announce.py   # Discord 公告
│   └── ig_webhook.py         # IG Webhook（官方 API）
├── main.py                   # 统一服务管理器
├── requirements.txt           # 依赖包列表
├── .env.example              # 环境变量模板
├── .gitignore                # Git 忽略文件
└── README.md                 # 项目说明
```

## 📝 开发规范

- 启动前必须执行 Coze 自检
- 网络请求统一使用 httpx，超时 20s
- 打印结构化日志但不泄露密钥
- 遵循类型注解和代码规范
- 所有功能强制依赖 Coze

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 开发流程

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [Coze](https://www.coze.com) - 提供强大的 AI 能力
- [Discord.py](https://github.com/Rapptz/discord.py) - Discord Bot 框架
- [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) - Telegram Bot 框架

## 📞 支持

如果你遇到问题或有建议：

1. 查看 [Issues](https://github.com/Whitehare2023/coze-social-bridge/issues)
2. 创建新的 Issue
3. 联系项目维护者

---

⭐ 如果这个项目对你有帮助，请给它一个星标！
