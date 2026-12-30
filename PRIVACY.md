# Privacy · 隐私说明

Everything optional starts off. Weather, usage reading and approval alerts run only after you tick them. Upgrading from an older beta asks again. If weather was on there, its box is already ticked for you to review.

可选功能默认全部关闭。天气、用量读取和审批提醒，勾选后才会运行。从旧 Beta 升级时会重新询问。如果原来开着天气，那一项会先勾上，请自己确认。

| Feature · 功能 | What it reads or keeps · 读取或保存什么 | When data leaves this PC · 何时离开电脑 |
| --- | --- | --- |
| Life and study · 生活与学习 | Settings, chats, memories, plans, notes, calendar, books, backups, error log. 设置、聊天、记忆、约定、便条、日程、书架、备份、错误日志。 | Never by itself. 不会自动离开。 |
| City and language · 城市和语言 | The Windows time zone, region and display language, read once to suggest a city and a language. 读一次 Windows 的时区、地区和显示语言，用来先选好城市和语言。 | Never. 不会。 |
| Weather · 天气 | Fixed coordinates of the chosen city, weather cache. 所选城市的固定坐标和天气缓存。 | Requests to Open-Meteo once enabled. 开启后请求 Open-Meteo。 |
| Usage · 本机用量 | Local Claude, Codex and Muse logs and process state. Reading logs can touch conversation text. The usage history may contain file paths. The Claude desktop app's own usage file, `plan-usage-history.json`, is read for its percentages and never changed. Claude quota numbers you type in are kept in `limits.json`. 本机的 Claude、Codex、Muse 日志和进程状态。读日志时可能接触正文，用量历史可能含文件路径。还会读 Claude 桌面版自己的用量文件 `plan-usage-history.json`，只取百分比，不改动。你填的 Claude 额度存在 `limits.json`。 | Never by the cottage. 小屋不会发出。 |
| Gemini activity · Gemini 动作 | A separate switch, off by default. Adds one official hook to Antigravity's `hooks.json` and a small script in `.gemini/ai-cottage-app`. Each step writes the kind of action and the time, never chats, file names, commands or project names. Records older than a day are cleared. Turning it off removes the hook and the script. 单独的开关，默认关闭。在反重力版的 `hooks.json` 里加一项官方钩子，在 `.gemini/ai-cottage-app` 放一个小脚本。每一步只写动作种类和时间，不记对话、文件名、命令和项目名。超过一天的记录会清掉，关掉开关就拆除。 | Never. 不会。 |
| Gemini quota · Gemini 额度 | A separate switch, off by default. Runs Google's own command-line tool, `agy`, to ask whether you are signed in and how much quota is left. No prompts are sent and sign-in details are never read. 单独的开关，默认关闭。运行 Google 官方命令行工具 `agy`，只问有没有登录、还剩多少额度。不发提示词，不读登录凭据。 | `agy` contacts Google with its own sign-in while this is on. 开启后，`agy` 会用它自己的登录联系 Google。 |
| Approval alerts · 审批提醒 | Controls of supported desktop windows. It cannot click. 受支持窗口的界面控件，不能点击。 | Never. 不会。 |
| Local model · 本地模型 | Memories and calendar context. The prompt and output rules sit in a private temporary folder while the model runs, never on the command line. A crash or power cut can leave them behind. 记忆和日程作为背景。运行时，提示词和输出规则放在私有的临时文件夹里，用完就删，不出现在命令行。断电或强行结束时可能残留。 | Only a model download you confirm, from Hugging Face. 仅在你确认下载模型时访问 Hugging Face。 |
| PDF and Notion · 资料 | PDFs are read on this PC in a separate process. Notion opens only the page you name. PDF 在本机独立进程中读取，Notion 只读你指定的页面。 | Notion preview goes online. 预览 Notion 会联网。 |
| Team tasks · 团队任务 | Task, chosen excerpts, replies, checks, revisions, usage. 任务、所选摘录、回复、验收、返工和用量。 | Sent to the services you confirm, and passed between them. May cost money. 发给你确认的服务，并在它们之间转交，可能产生费用。 |

The monitor close-up draws fictional documents, code and icons from the current activity category. It never captures another window or keeps a visual history. When activity is selected in the introduction, it checks for client folders. Actual record reading is a separate step after confirmation.

工作台特写只按动作类别生成虚构的文档、代码和图标，不抓取其他窗口，不保存画面历史。首次引导勾选用量时只检查客户端目录是否存在，确认后才读取记录。

## Where files are · 文件位置

- Installed and source copies share `%LOCALAPPDATA%\AI-Cottage\profile`, with backups in `backups` beside it. 安装版和源码共用这个目录，备份在旁边的 `backups`。
- A portable copy keeps saves in its own folder and backups in `AI Cottage 备份` beside that folder. 便携版的存档在程序文件夹里，备份在旁边的 `AI Cottage 备份`。
- On first launch, saves from an older beta are copied, not moved. Delete the old copy yourself if you no longer need it. 第一次打开时，旧 Beta 的存档是复制过来的，不需要时请自己删除旧的。

Quiz cards and review progress are encrypted and included in new backups. 抽问卡和复习进度以加密形式进入新备份。

Keys, team records and books are encrypted for your Windows account with DPAPI. Other saves, the calendar, diaries and backup ZIPs are plain text. New backups contain only known save files. They leave out keys, the current team handoff, usage history and caches. Backups made by older versions may still hold an encrypted handoff, and beta backups may also hold usage history. You can remove old handoffs from the backups folder in the backup window. This cannot be undone.

密钥、团队记录和书架用 Windows 账户的 DPAPI 加密。其他存档、日程、日记和备份压缩包是明文。新备份只收已知的存档文件，不含密钥、当前任务交接、用量历史和缓存。旧版备份里可能还有加密的任务交接，Beta 的旧备份还可能有用量历史。可以在「存档备份」里清理当前备份文件夹中的旧交接，清理后不能恢复。

Command-line tools, PDF reading, approval detection and the local model each get only the environment variables they need. Online services can see your IP address. Deleting local files does not delete records kept by a service. Do not share save folders, backups or raw logs.

命令行工具、PDF、审批检测和本地模型只拿到各自需要的环境变量。联网服务能看到你的 IP。删除本地文件不会删除服务商的记录。请勿分享存档文件夹、备份或原始日志。

## Avatar, quick find and app switching · 主人、快捷入口和应用切换

Room notes, friendships and gifts are local save data. Treat your profile and backups as private, including seat.json and lounge conversations. Quick find filters a list of commands on this PC and does not save your search terms.

房间便签、好感度和礼物保存在本机。存档和备份含私人内容，包括 seat.json 和客厅对话。快捷入口在本机筛选功能列表，不保存搜索词。

Clicking a waiting resident or choosing to switch apps uses local process names, identifiers and window handles to locate the target. Where supported it can open a known application using its Start menu entry. It cannot answer an approval prompt. Activity monitoring and approval alerts remain separate opt-ins.

点等待中的伙伴或主动选择切换应用时，小屋会用本机进程名、编号和窗口句柄定位目标，必要时尝试通过已知的开始菜单入口打开应用。小屋不会代点审批。活动监测和审批提醒仍需分别开启。
