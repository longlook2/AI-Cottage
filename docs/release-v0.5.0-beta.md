# AI Cottage v0.5.0 Beta · 在小屋安个家

[简体中文使用说明](../README.zh-CN.md) · [English guide](../README.md) · [Windows](../windows/README.md) · [Privacy](../PRIVACY.md)

## 中文

四位伙伴有各自的书桌，你也有自己的房间了。**在主窗口按 Ctrl+K，输入「我的房间」并回车**，点亮书桌上的灯，留一句话，或者在窗边看看河。

- 主人平时在屋里走动。点空地就能过去。打开「小屋主人」可换装、和伙伴单聊、送礼、看好感度，或带猫散步。
- 按名字找功能，也能按生活、学习、工具筛选。按 ↑ ↓ 选择，回车打开，Esc 退出。安排活动和动作预览收进了「更多」。
- 小人开会时点一下看现场。打开相应的监测后，伙伴等你处理时会提醒你。点提示可跳到应用，仍由你亲自决定是否批准。

### 下载和升级

Windows 10 或 11 x64。安装版和便携版都附带运行环境。请先核对下载来源和 SHA256SUMS.txt。安装包未签名，如果 Windows 拦截，请停止并保留系统保护。

| 文件 | 用途 |
| --- | --- |
| AI-Cottage-v0.5.0-beta-setup.exe | 当前用户安装，自动创建快捷方式 |
| AI-Cottage-v0.5.0-beta-win-x64.zip | 解压到可写目录，双击 Start.cmd，存档随文件夹走 |
| AI-Cottage-v0.5.0-beta-source.zip | 源码、完整测试、构建脚本及文档 |

先备份再关掉旧版。0.3.x 和 0.4.x 安装版沿用 %LOCALAPPDATA%\AI-Cottage\profile。便携版先复制整个旧目录，再把新包解压到副本。回退请使用升级前的备份，新房间和好感度等数据在旧程序中可能无法保留。更早版本迁移见使用说明。

### 使用边界

日常玩法无需账号。状态读取、审批提醒、天气和团队协作默认关闭。团队任务另行确认，可能消耗额度或产生费用。客户端版本会影响状态识别和窗口定位。剧情对白仍是中文，部分新增提示使用英文。模型、GPU 工具和 PDF 扩展需另行准备。

## English

**Press Ctrl+K, type My room and press Enter.** Leave a note on your desk, read by the window or start a focus timer. Click an empty spot to move your avatar. Open My avatar to change outfits, greet a friend, give gifts or take the cat for a walk.

- Filter Quick find by category or name. Use the arrow keys and Enter, or Esc to close. Activities and animation previews now have separate submenus.
- Click a resident to open their card or join a gathering. With monitoring enabled, a waiting indicator can take you to an app. You handle all approvals there.
- On Windows 10 or 11 x64, choose the setup executable for a per-user install or extract the portable ZIP to a writable folder and run Start.cmd. Both include Python. The source ZIP includes tests and build instructions. Verify the source and SHA256SUMS.txt before opening. The installer is unsigned. Stop if Windows blocks it.
- Back up your saves and close all running copies first. Installed 0.3.x and 0.4.x releases share the same profile. For portable upgrades, extract over a copy of the old folder. Restore the original backup if you downgrade. Older versions may drop new fields.
- Play offline without an account. Activity, alerts, weather and team jobs are opt-in. Confirmed team requests may incur charges. App detection varies by client version. Story dialogue remains in Chinese and some new hints fall back to English. Local models, GPU tools and PDF extras are separate downloads.
