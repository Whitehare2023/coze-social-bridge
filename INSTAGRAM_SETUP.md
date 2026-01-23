# Instagram Bot 配置和测试指南

## 📋 配置步骤

### 1. 确认 Instagram 用户名

**重要**：Instagram 登录需要使用**用户名**，而不是邮箱！

- 注册邮箱：`rtt102590@gmail.com`
- 密码：`gz!123456`
- **需要确认的**：Instagram 实际的用户名（@xxx）

你可以通过以下方式找到用户名：
1. 在 Instagram App 中登录
2. 点击个人资料
3. 查看顶部显示的 @用户名

### 2. 创建或更新 .env 文件

在项目根目录创建 `.env` 文件（如果还没有的话）：

```bash
cd /Users/whitehare2023/.cursor/worktrees/coze-social-bridge/pob
```

创建 `.env` 文件并添加以下内容：

```bash
# Coze 配置（必需）
COZE_API_TOKEN=你的Coze个人访问令牌
COZE_BOT_ID=你的Coze机器人ID

# Telegram 配置（必需）
TELEGRAM_BOT_TOKEN=你的Telegram机器人Token

# Discord 配置（必需）
DISCORD_BOT_TOKEN=你的Discord_Bot_Token

# Instagram 配置（必需）
INSTAGRAM_USERNAME=你的Instagram用户名（注意：不是邮箱！）
INSTAGRAM_PASSWORD=gz!123456
```

### 3. 单独测试 Instagram Bot

在配置好环境变量后，先单独测试 Instagram Bot：

```bash
python3 -m bridge.instagram_bot
```

**预期输出**：
```
🔍 启动前执行 Coze 自检...
✅ Coze 自检通过，Instagram Bot 启动中...
🔐 正在登录 Instagram 账号: 你的用户名
✅ Instagram 登录成功！会话已保存
👤 账号信息: 你的用户名 (粉丝: XX)
🤖 Instagram Bot 开始运行...
🔄 消息检查间隔: 10 秒
💡 提示: 按 Ctrl+C 停止机器人
```

### 4. 测试机器人回复功能

1. 使用另一个 Instagram 账号
2. 给机器人账号发送私信（例如："你好"）
3. 等待 10-20 秒
4. 应该会收到通过 Coze AI 生成的回复

### 5. 启动完整服务

测试通过后，启动所有服务：

```bash
python3 main.py
```

**预期输出**：
```
🚀 开始启动所有服务...
🔍 执行 Coze 自检...
✅ Coze 自检通过
🤖 启动 Telegram Bot...
✅ Telegram Bot 启动成功
🤖 启动 Discord Bot...
✅ Discord Bot 启动成功
📸 启动 Instagram Bot...
✅ Instagram Bot 启动成功
🌐 启动主 Web 服务...
✅ 主 Web 服务启动成功 (端口: 8000)
🎉 所有服务启动完成！
```

## ⚠️ 常见问题

### 问题1：需要两步验证

**错误信息**：
```
❌ 需要两步验证，请在 Instagram 应用中确认登录
```

**解决方案**：
1. 打开 Instagram App
2. 会收到登录通知，点击"这是我"确认
3. 重新运行机器人

### 问题2：需要验证码挑战

**错误信息**：
```
❌ 需要验证码挑战: ...
请在浏览器中登录一次该账号，完成验证后再试
```

**解决方案**：
1. 在浏览器中访问 instagram.com
2. 登录该账号
3. 完成任何验证（验证码、人机验证等）
4. 重新运行机器人

### 问题3：登录频繁

**错误信息**：
```
❌ 登录频繁，请等待几分钟后重试
```

**解决方案**：
- 等待 5-10 分钟后重试
- Instagram 有频率限制，避免短时间内多次登录

### 问题4：会话过期

**现象**：机器人运行一段时间后停止响应

**解决方案**：
- 机器人会自动尝试重新登录
- 如果自动登录失败，手动重启机器人即可

## 📊 日志说明

### 正常运行的日志：
```
💬 收到新消息 from @用户名 (ID: xxx): 你好...
🤖 向 Coze 提问 (user_id: ig-xxx, 长度: 6)
✅ Coze 回复成功 (长度: 120)
✅ 回复用户 @用户名 成功 (长度: 120)
```

### 错误日志：
```
❌ 处理消息失败: ...
❌ 检查消息失败: ...
```

## 🔧 高级配置

### 调整消息检查频率

编辑 `bridge/instagram_bot.py`，在 `run()` 方法中修改：

```python
# 默认 10 秒检查一次
bot.run(check_interval=10)

# 改为 5 秒检查一次（更快响应，但更耗资源）
bot.run(check_interval=5)

# 改为 30 秒检查一次（减少请求频率）
bot.run(check_interval=30)
```

### 会话文件位置

会话文件保存在：`/tmp/instagram_session_{用户名}.json`

如果遇到登录问题，可以删除该文件重新登录：
```bash
rm /tmp/instagram_session_*.json
```

## 📝 注意事项

1. **账号安全**：建议使用专门的客服账号，不要使用个人主账号
2. **频率限制**：Instagram 对 API 调用有限制，避免过于频繁的操作
3. **会话管理**：会话文件会保存登录状态，重启后可快速恢复
4. **消息延迟**：机器人采用轮询方式，会有 10-20 秒的响应延迟
5. **长期运行**：建议使用 `screen` 或 `tmux` 保持进程在后台运行

## 🚀 后台运行

使用 screen 或 tmux 保持服务运行：

```bash
# 使用 screen
screen -S coze-bot
python3 main.py
# 按 Ctrl+A 再按 D 分离会话

# 重新连接
screen -r coze-bot

# 或使用 tmux
tmux new -s coze-bot
python3 main.py
# 按 Ctrl+B 再按 D 分离会话

# 重新连接
tmux attach -t coze-bot
```

## ✅ 验收清单

- [ ] Instagram 账号可以正常登录
- [ ] 机器人启动无错误
- [ ] 发送私信可以收到 Coze 生成的回复
- [ ] 回复内容质量符合预期
- [ ] 日志显示正常
- [ ] 长时间运行稳定

---

如有问题，请查看日志输出或联系技术支持。
