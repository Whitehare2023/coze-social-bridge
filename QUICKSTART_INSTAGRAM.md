# Instagram Bot 快速开始 🚀

## ✅ 已完成的工作

1. ✅ 添加了 `instagrapi` 依赖库
2. ✅ 创建了 `bridge/instagram_bot.py` 机器人模块
3. ✅ 更新了 `main.py` 集成 Instagram Bot 启动
4. ✅ 更新了 `README.md` 添加使用说明
5. ✅ 安装了所有依赖
6. ✅ 通过语法检查

## 🎯 下一步操作

### 第 1 步：找到 Instagram 用户名

你提供的账号信息：
- **邮箱**：`rtt102590@gmail.com`
- **密码**：`gz!123456`

**重要**：Instagram 登录需要**用户名**（@xxx），不是邮箱！

请通过以下方式找到用户名：
1. 在手机上用 Instagram App 登录这个账号
2. 进入个人资料页面
3. 查看顶部的 `@用户名`（例如：`@rtt102590` 或其他）

### 第 2 步：配置 .env 文件

在项目根目录创建 `.env` 文件：

```bash
# 进入项目目录
cd /Users/whitehare2023/.cursor/worktrees/coze-social-bridge/pob

# 创建 .env 文件
cat > .env << 'EOF'
# Coze 配置（必需）
COZE_API_TOKEN=你的Coze个人访问令牌
COZE_BOT_ID=你的Coze机器人ID

# Telegram 配置（必需）
TELEGRAM_BOT_TOKEN=你的Telegram机器人Token

# Discord 配置（必需）
DISCORD_BOT_TOKEN=你的Discord_Bot_Token

# Instagram 配置（必需）
INSTAGRAM_USERNAME=你的Instagram用户名
INSTAGRAM_PASSWORD=gz!123456
EOF
```

**注意**：请将 `你的Instagram用户名` 替换为第 1 步找到的实际用户名！

### 第 3 步：单独测试 Instagram Bot

```bash
cd /Users/whitehare2023/.cursor/worktrees/coze-social-bridge/pob
python3 -m bridge.instagram_bot
```

**成功的话会看到**：
```
🔍 启动前执行 Coze 自检...
✅ Coze 自检通过，Instagram Bot 启动中...
🔐 正在登录 Instagram 账号: 你的用户名
✅ Instagram 登录成功！会话已保存
👤 账号信息: 你的用户名 (粉丝: XX)
🤖 Instagram Bot 开始运行...
```

### 第 4 步：测试对话功能

1. 用另一个 Instagram 账号
2. 给机器人账号发送私信："你好"
3. 等待 10-20 秒
4. 应该收到 Coze AI 生成的回复

### 第 5 步：启动完整服务

测试成功后，启动所有平台的机器人：

```bash
python3 main.py
```

## 🐛 可能遇到的问题

### 问题 1：需要两步验证

```
❌ 需要两步验证，请在 Instagram 应用中确认登录
```

**解决**：在 Instagram App 中确认登录通知

### 问题 2：需要验证码

```
❌ 需要验证码挑战
```

**解决**：
1. 在浏览器访问 instagram.com
2. 登录该账号并完成验证
3. 重新运行机器人

### 问题 3：用户名或密码错误

```
❌ Instagram 登录失败
```

**解决**：
1. 确认 .env 中的用户名是 Instagram 用户名（@xxx），不是邮箱
2. 确认密码正确
3. 尝试在手机 App 上登录验证账号状态

## 📊 机器人特性

- ✅ **自动回复私信**：收到私信后自动通过 Coze AI 生成回复
- ✅ **会话保存**：登录会话会保存，重启后快速恢复
- ✅ **智能截断**：自动处理超长消息（限制 900 字符）
- ✅ **实时监控**：每 10 秒检查一次新消息
- ✅ **错误处理**：遇到错误会自动重试登录

## 📝 文件清单

更新和新增的文件：

```
bridge/
├── instagram_bot.py          # 新增：Instagram 机器人核心代码
├── coze_client.py            # 不变：Coze AI 客户端
├── telegram_bot.py           # 不变：Telegram 机器人
├── discord_bot.py            # 不变：Discord 机器人
└── ...

main.py                       # 已更新：添加 Instagram Bot 启动逻辑
requirements.txt              # 已更新：添加 instagrapi 依赖
README.md                     # 已更新：添加 Instagram 使用说明
INSTAGRAM_SETUP.md            # 新增：详细配置和故障排除指南
QUICKSTART_INSTAGRAM.md       # 新增：本文件，快速开始指南
```

## 🎉 完成！

按照以上步骤操作后，你的 Instagram 机器人就可以正常工作了！

**提醒**：
- 建议使用专门的客服账号，不要用个人主账号
- Instagram 有频率限制，避免短时间内频繁操作
- 机器人会 24/7 运行，建议用 screen 或 tmux 保持后台运行

如有任何问题，请查看 `INSTAGRAM_SETUP.md` 获取详细的故障排除指南。
