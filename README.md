<a name="english"></a>

<div align="center">
<img src="docs/media/banner.png" alt="Four pixel residents and a cat on a deck by the Thames, with London at night behind them">

# AI Cottage · AI 小屋

**See whether Claude, Codex and Gemini are busy or waiting for you, and how much quota is left, without switching windows. Four pixel residents live here and keep you company.**

Windows x64 · v0.5.3 Beta · [MIT](LICENSE) · [简体中文 ↓](#简体中文)

<a href="docs/media/workbench-en.gif"><img width="860" src="docs/media/workbench-en.gif" alt="Hovering over the desks brings up Claude’s twin screens and the pixel editor on Codex’s monitor"></a>

*Activity and usage figures are simulated.* [Full-size still](docs/media/cottage-en.png) · [Release notes](docs/release-v0.5.3-beta.md)
</div>

**Explore offline.** Leave the three switches off, enter the cottage and click the little sofa to join a conversation. No account or model required. The residents remember their plans and meet again. Stories and dialogue come in all seven languages.

**See activity as you work.** Enable **Activity and usage** in Setup. In the full or expanded mini view, hover over any monitor for half a second. Move away to close it.

## Move in

Press **Ctrl+K** in the main window and type **My room**. Quick find also lists the four residents, activities such as brewing coffee, and switches such as Sound. The mini window has the same button in its title bar. Press Enter to sit at the window, read or leave a desk note. Search for **Gifts**, **Bonds** or **Invites** to spend time with the others.

| [Quick find](docs/media/quick-en.png) | [My room](docs/media/myroom-en.png) |
| :---: | :---: |
| ![Find an activity or tool by name](docs/media/quick-en.png) | ![A desk, bed, bookcase and lamp overlooking the river](docs/media/myroom-en.png) |

- Click an empty spot to walk there. Shift-click to move near interactive furniture.
- Click a resident to see their card. During a gathering you can jump to the conversation. If they need your input, a click tries to bring the relevant app forward. You still decide what to approve.
- Use **More** for activity and animation menus. Searching or opening the team panel never starts a job.

<p align="center">
  <a href="docs/media/movie-en.gif"><img width="760" src="docs/media/movie-en.gif" alt="Four residents take their seats on the sofa and chat as the projection starts"></a><br>
  <sub>Movie night · The four residents settle in for the first episode of <em>Slow Boat to Mars</em>.</sub>
</p>

## Read the room

| Badge | Desk | What you can see |
| --- | --- | --- |
| Orange sun · Claude | Twin screens | Pages filling up during replies and turning during reading |
| Mint knot · Codex | Widescreen | A pixel editor for file writes and a scrolling terminal for commands |
| Ice-blue feather · Muse | Portrait display | Team planning, reports and a gold rim when a reply is needed |
| Violet and pink star · Gemini | Widescreen | Online while Antigravity or the Gemini app is open. Turn on two extra options to see each step in Antigravity and the quota left |

The art reflects an activity category. **No screen capture, file contents, conversation text or extra model calls are involved in the close-up.** Check the cards for available quota and reset times, or fold the cottage into a small bar in the corner.

| Rearrange the living room | Follow the conversation | Mini window |
| :---: | :---: | :---: |
| [![Decorating](docs/media/studio-en.png)](docs/media/studio-en.png) | [![Chat window](docs/media/chat-en.png)](docs/media/chat-en.png) | [![Mini window](docs/media/mini-en.png)](docs/media/mini-en.png) |

## What you can do

| Feature | How it works |
| --- | --- |
| Check AI usage | Optional. Reads local Claude, Codex and Muse records. Codex figures update after each reply. With the Claude desktop app installed, the cottage checks Claude's quota by itself and estimates in between. You add the weekly reset time once. Without the app, copy the numbers from Claude's usage page. Gemini's quota is a separate switch and needs Google's `agy` tool. |
| Things to do together | Sit in the lounge and talk, watch a series, build a puzzle, water the mint, leave notes, meet small surprises, decorate. No account needed. |
| Focus and study | Focus sessions, notes, a book shelf, practice cards and a calendar snapshot you import yourself. |
| Give the team a task | Off by default. Preview the task and sources, choose who writes, then confirm each job. Finished work gets a free local check. If it finds errors, you can approve one revision by Claude. |

<p align="center">
  <a href="docs/media/team-en.gif"><img width="820" src="docs/media/team-en.gif" alt="Muse plans a study session, Gemini suggests a quiz, Claude drafts a schedule and Codex checks the timing before Muse reports back."></a><br>
  <sub>A 30-minute study plan · Simulated conversation. Preview is free. Confirming a real task may use paid quota.</sub>
</p>

## Install

Find the Windows builds under **Assets** in the [v0.5.3 Beta release](https://github.com/longlook2/AI-Cottage/releases/tag/v0.5.3-beta).

Most people want the installer. The beta is not code-signed, so Windows may stop it. See [what to do](#if-windows-stops-it) below.

- **Installer**: open `AI-Cottage-v0.5.3-beta-setup.exe`. It installs for the current user, includes Python, and adds desktop and Start menu shortcuts. See the [Windows guide](windows/README.md).
- **Portable**: extract `AI-Cottage-v0.5.3-beta-win-x64.zip` to a new writable folder and open Start.cmd. Saves stay in that folder.
- **Source**: with 64-bit Python 3.14 and Tcl/Tk, open Start.cmd or run `python open.pyw`.

### If Windows stops it

The first time you run it, Windows may say "Windows protected your PC" and show an unknown publisher. The usual reason is that the file is unsigned and new to Windows. That alone does not mean it is safe, so check it first.

1. Download only from this repository's Releases page.
2. Open PowerShell in your downloads folder, run `Get-FileHash .\AI-Cottage-v0.5.3-beta-setup.exe` and compare the result with its line in SHA256SUMS.txt. If they differ, delete the file.
3. If both are right and you trust this project, choose **More info**, then **Run anyway**.

Stop if Windows says it found a virus or a threat, or if there is no **Run anyway**. Never turn off Windows protection to install the cottage. A matching checksum shows the download is intact. It does not prove who made it.

No release is signed yet. The [Code signing policy](CODE_SIGNING.md) says how signing will work.

### First launch

Six short pages say what the cottage is for, how to read status and quota, who lives here, what there is to do and how it helps with work. You can skip them.

[![The first page of the introduction](docs/media/intro-en.png)](docs/media/intro-en.png)

The last page asks for your city and three switches. Language and city are already picked from your Windows settings, so change them if they are wrong. Usage, approval alerts and live weather all start off. Choose **Clear all** to keep the three features off, or tick **Activity and usage** to follow local activity. Confirm to save. If an older beta had weather on, that box stays ticked for you to review.

Inside, Muse guides you through twelve steps. You try things for real: send someone to make coffee, listen to a chat, move an ornament. Finish each one to enable **Next**. The guide follows the active window. Choose **Skip tour** at any time.

The first five steps let you filter shortcuts, pick chat participants and open memories, check classes and tasks, explore the team tabs, preview colours and view friendships. The calendar practice stops at the import instructions. Try picking a lead writer without sending a task or incurring charges. The exercise restores your previous choice. Colour previews do not need saving. Then try pinning and folding the mini window, rehearse responding to Codex and sit on the small sofa. Clicking Codex in the rehearsal opens no other app.

- See it again: **More → Replay intro**, or search for it in Quick find.
- Find out where everything is: **More → Guide**.
- Bring in your Notion schedule: open **Planner** and follow the three steps. The cottage never connects to Notion for this and needs no key.
- See your Claude quota: it fills in by itself if you have the Claude desktop app. Choose **Add the reset time** on the card once. Without the app, choose **Enter it** and copy the numbers from the official usage page.
- See what Gemini is doing in Antigravity, and its quota: open **More → Gemini activity and quota**. Both switches start off.

Change things later under **More → Language · Setup**, or right-click the mini window. The monthly Muse budget (£3 by default) and local dialogue are there too. The **Language** button at the top of the big window switches language straight away.

### Your city

The skyline, clock, weather and holidays follow the city you pick, and a change applies at once. The first screen suggests one from the time zone and region set in Windows. It does not locate you or go online.

![Pixel skylines of eight cities](docs/media/cities.png)

There are 17: London, Manchester, Paris, Berlin, Madrid, Beijing, Shanghai, Guangzhou, Hong Kong, Taipei, Singapore, Tokyo, Seoul, Sydney, New York, Toronto and San Francisco. Anywhere else, choose **My city**: it uses your PC's clock and has no weather.

### Languages

The interface comes in 简体中文, English, 日本語, 한국어, Español, Français and Deutsch. Team results are written in the language you choose, and the result check reads length limits in all seven and reports in yours. Stories, dialogue, the residents' notes and memories switch with the interface. What you write is never changed.

- Some new hints and activity messages use English when a local translation is unavailable.
- With the optional 4B local model, residents answer you in your language. In English it also rewords their scenes. In the other five, scenes use the written lines, and so do greetings and replies to how you feel, because the small model is not good enough there.

No native speaker has reviewed the Japanese, Korean, Spanish, French or German text. Corrections are welcome, and each language is two files, such as lang_ja.py for the interface and tale_ja.py for stories and dialogue.

### Upgrade

Back up your saves and close the cottage first. Keep a separate copy before switching back to an older version. Older builds may omit room, gift and friendship data when saving.

| From | What to do |
| --- | --- |
| Beta 0.1.0, 0.1.1 or 0.2.0, installed | Run the new setup. On first launch it copies your saves and models. The old folder is not changed. |
| Beta 0.3.0 to 0.5.2, or Alpha 0.1.0 or 0.1.1 | Run the new setup. It uses the same saves. |
| Any portable copy | Extract the new ZIP over the old folder. The ZIP contains no saves. |
| Portable to installed | Before the first launch, copy the .json files and the life_logs, team_private and engine folders to `%LOCALAPPDATA%\AI-Cottage\profile`. |

If you have used both Alpha and Beta, the Alpha saves are used. Beta saves stay in `%LOCALAPPDATA%\AI Cottage Data`.

## Optional local dialogue

Built-in lines work without a model. For free conversation, place an NVIDIA CUDA build of [llama.cpp](https://github.com/ggml-org/llama.cpp/releases) with llama-completion.exe and its DLLs in `engine/cuda` in the save folder. It must support `--binary-file` and `--grammar-file`. The setup window can open the folder, check your GPU, and download or import [Qwen3 1.7B Q8_0](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) or [4B Q4_K_M](https://huggingface.co/Qwen/Qwen3-4B-GGUF) after checking size and SHA-256.

## Privacy and cost

Saves are in `%LOCALAPPDATA%\AI-Cottage\profile` and backups are beside them. Team tasks send the content you select to the services you choose and may use quota or cost money. The Muse budget covers only what the cottage itself sends. Read [Privacy](PRIVACY.md) and [Security](SECURITY.md) before connecting an account.

## Development

Run `python -m tests` on Windows. Tests use temporary folders and simulated replies. See [Contributing](CONTRIBUTING.md), the [Chinese manual](说明.md) and the [changelog](CHANGELOG.md).

This is an independent project. Provider names identify integrations and belong to their owners. Model weights, CUDA tools, optional PDF components and accounts are separate and have their own terms.

---

# 简体中文

<div align="center">
<img src="docs/media/banner.zh-CN.png" alt="四位像素伙伴和猫站在泰晤士河边的露台上，身后是夜里的伦敦">

# AI 小屋 · AI Cottage

**不用切窗口，就能看到 Claude、Codex 和 Gemini 在忙、在等你，还剩多少额度。屋里还住着四个像素小人，陪你干活。**

Windows x64 · v0.5.3 Beta · [MIT](LICENSE) · [English ↑](#english)

<a href="docs/media/workbench.gif"><img width="860" src="docs/media/workbench.gif" alt="鼠标移到工作台上，放大查看 Claude 的双屏和 Codex 的像素编辑器"></a>

*工作状态和用量均为模拟数据。* [查看静态大图](docs/media/cottage.png) · [版本说明](docs/release-v0.5.3-beta.md)
</div>

**只想先逛逛？** 无需账号或模型。第一次打开，保留三个开关关闭，点「进入小屋」。点小沙发和他们聊聊，或者看四个人串门、约定下一场电影。

**想看工作进度？** 在设置里开启「本机状态与用量」，小人会跟随能识别到的活动。注意头上的徽章和桌上的电脑。

## 先去自己的房间

在小屋主窗口按 **Ctrl+K**，输入「我的房间」并回车。这里也能找伙伴、安排冲咖啡、开关提示音，小窗顶栏中间有同样的按钮。点窗户看河景，点书柜看书，也能在书桌上留一句话。想和伙伴玩，搜「礼物」「好感度」或「邀请」就能直达。

| [快捷入口](docs/media/quick.png) | [我的房间](docs/media/myroom.png) |
| :---: | :---: |
| ![按生活、学习、工具筛选入口](docs/media/quick.png) | ![窗边的书桌、台灯、书柜和床](docs/media/myroom.png) |

- 点空地，主人就会走过去。按住 Shift 再点，可以走到摆件旁边。
- 点伙伴看人物卡。聚会中会打开聊天现场，有人等你时会尝试切到对应应用。审批仍由你完成。
- 在「更多」里安排活动或预览动作。搜索和打开团队面板都不会派单。

<p align="center">
  <a href="docs/media/movie.gif"><img width="760" src="docs/media/movie.gif" alt="四位伙伴坐上沙发，投影亮起，大家边看边聊"></a><br>
  <sub>电影夜 · 四位伙伴在客厅集合，一起看《慢船去火星》第一集。</sub>
</p>

## 认认四位伙伴

| 徽章 | 工作台 | 能看到什么 |
| --- | --- | --- |
| 橙色太阳 · Claude | 双屏 | 写回复时逐行铺满纸页，查阅时切换文档 |
| 绿绳结 · Codex | 宽屏 | 写文件时出现彩色编辑器，运行命令时终端滚动 |
| 冰蓝羽毛 · Muse | 竖屏 | 分工和汇报，等待时亮起金边 |
| 紫粉星 · Gemini | 宽屏 | 开着反重力版（Antigravity）或 Gemini 桌面版就在线。另外打开两个开关，还能看到反重力版每一步在做什么、还剩多少额度 |

大窗或展开的小窗里，鼠标停在任一电脑上半秒就能放大，移开收回。动画只表示活动类别，画面由像素绘制。**不截屏，不展示文件和聊天正文，不为特写请求模型。** 卡片显示可用的额度和重置时间，收起后只占桌角一条。

| 布置客厅 | 听他们聊天 | 小窗 |
| :---: | :---: | :---: |
| [![布置小屋](docs/media/studio.png)](docs/media/studio.png) | [![小屋对话](docs/media/chat.png)](docs/media/chat.png) | [![小窗](docs/media/mini.png)](docs/media/mini.png) |

## 能做什么

| 功能 | 说明 |
| --- | --- |
| 看 AI 用量 | 可选。读取本机的 Claude、Codex、Muse 记录。Codex 的数字在每次回复后更新。装了 Claude 桌面版，小屋会自动核对 Claude 额度，中间靠估算，每周重置时间填一次就行。没装就照官方用量页填。Gemini 的额度是单独的开关，要用 Google 的 `agy` 工具。 |
| 和他们一起玩 | 坐进客厅说话、看连载、拼图、浇薄荷、贴便条、碰上奇遇、布置房间。不需要账号。 |
| 专注和学习 | 陪读、便条、书架、抽问卡，还可以手动导入日程。 |
| 给团队派任务 | 默认关闭。先预览任务和资料，选好主笔，每单单独确认。成品在本机免费验收，有明确错误时可以单独确认一次 Claude 返工。 |

<p align="center">
  <a href="docs/media/team.gif"><img width="820" src="docs/media/team.gif" alt="Muse 分工，Gemini 建议闭卷自测，Claude 起草复习计划，Codex 核对用时，Muse 汇报。"></a><br>
  <sub>四人协作制定 30 分钟复习计划 · 模拟演示。预览免费，确认真实任务后可能消耗付费额度。</sub>
</p>

## 安装

在 [v0.5.3 Beta 下载页](https://github.com/longlook2/AI-Cottage/releases/tag/v0.5.3-beta) 的 Assets 下选择文件。大多数人选安装版就行。测试版没有数字签名，Windows 可能会拦，[下面](#windows-拦住了怎么办)写了怎么办。

- **安装版**：打开 `AI-Cottage-v0.5.3-beta-setup.exe`。装到当前用户，自带 Python，会添加桌面和开始菜单快捷方式。见 [Windows 指南](windows/README.md)。
- **便携版**：把 `AI-Cottage-v0.5.3-beta-win-x64.zip` 解压到可写的新文件夹，双击 Start.cmd。存档就在这个文件夹里。
- **源码**：准备 64 位 Python 3.14（带 Tcl/Tk），双击 Start.cmd 或运行 `python open.pyw`。

### Windows 拦住了怎么办

没有数字签名的新程序，第一次打开时 Windows 多半会显示「Windows 已保护你的电脑」，发布者写着未知。意思是 Windows 还不认识这个文件，不代表它安全，所以先核对。

1. 只从本仓库的 Releases 页面下载。
2. 在下载文件夹里打开 PowerShell，运行 `Get-FileHash .\AI-Cottage-v0.5.3-beta-setup.exe`，和 SHA256SUMS.txt 里那一行比对。不一样就删掉。
3. 两样都对，你也信任这个项目，再点「更多信息」，然后点「仍要运行」。

如果 Windows 说发现病毒或威胁，或者没有「仍要运行」，就不要安装。不要为了装小屋关掉系统保护。校验值相同只说明文件下载完整，不能证明是谁做的。

目前没有任何版本签过名，以后怎么签写在[代码签名政策](CODE_SIGNING.md)里。

### 第一次打开

先看六页介绍：小屋是做什么的，怎么看状态和额度，屋里住着谁，能玩什么，能帮什么忙。可以跳过。

[![第一页介绍](docs/media/intro.png)](docs/media/intro.png)

最后一页选城市和三个开关。语言和城市已经按 Windows 的设置选好，不对就改。用量、审批提醒、实时天气三个开关都默认关闭。可以点「全部取消」，确认后才保存。只想看本机活动就勾第一项。如果旧 Beta 里开着天气，那一项会先勾上。

进屋后，Muse 会带你走十二步。每个入口都真的用一次：叫人冲咖啡、听一段聊天、拖一件摆设。做完亮框里的事，「下一步」才会亮起。提示卡会跟着窗口移动，随时可以点「跳过引导」。

前五步会带你筛选快捷入口、选择聊天伙伴和翻看角色记忆、查看课表与任务、认识团队协作、预览配色和查看伙伴关系。练习只打开日程导入说明，不选文件。团队练习里可以试选主笔，结束后恢复原选择，不派单、不收费。试色不用保存。接着会试小窗固定和收起，演习一次 Codex 在等你，最后坐上小沙发。演习时点 Codex 不会打开别的程序。

- 想再看一遍：「更多 → 重看引导」，或在快捷入口里搜「重看引导」。
- 想知道每样东西在哪：「更多 → 小屋导览」。
- 想放进 Notion 的日程：打开「码头手账」，按三步走。小屋不连接 Notion，也不要密钥。
- 想看 Claude 的额度：装了 Claude 桌面版会自动有，点卡片上的「填一次重置时间」就行。没装就点「去填写」，照官方用量页填。
- 想看 Gemini 在反重力版里做什么、还剩多少额度：打开「更多 → Gemini 状态与额度」，两个开关默认都关着。

以后在「更多 → 语言 / Language · Setup」里改，小窗用右键菜单。Muse 月预算（默认 £3）和本地模型也在那里。大窗顶上的「切换语言」可以直接换语言。

### 你的城市

天际线、时间、天气和节日都跟着所选城市走，换了马上生效。第一次打开时，按 Windows 里设的时区和地区先选好一个，不定位，也不联网。

![八座城市的像素天际线](docs/media/cities.png)

共 17 座：伦敦、曼彻斯特、巴黎、柏林、马德里、北京、上海、广州、香港、台北、新加坡、东京、首尔、悉尼、纽约、多伦多、旧金山。住在别处就选「我的城市」：用电脑的时间，没有天气。

### 语言

界面支持简体中文、English、日本語、한국어、Español、Français 和 Deutsch。团队成果用所选语言写，验收能看懂七种语言写的字数要求，报告也用界面语言。剧情、对白、伙伴写的便条和记忆也跟着界面语言换，你自己写的字不动。

- 新增界面的少量操作提示和动态消息，在缺少对应译文时会使用英文。
- 装了可选的 4B 本地模型，伙伴会用你的语言回答。英文界面里，模型还会给伙伴之间的聚会换说法。另外五种语言小模型写得不够好，聚会用写好的台词，你打招呼、报喜、说累了或难过时也用写好的话回。

日、韩、西、法、德五种译文还没有母语者校对，欢迎指正。每种语言两个文件，例如 lang_ja.py 是界面，tale_ja.py 是剧情和对白。

### 升级

先备份存档，再关闭小屋。回到旧版时请使用备份副本，旧程序再次保存可能丢失房间、礼物和好感度等新记录。

| 现在用的 | 怎么升 |
| --- | --- |
| Beta 0.1.0、0.1.1、0.2.0 安装版 | 运行新安装包。第一次打开时会把旧存档和模型复制过来，旧文件夹不动。 |
| Beta 0.3.0 到 0.5.2、Alpha 0.1.0、0.1.1 | 运行新安装包，直接用同一份存档。 |
| 便携版 | 把新压缩包解压到原来的文件夹。压缩包里没有存档，不会盖掉你的记录。 |
| 便携版换安装版 | 第一次打开前，把 .json 文件和 life_logs、team_private、engine 三个文件夹复制到 `%LOCALAPPDATA%\AI-Cottage\profile`。 |

如果 Alpha 和 Beta 都用过，会用 Alpha 那份存档，Beta 的仍留在 `%LOCALAPPDATA%\AI Cottage Data`。

## 可选的本地模型

没有模型也能用内置对白。想让他们自由聊天，需要 NVIDIA 显卡，自备 [llama.cpp](https://github.com/ggml-org/llama.cpp/releases) 的 CUDA 版，把 llama-completion.exe 和配套 DLL 放进存档文件夹的 `engine\cuda`。它必须支持 `--binary-file` 和 `--grammar-file`。设置窗口的「本地对白」页能打开这个文件夹、检测显卡，还能下载或导入模型。

| 文件名 | 识别的字节数 |
| --- | ---: |
| qwen3-1.7b.gguf | 1834426016（Q8_0）或旧版 1359279776 |
| qwen3-4b.gguf | 2497280256（Q4_K_M）或旧版 2497280480 |

下载或导入时会核对大小和 SHA-256。手动放入的文件只检查大小，请自己确认来源。

## 隐私和费用

存档在 `%LOCALAPPDATA%\AI-Cottage\profile`，备份在它旁边的 `backups`。团队任务会把你选的内容发给你选的服务，可能消耗额度或产生费用。Muse 预算只管小屋自己发出的请求。连接账号前请看[隐私说明](PRIVACY.md)和[安全说明](SECURITY.md)。

## 开发

运行 `python -m tests`，测试只用临时文件夹和模拟回复。更多见[详细说明](说明.md)、[参与开发](CONTRIBUTING.md)和[更新记录](CHANGELOG.md)。

这是独立项目，不是各家的官方产品。模型、CUDA 工具、PDF 组件和账号需另外准备，各有自己的条款。
