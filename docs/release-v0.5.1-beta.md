# AI Cottage v0.5.1 Beta · 菜单能点了，引导更好懂

[简体中文使用说明](../README.zh-CN.md) · [English guide](../README.md) · [Windows](../windows/README.md) · [Privacy](../PRIVACY.md)

## 中文

**「更多」、「切换语言」和右键菜单以前选了没反应，这一版修好了。** 建议从 0.5.0 升级。

- 开着反重力版（Antigravity）或 Gemini 桌面版，Gemini 就在线，书房、卡片和头像与 Claude、Codex 一样大。「更多 → Gemini 状态与额度」里有两个默认关闭的开关，能看到反重力版每一步在做什么，还剩多少额度。
- 悬浮条改成两行，写着 Claude、Codex 和 Gemini 的剩余额度，还有 Muse 的本月预算。
- 剧情和对白有了七种语言。气泡、连载、奇遇、约定、便条和记忆都跟着界面语言换，存档不受影响。
- 第一次进屋，Muse 带你把顶上八个按钮逐个点一遍，前五个真的用一次：叫人冲咖啡，听四个人聊一段，看示例课表，排一次不派单的任务，拖一件摆设。周围压成灰色，只有要点的地方亮着。可以退回上一步，也可以随时跳过。
- 引导里会试小窗的固定和收起，再演习一次 Codex 在等你，最后坐上小沙发。
- 码头手账分三步导入 Notion 日程：复制提示词给你的 AI，选它做好的文件，马上看到结果。小屋不会为此连接 Notion，也不要密钥。
- 装了 Claude 桌面版，Claude 额度会自动核对，不用再照着用量页抄。每周重置时间填一次就行。
- 快捷入口能找到四位伙伴、活动和常用开关，在等你的人排最前。小窗顶栏也有入口。
- 新窗口不再压住顶上那排按钮，输入框点进去会变亮。

### 下载和升级

Windows 10 或 11 x64。安装版和便携版都附带运行环境。请先核对下载来源和 SHA256SUMS.txt。安装包未签名，如果 Windows 拦截，请停止并保留系统保护。

| 文件 | 用途 |
| --- | --- |
| AI-Cottage-v0.5.1-beta-setup.exe | 当前用户安装，自动创建快捷方式 |
| AI-Cottage-v0.5.1-beta-win-x64.zip | 解压到可写目录，双击 Start.cmd，存档随文件夹走 |
| AI-Cottage-v0.5.1-beta-source.zip | 源码、完整测试、构建脚本及文档 |

先备份再关掉旧版。0.3.x 到 0.5.0 的安装版沿用 %LOCALAPPDATA%\AI-Cottage\profile，旧版要自己卸载。便携版先复制整个旧目录，再把新包解压到副本。升级后想再看引导，点「更多 → 重看引导」。

### 使用边界

日常玩法无需账号。状态读取、审批提醒、天气和团队协作默认关闭。团队任务另行确认，可能消耗额度或产生费用。部分新增提示在其他语言里使用英文。用外文聊天建议装 4B 本地模型。模型、GPU 工具和 PDF 扩展需另行准备。

## English

**Choices in the More, Language and right-click menus did nothing in earlier versions. They work now.** Upgrading from 0.5.0 is recommended.

- Gemini is online while Antigravity or the Gemini desktop app is open, with a room, card and portrait the same size as Claude and Codex. More → Gemini activity and quota has two switches that start off: one shows each step Antigravity takes, the other shows the quota left.
- The floating bar has two rows, with quota for Claude, Codex and Gemini and the month's budget for Muse.
- Stories and dialogue now come in all seven languages. Speech bubbles, episodes, moments, plans, notes and memories follow the interface language, and your saves are untouched.
- On your first visit Muse walks you through the eight buttons at the top. In the first five you do something real: send someone to make coffee, listen to a chat, look through sample classes, plan a task without sending it, and move an ornament. Everything except the button to click is greyed out. Go back a step or skip at any time.
- The tour also tries pinning and folding the mini window, rehearses Codex waiting for you, and ends on the small sofa.
- Planner brings in a Notion schedule in three steps: copy a prompt for your AI, choose the file it makes, and see it at once. The cottage never connects to Notion for this and needs no key.
- With the Claude desktop app installed, Claude quota checks itself, so there is nothing to copy from the usage page. Add the weekly reset time once.
- Quick find lists the four residents, activities and common switches. Anyone waiting for you comes first. The mini window has the same button.
- New windows keep clear of the buttons at the top, and text fields light up when you can type in them.
- On Windows 10 or 11 x64, choose the setup executable for a per-user install or extract the portable ZIP to a writable folder and run Start.cmd. Both include Python. The source ZIP includes tests and build instructions. Verify the source and SHA256SUMS.txt before opening. The installer is unsigned. Stop if Windows blocks it.
- Back up your saves and close all running copies first. Installed 0.3.x to 0.5.0 releases share the same profile, and older versions stay until you uninstall them. For portable upgrades, extract over a copy of the old folder.
- To see the tour after upgrading, choose More, then Replay intro.
- Play offline without an account. Activity, alerts, weather and team jobs are opt-in. Confirmed team requests may incur charges. Some new hints fall back to English. For chats outside Chinese, the 4B local model is recommended.
