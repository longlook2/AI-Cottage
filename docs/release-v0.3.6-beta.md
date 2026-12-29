# AI Cottage v0.3.6 Beta

See at a glance whether Claude and Codex are busy, waiting for you or free, and how much quota is left. Four pixel residents live in this small Windows program and keep you company. [中文](#中文)

## New in 0.3.6

- A six-page introduction on first launch, then a five-step tour with Muse in the real window. Skip either, or see them again from More → Replay intro.
- Type in your Claude quota from the official usage page. No command needed.
- Usage reading and approval alerts apply at once, without a restart.
- All seven languages cover every window.
- About a quarter less memory with the window open, and a quicker start.
- The London view is now simply called London. Old saves are moved over.

Coming later: a room of your own, friendship levels, gifts, and sleeping, eating and bathing.

## What is in it

- The cottage works offline with built-in stories. No account is needed.
- A full view, a mini window and a floating bar. Rearrange the room, use focus sessions, notes and practice cards.
- Optional: live weather, local usage figures and approval alerts. All three are off until you turn them on.
- Optional: free conversation with a local Qwen3 model on an NVIDIA card. You supply llama.cpp yourself.
- Optional: team tasks. Off by default, and each job needs your confirmation. They can use quota or cost money.
- Every window in Chinese, English, Japanese, Korean, Spanish, French and German.

## Download

| File | For |
| --- | --- |
| AI-Cottage-v0.3.6-beta-setup.exe | Most people. Installs for the current user and includes Python. |
| AI-Cottage-v0.3.6-beta-win-x64.zip | Portable. Extract it and open Start.cmd. |
| AI-Cottage-v0.3.6-beta-source.zip | Source code. Needs 64-bit Python 3.14 with Tcl/Tk. |
| SHA256SUMS.txt | Checksums for the three files. |

Needs Windows 10 or 11 x64. The installer is **not code-signed**, so Windows may say "Windows protected your PC". Check the file first. If the value matches SHA256SUMS.txt, choose More info, then Run anyway. If not, delete the file. Do not turn protection off:

```powershell
Get-FileHash .\AI-Cottage-v0.3.6-beta-setup.exe
```

Upgrading from an older Alpha or Beta: close the cottage, then run the new setup. Saves from an installed copy are kept. Earlier 0.3 versions stay installed until you remove them in Windows Settings. The README covers portable copies.

## Known limits

- Stories, dialogue, the residents' notes and the detailed result check report are in Chinese.
- No native speaker has reviewed the Japanese, Korean, Spanish, French or German text.
- Codex figures can lag. Claude figures are estimates based on the numbers you type in.
- Outside the 17 cities there is no weather, and the skyline is a generic one.
- Team tasks were tested with simulated replies, not with paid requests.

MIT license. This is an independent project, not an official product of any AI provider. Read PRIVACY.md before connecting an account.

---

## 中文

不用切窗口，就能看到 Claude 和 Codex 在忙、在等你，还是空着，额度还剩多少。屋里还住着四个像素小人，陪你干活。

### 0.3.6 新增

- 第一次打开有六页介绍，进屋后 Muse 带着走五步。都能跳过，也能从「更多 → 重看引导」再看。
- 可以照官方用量页自己填 Claude 额度，不用再敲命令。
- 用量读取和审批提醒改完马上生效，不用重开。
- 七种语言都覆盖所有窗口。
- 开着窗口时少占约四分之一内存，打开也更快。
- 伦敦的窗景就叫伦敦，旧存档会自动换过来。

后面会加：你自己的房间、好感度、互送礼物，还有睡觉、吃饭、洗澡。

### 有什么

- 不联网也能玩，自带剧情，不需要账号。
- 有大窗、小窗和悬浮条。可以布置房间，也有陪读、便条和抽问卡。
- 可选：实时天气、本机用量、审批提醒。三项默认关闭。
- 可选：用本机 Qwen3 自由聊天，需要 NVIDIA 显卡，llama.cpp 要自备。
- 可选：给团队派任务。默认关闭，每单都要你确认，可能消耗额度或产生费用。
- 中、英、日、韩、西、法、德七种语言，都覆盖所有窗口。

### 下载哪个

| 文件 | 适合谁 |
| --- | --- |
| AI-Cottage-v0.3.6-beta-setup.exe | 大多数人。装到当前用户，自带 Python。 |
| AI-Cottage-v0.3.6-beta-win-x64.zip | 便携版，解压后打开 Start.cmd。 |
| AI-Cottage-v0.3.6-beta-source.zip | 源码，需要 64 位 Python 3.14（带 Tcl/Tk）。 |
| SHA256SUMS.txt | 上面三个文件的校验值。 |

需要 Windows 10 或 11 x64。安装包**没有数字签名**，Windows 可能显示「Windows 已保护你的电脑」。先用上面的 `Get-FileHash` 命令核对，和 SHA256SUMS.txt 一样就点「更多信息」，再点「仍要运行」。不一样就删掉。不要关闭系统保护。

从旧 Alpha 或 Beta 升级：先关闭小屋，再运行新安装包，安装版的存档会保留。之前的 0.3 版本不会自动删除，要在系统的「已安装的应用」里卸载。便携版的升级方法见 README.zh-CN.md。

### 已知限制

- 剧情、对白、伙伴写的便条和验收报告的明细是中文。
- 日、韩、西、法、德五种译文还没有母语者校对。
- Codex 数据可能延迟，Claude 按你填的数字往后估算。
- 17 座城市以外没有天气，窗景是通用的。
- 团队任务只用模拟回复测过，没有用真实付费请求测过。

MIT 许可。这是独立项目，不是各家的官方产品。连接账号前请看 PRIVACY.md。
