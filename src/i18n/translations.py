"""Display-only translations. Internal state keys and stored content stay unchanged."""
import importlib
import re
import tkinter as tk
from functools import cached_property, lru_cache

from src.i18n import windows_en
from src.i18n import home_words
from src.life import story

EN = {}
for row in """
小窗|Mini;更多|More;河湾生活|Life;团队|Team;码头手账|Planner;小屋对话|Chat;今天|Today;30 天|30 days;会话|Sessions;明细|Details
Claude 书房|Claude;Codex 书房|Codex;河湾客厅|Lounge;秘书室|Office;辅助间|Annex;观星手记|Star log;当前状态|Status;最近动态|Latest;今日估费|Today;本月|Month;今日回复|Replies;今日待确认|Requests
在休息|Resting;在工作|Working;睡着了|Asleep;未打开|Offline;未运行|Offline;空闲|Idle;等你回复|Waiting;等你确认|Approval;工作中|Busy;桌面端未运行|App offline;任务记录暂不可用|No activity yet;没花钱|£0;小屋里|Activity;上次聚会|Last event;还没聚过|No events yet;共同记忆|Memories;待赴约|Plans
今日用量|Today;近 7 天|7 days;5 小时|5 hr;每周|Week;剩余|left;还没有额度数据|No quota data yet;在 Codex 里跑一次任务后会出现|Run a Codex task first;这台电脑上没有找到 Codex|Codex not detected;还没有用量|No usage;今天还没有用过|No usage today;最近 30 天没有记录|No records in 30 days;大窗置顶|Always on top;提示音|Sound
奇遇图鉴|Discoveries;来个随机事件|Random event;小屋生活日志|Life log;小屋里的东西|Explore;小屋导览|Guide;便条板 · 给小人留言|Leave a note;便条板|Notes;坐进客厅|Join in;陪读|Focus;成果书架|Books;考前抽问|Quiz;共同作品|Projects;连载剧场|Theater;小屋周报|Weekly;存档备份|Backup
冲咖啡|Brew coffee;喝咖啡|Coffee;陪猫玩|Pet the cat;浇花|Water plants;喂鱼|Feed fish;伸懒腰|Stretch;听唱片|Play a record;翻书|Browse books;看日程|Planner;看河景|River view;观星|Stargaze;写便签|Write a note;歇一会儿|Rest;看便条|Read notes;陪你坐坐|Join you;看书|Read;Claude 和 Codex 碰杯|Coffee with Claude & Codex
预览|Preview;跟随实际状态|Follow app activity;写文件|Write files;翻资料|Read files;运行命令|Run command;上网查资料|Web search;思考|Think;去沙发休息|Relax;去睡觉|Sleep;带两个帮手|Two helpers;前台使用|In use;去露台观星|Stargaze;处理任务|Working;撰写回复|Replying;整理便笺|Sort notes
聊天|Chat;奇遇|Finds;手账|Plan;生活|Life;大窗|Full;展开小窗|Expand;收成悬浮条|Collapse;打开大窗|Full view;固定展开，不自动收回|Keep expanded;悬浮条也显示聚会台词|Show dialogue in bar;不透明|Opaque;悬浮条透明度|Bar opacity;最小化|Minimize;关闭小屋|Quit
天气已关闭|Weather off;天气暂不可用|Weather unavailable;天气更新中|Updating weather;尚未导入日程|No schedule imported;快照内暂无后续安排|No upcoming events;查看课表与任务   ›|Tasks and calendar   ›;更新天气|Refresh;关闭天气|Disable;开启天气|Enable;学习任务|Tasks;课程日程|Calendar;待核对|Review;隐藏标题|Hide titles;显示标题|Show titles;本周总览 ↗|Overview ↗;打开日历 ↗|Calendar ↗;上一页|Prev;下一页|Next;打开|Open;快照内没有这类安排。|No entries in this section.
团队协作|Team;○  协作已关闭|○  Off;●  本次已开启|●  Active;新任务|New task;资料与检索|Sources;协作记录|History;接口设置|Accounts;普通任务|Task;辩论夜|Debate;协作模式|Mode;智能省额度|Save quota;标准|Standard;选择主笔|Lead;自动|Auto;按需参与|If needed;强制参与|Required;关闭|Off;开启本次协作|Review task;流程与回复|Steps;用量与费用|Usage;成果验收|Checks;分工与汇报|Coordinator;协作与复核|Reviewer;主笔|Writer;本单休息|Not involved;自动优先 Claude，按当前额度调整。|Prefer Claude, subject to quota.;已手选主笔，本单不自动切换。|Manual lead for this task.;正方|Pro;反方|Con;总结|Summary;四人协作|All four
检查接口|Check;打开登录|Sign in;申请密钥|Get key;保存|Save;移除|Remove;待检查|Unchecked;未配置 API 密钥|No key;复制全部|Copy all;复制本次汇报|Copy report;打开书架|Books;上一步|Back;确认续接|Resume;停止派单|Stop;复制修订要求|Copy fixes;仅选资料|Selection
聚会设置|Settings;等待故事开始|Waiting for a story;上一段|Prev;下一段|Next;看现场|Live;生活日志|Log;角色记忆|Memory;返回对话|Back;自动聚会|Meetups;离线客串|Guests;对白模型|Chat model;最小化后|Minimized;改动立刻生效|Changes apply now;热闹|Often;日常|Normal;偶尔|Rare;开|On;关|Off;智能|Auto;节能|Eco;轻量|Light;暂停|Pause;现场|Live;闲聊|Chat;串门|Visit;打游戏|Game;看电影|Movie;拍合照|Photo;都行|Any;小屋约定|Plans;现在去|Start;取消|Cancel;清空本页|Clear
贴上去|Post;大家|All;写给|To;撕掉|Tear;换装|Style;好了|Done;起身|Leave;发型|Hair;发色|Color;上衣|Top;配饰|Extra;短发|Short;长发|Long;丸子头|Bun;卷发|Curls;无|None;眼镜|Glasses;围巾|Scarf;帽子|Hat;发言|Send;拼图|Puzzle;薄荷|Mint;相册|Photos;放一本书|Add book;搜全文|Search;复制|Copy;正文|Text;导出 .md|Export;改名|Rename;删除|Delete;拿去抽问|Quiz;存进书架|Save;提前结束|End early;选多久|Duration;看什么|Subject;这次看|Study;本周|Week;本月|Month;看答案（空格）|Reveal (Space);先到这里|Finish;立即备份|Back up;打开文件夹|Folder;保存并应用|Apply;撤销|Undo;恢复默认|Reset;伙伴关系|Bonds;布置小屋|Decorate;活动|Events;返回|Back;关窗|Close
""".strip().splitlines():
    EN.update(pair.split("|", 1) for pair in row.split(";"))


# 整句提示。一行一条。
for row in """
自动优先 Claude，按当前额度调整。|Prefer Claude, subject to quota.
Codex 低于 10%，本单跳过普通复核。|Codex is below 10%. Review is skipped.
普通任务跳过咨询，选四人请点强制参与。|Simple task, no consult. Pick Required for all four.
只用公开关键词搜索，不带任务和附件。|Searches public keywords only, no task or files.
一步最多写约 800 字，长文请分段来。|One step writes about 800 characters. Split long texts.
任务超过 2400 字，请缩短。|Over 2,400 characters. Please shorten.
写一个说法，正方支持，反方反对。写「A 还是 B」，正方主张 A，反方主张 B。|Write a claim to argue for and against, or "A or B" to give each side one option.
Claude 看书出题，Codex 逐题追问。最多 8 题，收到就进卡片盒。|Claude writes up to 8 questions, Codex adds follow-ups. They land in your quiz box.
不发送给 Google，最省额度。|Nothing sent to Google. Least quota.
仅复杂任务由 Muse 按需咨询。|Muse consults on complex tasks only.
由 Muse 决定，最多咨询一次。|Muse decides. One consult at most.
必问一次，失败暂停，不自动重试。|Asked once. Pauses on failure.
Claude 查文献，Gemini 汇报，Muse 记录|Claude searches, Gemini reports, Muse records
开场后补一次证据，可能产生 Google 费用。|Adds evidence once. Google may charge.
书架还空着。|No books yet.
选了资料就优先用资料。|Selected sources take priority.
协作完成或遇到错误后自动关闭，不会自行重试。|Team mode turns off after each task or error. It never retries by itself.
密钥只在本机加密保存，请勿粘贴到任务里。检查接口不会发起推理。|Keys are encrypted on this PC. Never paste them into a task. Checking does not call a model.
Muse 上次没写完就到了长度上限，已暂停。点「确认续接」会重做这一步，再花一次钱。|Muse hit the length limit and paused. Resume repeats this step and costs again.
正在检查登录与密钥，尚未发送任务…|Checking sign-in and keys. Nothing sent yet…
正在检查登录状态…|Checking sign-in…
检查结束，未向模型派单。|Check finished. No model was called.
正在打开登录入口…|Opening sign-in…
请自行在官方窗口完成登录，再点「检查接口」。|Finish signing in in the official window, then choose Check.
辩论结束，Muse 已总结。|Debate finished. Muse has summed up.
题出好了，点「去抽问」就能练。|Questions are ready. Choose Quiz to practice.
Gemini 已汇报，Muse 已记录。|Gemini has reported and Muse has recorded it.
Muse 已汇报。本次协作已关闭。|Muse has reported. Team mode is off again.
抽问卡保存失败，题目仍在协作记录里。|Quiz cards were not saved. The questions are still in History.
书架保存失败，这一单仍在协作记录里。|Not saved to Books. The task is still in History.
未授权使用付费额度，未派单。可以等 5 小时额度重置后再开启。|Paid credits not approved, nothing sent. You can wait for the 5-hour reset.
无法读取上次交接。请检查 Windows 账户，或在记录页清除。|Cannot read the last handover. Check the Windows account, or delete it in History.
无法保存加密交接，未发送任务。|Cannot save the encrypted handover. Nothing was sent.
加密保存失败，已停止。请在关闭前复制当前结果。|Encrypted save failed, stopped. Copy the current result before closing.
Codex 5 小时额度已用完，已暂停。点「确认续接」选择付费额度，或等重置。|Codex 5-hour quota is used up, paused. Resume to choose paid credits, or wait for the reset.
已停止。已发送的请求可能仍会计费。|Stopped. Requests already sent may still be charged.
已停止读取，未添加本次资料。|Stopped reading. This source was not added.
操作未完成，请检查接口和网络。|Not finished. Check the service and network.
用量保存失败，已停止。|Usage could not be saved, stopped.
这一步没做成，已停下，后面的步骤不会再派。|This step failed. Later steps will not be sent.
已停止|Stopped
已复制。|Copied.
记录已删除。|Record deleted.
删除失败，请检查文件权限。|Not deleted. Check file permissions.
已读取，尚未发给模型。请检查下方预览。|Read, not sent to any model. Check the preview below.
正在本机提取 PDF…|Reading the PDF on this PC…
正在只读访问选定的 Notion 资料…|Reading the selected Notion source…
请填写 1 到 240 字的公开检索词。|Enter 1 to 240 characters of public keywords.
写入失败，请检查本机目录权限。|Write failed. Check folder permissions.
团队正在忙，等这一单结束再来。|The team is busy. Try again after this task.
先挑一本书，或者在「资料与检索」里选一份资料。|Pick a book first, or choose a file in Sources.
全文接收人未参与写作或复核，请重新选择资料范围。|The full-text recipient has no step in this task. Choose the source scope again.
正在读取额度，请稍后。|Reading quota. Please wait.
Codex 周额度已用完，请重置后交接。|Codex weekly quota is used up. Continue after the reset.
Codex 额度已用完，请重置后交接。|Codex quota is used up. Continue after the reset.
Claude 剩余额度估计为零，已暂停。请核对额度或等重置。|Claude quota is estimated at zero, paused. Check it or wait for the reset.
双方偏低，请确认是否继续|both low, confirm to go on
调用 Codex 需确认付费|Codex needs paid approval
请输入 1 到 2400 字的任务。|Enter a task of 1 to 2,400 characters.
文献检索需要公开关键词和 Gemini 汇报授权。|Literature search needs public keywords and permission for Gemini to report.
资料过长，请缩小范围或改用智能摘录。|Sources are too long. Narrow them or use smart excerpts.
回复为空、过长或顺序异常，未继续派单。|The reply was empty, too long or out of order. Stopped here.
汇报缺少来源或出现检索以外的链接，已暂停。请对照 Claude 的检索记录。|The report lacks sources or has links outside the search, paused. Compare it with Claude's search notes.
没认出一道完整的题，已暂停。续接会重新出题并计费。|No complete question found, paused. Resume writes new ones and costs again.
Windows 无法保护或解锁记录，请检查当前账户。|Windows cannot lock or unlock the record. Check the current account.
本地记录异常，请检查。|The local record is damaged. Please check it.
请填写完整的 API 密钥，不含空格或换行。|Enter the full API key without spaces or line breaks.
已停止，未继续派单。|Stopped. Nothing further was sent.
一键返工|Fix
返工|Revision
验收返工|Revision
复制返工稿|Copy revision
确认 Claude 返工|Confirm revision by Claude
本机验收免费|Local check is free
返工需确认|fixing needs your OK
原稿|Original
修改前|Before
采用稿|Adopted
曼彻斯特|Manchester
北京|Beijing
上海|Shanghai
香港|Hong Kong
新加坡|Singapore
东京|Tokyo
巴黎|Paris
柏林|Berlin
马德里|Madrid
广州|Guangzhou
台北|Taipei
首尔|Seoul
悉尼|Sydney
纽约|New York
多伦多|Toronto
旧金山|San Francisco
我的城市|My city
可以先试试|Things to try
用量读取未开启|Usage reading is off
去设置打开 →|Turn on in Setup →
这里没有天气|No weather here
点小沙发，坐进客厅聊天|Click the small sofa to join in
点这张小沙发，坐进客厅。可以和大家说话，也能叫他们一起喝咖啡、拼图。|Click this small sofa to sit in the lounge. You can talk with everyone, or ask them for coffee or a puzzle.
就是这样。真有人等你时，点一下就打开他的程序，要不要批准由你决定。任务栏图标上的数字，是有几个人在等。|That's it. When someone really is waiting, one click opens their app. You decide what to approve there. The number on the taskbar icon is how many are waiting.
就是这样。真有人等你时，点一下就打开他的程序。想用的话，先在「更多 → 语言 / Language · Setup」里打开状态读取和审批提醒。|That's it. When someone really is waiting, one click opens their app. To use this, first turn on activity and approval alerts in More → 语言 / Language · Setup.
你坐下了。在刚打开的窗口里写一句，他们会回你。关掉窗口就是起身。|You're sitting down. Type a line in the window that just opened and they will answer. Close the window to get up.
收好了。点一下这一条就展开，鼠标离开再收回。点「大窗」回来，我接着带你看。|Folded. Click the bar to open it. It folds again when the mouse leaves. Choose Full to come back and I'll carry on.
跳过引导|Skip tour
回大窗|Back to Full
打开导览|Open the Guide
重看引导|Replay intro
填 Claude 额度|Enter Claude quota
照官方用量页填一次就有|Copy it from the usage page
去填写 →|Enter it →
小屋里能玩什么，点这里看看|See what you can do here
下一步|Next
知道了|Got it
点猫，它会醒来|Click the cat to wake it
点拼图，看大家一起拼|Click the puzzle to watch it grow
「河湾生活」里能布置小屋|Decorate the rooms in Life
「小屋对话」里看聊天记录|Read their talks in Chat
点小人，看 TA 在做什么|Click someone to see what's up
小屋时间|Cottage time
最近一次采用的修改（− 删除，+ 新增）|Latest adopted changes (− removed, + added)
为保护额度，派单前请在「更多 → 语言 / Language · Setup」启用本机用量读取。|To protect your quota, turn on activity and usage in More → Language · Setup before starting a task.
最后以平台账单为准。只有 Muse 算进所设月预算。|The provider's bill is what counts. Only Muse uses your monthly budget.
删除本机这份任务、交接和全部用量明细？书架、服务端和月预算账本不变。旧备份可能留有加密副本，可在「存档备份」中另行清理旧交接。|Delete this task, its handover and all usage details from this PC? Books, provider records and the budget ledger stay. Older backups may keep an encrypted copy, which you can clear in the backup window.
无法保存返工状态，未派单。|Could not save the revision status. Nothing was sent.
正在检查 Claude 登录，尚未发送返工请求…|Checking your Claude sign-in. Nothing sent yet…
Claude 尚未就绪，请在接口设置检查登录。未派单。|Claude is not ready. Check the sign-in under Accounts. Nothing was sent.
任务已变化，取消返工。|The task changed, so the revision was cancelled.
已确认，登录检查未完成，未派单。|Confirmed, but the sign-in check did not finish. Nothing was sent.
已进入发送阶段，结果未知，请核对用量后再决定是否重试。|Sending had started and the result is unknown. Check your usage before trying again.
退出时已中止。未派单。|Stopped on exit. Nothing was sent.
退出时已中止。结果未知，已发送请求可能计费。|Stopped on exit. The result is unknown and the request may be charged.
仅已交付且有明确错误的成品可以返工。|Only finished work with clear errors can be revised.
返工格式或行号有误，保留原稿，未重试。|The revision had a bad format or line number. Original kept, not retried.
当前成品无需返工。|This work needs no revision.
没有可采用的修改，保留原稿，未重试。|No usable changes. Original kept, not retried.
返工稿丢失链接或引入检索以外的链接，保留原稿。|The revision lost links or added ones from outside the search. Original kept.
返工稿删去了待核实提示，保留原稿。|The revision removed a note marked for checking. Original kept.
返工稿丢失可核对的出处，保留原稿。|The revision lost a source that could be checked. Original kept.
返工稿改动了已有题面，保留原题和复习进度。|The revision changed existing questions. The originals and your progress are kept.
Claude 检索未返回完整结果，已暂停。|Claude's search was incomplete, paused.
未核对到 Claude 搜索返回的引用链接，已暂停。请检查搜索权限或关键词。|No cited links were found in Claude's search, paused. Check search access or keywords.
缺少官方 API 密钥。|The official API key is missing.
回复超出容量，已停止。|The reply was too large, stopped.
缺少费用预留。|No budget was reserved.
回复超过 2400 字，已停止转发。|The reply is over 2,400 characters. It was not passed on.
Muse 账本写入失败，已暂停。|Muse's ledger could not be written, paused.
Muse 账本异常，已暂停。|Muse's ledger is damaged, paused.
Muse 剩余预算不足以预留本次费用，已暂停。|Muse's remaining budget cannot cover this step, paused.
PDF 超过 64 MB，请先拆分。|The PDF is over 64 MB. Split it first.
页码请填 3 或 3-12，留空表示全部。|Enter pages as 3 or 3-12. Leave blank for all.
请检查页码范围。|Check the page range.
PDF 处理超时，请减少页数。|The PDF took too long. Use fewer pages.
PDF 读取失败，请检查文件或减少页数。|Cannot read the PDF. Check the file or use fewer pages.
没有可用文字 请检查 OCR 设置。|No text found. Check the OCR setting.
资料过大，请缩小范围。|The source is too large. Narrow it.
请粘贴 Notion 页面或数据库的链接或 ID。|Paste a Notion page or database link or ID.
请在接口设置中保存 Notion 只读连接密钥。|Save a read-only Notion key in Accounts first.
Notion 内容层级过多，请选择更小的页面。|This Notion page is nested too deeply. Pick a smaller one.
数据库含多个数据源或没有可读源，请选「数据源」并填指定源 ID。|This database has several sources or none readable. Pick Data source and enter its ID.
未找到可读文字，请检查类型和授权。|No readable text. Check the type and access.
内容超过 50 万字，请缩小资料范围。|Over 500,000 characters. Narrow the source.
只在本单读取。PDF 留空读全部，最多 80 页。Notion 请先在接口设置保存只读密钥。|For this task only. Blank reads all pages, up to 80. Notion needs a read-only key in Accounts.
仅确认派单后联网。Claude 搜索公开文献，Gemini 汇报，Muse 记录。请勿填私人信息。|Goes online only after you confirm. Claude searches public papers. Keep private details out.
先填任务，再选资料。这里会展示按任务关键词筛选的原文和出处。|Write the task, then pick sources. Matching excerpts and their origins appear here.
全文仅给指定人，最多 5 万字。任务修改后会重新选段。关闭窗口清空未提交资料。|Full text goes to one person, 50,000 characters max. Closing this window clears unsent sources.
检查仅确认本地状态，API 权限以实际调用为准。|Checks local status only. API access shows on first use.
授权过程在官方登录窗口完成|Sign in happens in the official window
通过官方接口协作，独立于桌面聊天。Muse 必需，Gemini 可选。小屋不会自动绑定或购买套餐。|Uses official APIs, separate from desktop chats. Muse is required, Gemini optional. Nothing is bought.
还没有团队记录。|No team history yet.
检查失败，请重新配置|Check failed. Set it up again
需要登录 Claude Code|Sign in to Claude Code
请使用 Claude 订阅登录|Sign in with a Claude plan
需要使用 ChatGPT 登录|Sign in with ChatGPT
登录检查失败|Sign-in check failed
请暂停并交接，重置后继续|Pause and hand over until the reset
每周额度已用完|Weekly quota used up
请暂停并交接|pause and hand over
Muse 写好了这周的小屋周报|Muse finished this week's report
Muse 写好了上周的小屋周报|Muse finished last week's report
今天的存档没备份成功，点开看原因|Today's backup failed. See why
一幅拼图拼完了，点开看看|A puzzle is finished. Take a look
有新书上架，点开看看|New book on the shelf. Take a look
今晚有新一集|New episode tonight
最后一分钟|last minute
Muse 贴了今天的早报|Muse posted today's briefing
查看小屋生活日志|Open the life log
他们正在聚会，稍后再碰杯吧|They are at a meetup. Try again later
陪读中，到点了再碰杯|Focus session on. Try again when it ends
两杯咖啡，沙发上见！|Two coffees, see you on the sofa!
咖啡机有人用，稍等一会儿|The coffee machine is busy. One moment
等 Claude 和 Codex 都空闲时再碰杯|Try again when Claude and Codex are both idle
陪读中，到点了再一起玩|Focus session on. Play when it ends
这个位置有人了，换个活动吧|That spot is taken. Try something else
正在忙，空闲后再来吧|Busy now. Try again later
正在工作，空闲后再来吧|Working now. Try again later
请在原窗口确认或拒绝|Approve or decline in the original window
这是预览，稍后回到实际状态|Preview. Returns to the real status shortly
快上课了，先核对一下课表。|Class soon. Check the timetable.
上课时间，小屋放轻动作，陪你看书。|Class time. The cottage stays quiet.
今天有学习安排，看看书和便签。|Study day. Check your books and notes.
窗外有些冷或在下雨，来杯热咖啡吧。|Cold or rainy out. Time for hot coffee.
天气暖和，给绿植浇点水。|Warm today. Water the plants.
夜深了，去窗边看看河上的灯。|It is late. Watch the lights on the river.
课间留点空，喝杯咖啡，陪猫玩一会儿。|Take a break, have a coffee, play with the cat.
天气每 15 分钟更新|Weather updates every 15 minutes
获取失败，5 分钟后重试|Update failed, retrying in 5 minutes
房间里的家具和墙上的东西都能点，右键小人有更多。工作和待确认优先。|Click the furniture and wall items. Right-click a resident for more. Work comes first.
打开小屋对话   ›|Open chat   ›
选好人，点活动就开始。三人及以上还可以预约。|Pick people, then an activity. Three or more can also plan ahead.
再点一位伙伴，或选「四人一起」。|Pick one more, or choose All four.
也可以先约好，约十分钟后再聚。|Or plan it for about ten minutes from now.
选好搭档和活动，就能看到他们的对话。|Pick who and what, and their chat appears here.
空闲时也会随机开始。|Chats also start by themselves.
要不要叫上大家？|Invite everyone?
聚会进行中，真实工作和待确认随时优先。|Meetup on. Real work and approvals come first.
按需生成，聊完释放显存。只记小屋对白。|Generated on demand, then GPU memory is freed.
原创台词模式，不运行模型。|Built-in lines. No model runs.
正在本机生成对白，稍等几秒…|Writing dialogue on this PC…
记忆、约定或日志保存失败，请检查磁盘。|Memories, plans or log not saved. Check the disk.
本次未能保存，检查目录权限。|Not saved. Check folder permissions.
今天还没有聚会记录。|No meetups yet today.
聚会结束后，会在这里留下每个人的原话。|Each meetup leaves its conversation here.
新记录标明发起方式，旧记录只显示参与者。|New entries show who started them.
日志保存失败，请检查磁盘。|Log not saved. Check the disk.
记录来自小屋里的对话。|From a chat in the cottage.
这段对话提前结束，未写入角色记忆。|This chat ended early and was not remembered.
上方保留当初的邀请和答复。|The original invitation and reply are kept above.
离线的小人可以来客串，卡片仍显示真实状态。|Offline residents may join. Cards still show the real status.
只邀请在线且空闲的小人。|Invites only residents who are online and idle.
优先用 4B，显存或内存不够时改用 1.7B。|Prefers 4B, and 1.7B when memory is short.
固定用小模型，更省资源，对白会差一些。|Always the small model. Lighter, plainer dialogue.
用 4B，显存或内存不够时仍会改用 1.7B。|Uses 4B, and 1.7B when memory is short.
只用原创台词，不运行模型。|Built-in lines only. No model runs.
自动聚会已关，最小化后也不会自己开始。|Meetups are off, also while minimized.
不会自己开始，约定也要手动赴约。|Nothing starts by itself. Start plans by hand.
本地模型已关，后台使用原创台词。|The local model is off. Uses built-in lines.
条件够才用 4B，每十分钟最多一次，其余用原创台词。|4B at most once per ten minutes, otherwise built-in lines.
用 1.7B，每十分钟最多一次，其余用原创台词。|1.7B at most once per ten minutes, otherwise built-in lines.
聚会和赴约照常，只用原创台词，不加载模型。|Meetups go on with built-in lines. No model loads.
最小化后暂停活动，恢复窗口时优先补约。|Pauses while minimized. Missed plans come first afterwards.
节能避让（电池、全屏、显卡忙）始终有效。|Always gives way on battery, in full screen or when the GPU is busy.
到点自动相聚，忙完再赴约。点「现在去」可提前开场。|They meet on time, or after work. Start begins early.
自动聚会已关。点「现在去」仍可手动赴约。|Meetups are off. Start still works.
等他们说好一起做一件事。|Waiting for them to plan something.
只安排小屋里的活动，不会写入你的日历。|Cottage activities only. Your calendar is not changed.
约定保存失败，请检查磁盘。|Plans not saved. Check the disk.
先等当前活动、提醒或课程结束，约定会保留。|Wait for the current activity or class. The plan is kept.
等一次完整的 AI 聚会，留下第一则回忆。|The first full meetup leaves a memory here.
已固定，点一下恢复自动收回|Pinned. Click to collapse automatically
到点了，点开手动赴约|now, open to start
到点了，等他们有空|now, waiting until they are free
已有待交接任务|Unfinished task
新任务将替换未完成的交接。仍要新建吗？|A new task replaces the unfinished handover. Start anyway?
确认本次协作|Confirm this task
确认使用付费额度|Confirm paid credits
任务中提到了 Gemini|The task mentions Gemini
Muse 费用提醒|Muse budget notice
删除记录|Delete record
选择本单 PDF|Choose a PDF for this task
移除密钥|Remove key
取消这次约定？|Cancel this plan?
保留原来的对话和记忆，取消这一次赴约。|The chat and memories stay. Only this plan is cancelled.
清空这本记忆？|Clear these memories?
保存失败|Not saved
未清空记忆。请检查磁盘。|Memories were not cleared. Check the disk.
记下了，以后不聊这个 · 撤回|Noted, topic dropped · Undo
记下了，这几句不再说 · 撤回|Noted, lines dropped · Undo
没存上，过一会儿再试 · 撤回|Not saved, try later · Undo
缓存是反复读取的上下文，所以合计会很大。Claude 的数已经算上帮手。|Cached tokens are context read again, so totals look large. Claude includes helpers.
这一单还没有用量。每做完一步记一次，以前的旧任务没有记。|No usage for this task yet. Each finished step adds one entry.
数字都是 token，AI 按它计字。输入是读的，输出是写的。|Figures are tokens, how AI counts text. In is what it reads, out is what it writes.
复用是读过的内容再用一遍，便宜很多。新读是头一次读。|Reused means text it has read before, at a much lower price. New means read for the first time.
写着 — 的，是对方没把数字给全。|A dash means the service did not report that figure.
Codex 和 Claude 用的是订阅，从这里看不出一单占了额度的百分之几。|Codex and Claude run on your plans, so a task's share of the quota is not shown here.
Gemini 和 Muse 按量收费，这里按 1 美元 = £0.80 估算。Gemini 有免费额度，实际可能不收钱。|Gemini and Muse charge by usage, estimated here at $1 = £0.80. Gemini has a free tier, so the real cost may be zero.
预留是对方没给用量，先按最多的算，不等于已经扣了。费用不清楚是连最多多少也没法算。|Held means no usage was reported, so the maximum is counted. It may not have been charged. Unclear means even the maximum is unknown.
""".strip().splitlines():
    EN.update([row.split("|", 1)])

for row in """
周|Wk;秘书|Aide;辅助|Nook;河湾小屋|AI Cottage;Codex 权限审批|Codex approval;自动审核已结束|Auto review done;离线|Offline;前台|In use;后台|Background;前台使用中|In use;后台运行|Background;暂无额度|No quota;正在读取用量记录|Reading usage records;暂无额度数据|No quota data yet;暂无记录|None;待处理|Waiting;待命|Ready;在待命|Ready;待核实|Unverified;状态待核实|Unverified;自动审核|Auto review;自动审核中|Auto review;时间未定|No time;待更新|Updating;手账 ›|Plan ›;日程手账|Planner;现在没有会话|No sessions;刚刚|just now;剩余额度|quota left;Codex 周额度用完|Codex weekly quota used up;本次启动暂无记录|Nothing since start;云端状态未知|Cloud state unknown;更新|updated;小屋|Cottage;本地聊天|Local chat;动态|News;约定|Plan;聚会|Meetup;交接|Paused;奇遇|Finds;AI 小屋|AI Cottage;伦敦时间|London time
已连接|Connected;连接中|Connecting;已断开|Disconnected;未登录|Signed out;连接未知|Unknown;心跳过期|No signal;正在处理|Working;正在回复|Replying;等你处理|Needs you;任务完成|Done;回复结束|Replied;任务失败|Failed;任务取消|Cancelled;确认已结束|Approved;在等你确认|Needs approval;在等你回复|Waiting for you;等你回答|Needs an answer
晴|Clear;少云|Mostly clear;多云|Partly cloudy;阴|Overcast;有雾|Fog;有雪|Snow;雷雨|Thunderstorm;毛毛雨|Drizzle;阵雨|Showers;有雨|Rain;天气未知|Unknown weather;缓存|cached;更新中…|Updating…;开课周|Term starts;截止周|Deadline week;假期|Holiday;平时|Term
课程|Class;日程|Event;学习|Study;截止|Due;复习|Review;今天|Today;明天|Tomorrow;后天|In 2 days;昨天|Yest.;未定日期|No date;已隐藏标题|Title hidden;尚未读取日程|Schedule not read;未导入|not imported;快照|snapshot;读取失败|Read failed;进行中|Now;马上开始|starting now;点开看看   ›|Take a look   ›
剧场|Theater;周报|Weekly;导览|Guide;备份|Backup;便条|Note;书架|Books;抽问|Quiz;慢船去火星|Slow Boat to Mars;灯塔守夜人|The Lighthouse Keeper;雪线上的列车|The Snow Line Train;海底邮局|The Undersea Post Office;面包店与怪盗|The Baker and the Thief
已重置，等新数据|Reset, waiting for data;用了才开始计时|Starts on first use;已经用完|Used up;够用到重置|On pace;最近 30 天明细|Last 30 days;日期|Date;新输入|New input;输出|Output;合计|Total;回复次数|Replies;最近动态|Latest
小屋对话与聚会|Chat and meetups;按次开启|per task;布置小屋与伙伴关系|Decorate and bonds;奇遇图鉴与频率|Discoveries and frequency;天气与日程|weather and calendar;等你确认|Approval
沙发闲聊|Sofa chat;双人游戏|Two-player game;沙发电影|Movie night;一起喝咖啡|Coffee together;一起拼图|Puzzle together;一起写卡片|Writing cards;三人游戏|Game for three;三人闲聊|Chat for three;三人电影夜|Movie for three;三人合照|Photo for three;四人游戏|Game for four;四人闲聊|Chat for four;四人电影夜|Movie for four;全家福|Group photo;赴约|Plan kept
谁来|Who;做什么|What;随机|Random;四人一起|All four;结束这段|End chat;约看电影|Plan movie;约打游戏|Plan game;回看|Replay;提前散场|ended early;正在构思|writing;原创台词|Built-in lines;小屋原创台词|Built-in lines;本机生成|written on this PC;不喜欢这段|Dislike;首映|premiere;模型|Model;今天还没有|None today;前一天|Earlier;后一天|Later;查看约定|Plans;当天记录|This day;三人及以上|Three or more;后台完成|In background;兑现约定|Plans kept;展开|Open;清空这本|Clear;约好了|Planned;已兑现|Kept;中断|Cut short;待补约|To reschedule;已取消|Cancelled;已补约|Kept late;补约排队|Queued;约定变更|Plan changed;手动|Manual;旧记录|Old entry;后台自动|Auto, background;后台手动|Manual, background;补约中|Meeting now;与|with;邀请|invited;赴约中|Meeting now;等空闲|Waiting;看电影、喝咖啡、拼图、写卡片、打游戏或拍合照|Movies, coffee, puzzles, cards, games or photos;喝咖啡|Coffee;写卡片|Cards;游戏|Game;合照|Photo;小屋对话|Chat
正方|Pro;反方|Con;证据|Evidence;正方反驳|Pro reply;反方反驳|Con reply;分工|Plan;独立补充|Consult;起草|Draft;复核|Review;修订|Revise;汇报|Report;补充意见|Consult;主笔派单|Draft;协作答复|Review;回派修订|Revision;管理汇报|Report;文献检索|Search;成果汇报|Report;秘书记录|Record;记录|Record;正方开场|Pro opening;反方开场|Con opening;补充证据|Evidence;辩论总结|Summary;出题|Questions;追问|Follow-ups;开场|opens;反驳|replies;完成|Done;等待|Queued;跳过|Skip;按需|Optional;待续接|Paused;停止|Stopped;失败|Failed
已咨询|Consulted;文献检索兼主笔|Search and write;记录成果|Record keeper;汇总与汇报|Reporter;查文献|Search;按需回派|Revise if needed;文献汇报|Literature;文献流程不回派|No revision;写辩题|Write a claim;写重点，不改也行|Optional focus;不联网|offline;抽哪本书|Book;也可以用资料|Or a file;去选 PDF 或 Notion|Choose PDF or Notion;补证据|Evidence;补证据一次|One evidence step;不参加|Not involved;省额度|Quota saver;标准模式|Standard;检查协作接口|Checking services;团队汇报已到|Team report ready;团队暂停|Team paused;待交接|to hand over;本单|This task;走订阅，没用收费接口|plans only, no paid API;费用不清楚|cost unknown
待交付|Not finished;需修改|Needs edits;规则通过|Rules passed;本机核对|Checked on this PC;不追加调用|no extra calls;不改原文|text unchanged;更早一单|Older;较新一单|Newer;复制验收|Copy checks;复制用量|Copy usage;删除本机记录|Delete record;去抽问|Quiz;复制本单汇报|Copy report;复制本单总结|Copy summary;复制本单题目|Copy questions
本机 PDF|Local PDF;页面|Page;数据库|Database;数据源|Data source;中文|Chinese;英文|English;页码（如 2-8）|Pages, e.g. 2-8;扫描页 OCR|Scan OCR;选择 PDF|Choose PDF;读取链接或 ID|Read link or ID;公开检索词|Keywords;加入文献检索|Add search;关闭文献检索|Search off;资料预览|Preview;智能摘录|Excerpts;全文|full text;清空资料|Clear;停止读取|Stop;回到任务|Task;登录和密钥|Sign-in and keys;订阅登录|plan sign-in;仅勾选 Read content|Read content only;已登录|Signed in;已保存|Saved;未联网验证|not verified online;密钥|key;未知|unknown;账本异常|Ledger error;已暂停|paused;本月预算用完|Budget used up;存档文件夹|Save folder
语言 / Language · Setup|语言 / Language · Setup;等显卡空一点，再接着聊…|Waiting for the GPU…;正在想下一句…|Thinking of a reply…;进门啦，找个位置坐坐。|Coming in to find a seat.;正在沙发边碰头…|Meeting by the sofa…;去客厅拿手柄…|Fetching the controllers…;正在准备合照…|Getting ready for the photo…;去沙发上找位置，电影要开场啦…|Finding a seat. The film is about to start…
固定展开|Keep open;故事正在上演…|Story in progress…;已收藏|Collected;走到咖啡机|To the coffee machine;走到唱片柜|Going to the record shelf
任务|Task;没有调用|not used;每一步|Each step;没写完，到了长度上限|cut off at the length limit;Codex 和 Claude 合计|Codex and Claude together;伦敦|London
""".strip().splitlines():
    EN.update(pair.split("|", 1) for pair in row.split(";"))

EN = {**windows_en.WORDS, **EN}  # 前面已有的，以前面为准

# 中文动作 -> （正在做，要去做）
ACTS = {}
for row in """
冲咖啡|Brewing coffee|brew coffee;喝咖啡|Having coffee|have coffee;陪猫玩|Playing with the cat|see the cat;浇花|Watering plants|water plants;喂鱼|Feeding fish|feed the fish;伸懒腰|Stretching|stretch;听唱片|Playing a record|play a record;翻书|Browsing books|browse books;看日程|Checking the plan|check the plan;看河景|Watching the river|see the river;观星|Stargazing|stargaze;写便签|Writing a note|write a note;歇一会儿|Resting|rest;看便条|Reading notes|read notes;陪你坐坐|Sitting with you|sit with you;看书|Reading|read
看电影|Watching a movie|see a movie;拼图|Doing a puzzle|do a puzzle;写卡片|Writing cards|write cards;玩游戏|Playing a game|play;拍合照|Taking a photo|take a photo;串门|Visiting|visit;聊天|Chatting|chat;招待客人|Hosting|host;走到咖啡机|Getting coffee|get coffee;磨豆冲泡|Grinding beans|grind beans;把咖啡送到沙发|Serving coffee|serve coffee;一起喝咖啡|Having coffee|have coffee;去唱片柜|At the shelf|the shelf;取出拼图盒|Getting the puzzle|get the puzzle;把拼图带到桌边|Bringing the puzzle|bring the puzzle;拼出码头|Doing the puzzle|do the puzzle;走到唱片柜|At the shelf|the shelf;挑选影片|Picking a film|pick a film;带回放映碟|Bringing the film|bring the film
写文件|Writing files|write files;翻资料|Reading files|read files;运行命令|Running a command|run a command;上网查资料|Searching the web|search the web;安排帮手|Briefing helpers|brief helpers;思考|Thinking|think;写回复|Writing a reply|reply;用工具|Using a tool|use a tool;等帮手完成|Waiting for helpers|wait;协调帮手|Leading helpers|lead helpers;操作电脑|Using the computer|use the computer;等待任务|Waiting for a task|wait
""".strip().splitlines():
    ACTS.update((a, (b, c)) for a, b, c in (item.split("|") for item in row.split(";")))

LANGUAGES = {"zh": "简体中文", "en": "English", "ja": "日本語", "ko": "한국어", "es": "Español", "fr": "Français", "de": "Deutsch"}
DAYS = {"今天": "today", "明天": "tomorrow", "后天": "in 2 days", "昨天": "yest."}
WHO = "(?:Claude|Codex|ChatGPT|Muse|Gemini|Notion|GPT)"
CJK = re.compile("[\u3000-\u303f\u3400-\u9fff\uff00-\uffef]")


class Rule:
    """一条句式。第一次用到才编译：看中文界面时一条也用不到。"""
    __slots__ = "pattern", "ready"

    def __init__(self, pattern):
        self.pattern, self.ready = pattern, None

    def fullmatch(self, text):
        self.ready = self.ready or re.compile(self.pattern, re.S)
        return self.ready.fullmatch(text)

    def split(self, text):
        return re.split(self.pattern, text)


# 带数字、名字或时间的句式：左边认中文，右边是英文模板。从上到下，先套得上的算数。
# {1} 照抄第 1 段，{t1} 接着翻译，{l1} 名单，{n1:one|many} 数量，{b1} 几万几亿，{d1} 日期，{D1} 日期放句首，{r1} 窄处的日期。
# {a1} 正在做的动作，{g1} 要去做的动作，{k1} 词表里的词，{q1} 换引号。{a1}、{g1}、{k1} 在表里找不到，就换下一条。
RULES = [(Rule(a), b) for a, b in (*windows_en.RULES,  # 写得更细，先认
    (r"Claude 返工第 (\d+) 版", "Claude revision {1}"),
    (r"返工 (\d+) 版", "revision {1}"),
    (r"验收返工 (\d+)", "Revision no. {1}"),
    (r"([\d-]+ [\d:]+)\s本机 · (.+)", "{1} on this PC · {t2}"),
    (r"Claude 返工完成，需修改 (\d+)\s→\s(\d+)。", "Claude finished. Issues {1} → {2}."),
    (r"复验未改善或出现新问题（需修改 (\d+)\s→\s(\d+)），保留原稿。", "The check did not improve or found new problems ({1} → {2}). Original kept."),
    (r"(.+[。！])\s未派单。", "{t1} Nothing was sent."),
    (r"(.+[。！])\s无法保存本次返工记录，请先复制结果。", "{t1} This revision could not be saved. Copy the result first."),
    (r"Muse 月预算 £(\d+) 已用完，暂停至伦敦下月。", "Muse's £{1} monthly budget is used up. Paused until next month, London time."),
    (r"(伦敦|曼彻斯特|巴黎|柏林|马德里|北京|上海|广州|香港|台北|新加坡|东京|首尔|悉尼|纽约|多伦多|旧金山|我的城市)的日常", "Life in {t1}"),
    (r"仅使用(伦敦|曼彻斯特|巴黎|柏林|马德里|北京|上海|广州|香港|台北|新加坡|东京|首尔|悉尼|纽约|多伦多|旧金山|我的城市)时间", "{t1} time only"),
    (r"(.+) · 预览", "{t1} · Preview"),
    (r"更新于 (.+)", "Updated {1}"),
    (r"小屋占用内存 (.+)", "{1} memory"),
    (r"Claude 额度按本机用量估算，(.+) 核对过", "Claude quota estimated, checked {d1}"),
    (r"Claude 额度按本机用量估算(?:，.+)?", "Claude quota estimated"),
    (r"正在等待 (\w+) · (.+)，可随时停止。", "Waiting for {1} · {t2}. You can stop at any time."),
    (r"本次最多 (\d+) 次请求\s+·\s+Codex 最多 (\d+) 次\s+·\s+(.+)", "Up to {n1:request|requests} · Codex max {2} · {t3}"),
    (r"本次最多 (\d+) 次请求\s+·\s+Codex 最多 (\d+) 次", "Up to {n1:request|requests} · Codex max {2}"),
    (r"(总结|汇报)限 (\d+) (?:词|words)", "{t1} ≤ {2} words"),
    (r"(总结|汇报)限 (\d+) .+", "{t1} ≤ {2} chars"),
    (r"(总结|汇报)至少 (\d+) (?:词|words)", "{t1} ≥ {2} words"),
    (r"(总结|汇报)至少 (\d+) .+", "{t1} ≥ {2} chars"),
    (r"最多 2400 字", "2,400 chars"),
    (r"(?:智能回派|按需回派一次)  (开|关)", "Revision  {t1}"),
    (r"未开启联网检索", "Search off"),
    (r"Claude 文献检索已开", "Search on"),
    (r"这次用「资料与检索」里选好的 (\d+) 份资料出题，不用书架上的书。", "Uses {n1:selected source|selected sources}, not the bookshelf."),
    (r"反方是 (\w+)。两边先各自开场，互相看不到。", "{1} argues against. Both open separately."),
    (r"(\w+(?:、\w+)*) 尚未就绪。没有发送任务，配置后请手动开启。", "{l1} not ready. Nothing was sent. Set it up, then start again."),
    (r"Muse 达到 (\d+) 个输出 Token 上限，已暂停。续接会重新计费。", "Muse hit the {1}-token output limit, paused. Resume costs again."),
    (r"Muse 本月已达到 80% 预算。(.+)", "Muse has used 80% of the monthly budget. {t1}"),
    (r"Muse 月预算已用完，已暂停。(.+)", "Muse's monthly budget is used up, paused. {t1}"),
    (r"找不到 (.+) 的命令行程序。", "Cannot find the {1} command-line program."),
    (r"(\w+) 未返回完整结果，已暂停。", "{1} returned an incomplete result, paused."),
    (r"(\w+) 响应超时，已暂停。", "{1} timed out, paused."),
    (r"(\w+) 触发用量限制，请核对额度。", "{1} hit a usage limit. Check the quota."),
    (r"(\w+) 执行失败（退出码 (.+)），请检查登录、版本和额度。", "{1} failed (exit code {2}). Check sign-in, version and quota."),
    (r"([\w.]+)(?: 接口)? 返回 (\d+)，.+。", "{1} returned error {2}. Check the key, access and billing."),
    (r"(\w+) 回复不完整，已停止。", "{1}'s reply was incomplete, stopped."),
    (r"(\w+) 请求失败或返回格式异常，请核对网络、登录与接口版本。", "{1} request failed. Check the network, sign-in and API version."),
    (r"从这台电脑移除 (\w+) 密钥？", "Remove the {1} key from this PC?"),
    (r"仅清空 (\w+) 的长期记忆。其他人的记忆与最近 20 段回看仍会保留。", "Clears only {1}'s long-term memories. Everyone else's and the last 20 chats stay."),
    (r"(\w+) 密钥已移除。", "{1} key removed."),
    (r"(\w+) 密钥已加密保存。", "{1} key encrypted and saved."),
    (r"(\s*)成果验收 · (需修改|待核实|规则通过|待交付)(?: · .+)?。", "{1}Checks: {t2}."),
    (r"(.+[。！])(\s+成果验收 · .+)", "{t1}{t2}"),
    (r"(.+。)((?:抽问卡|书架)保存失败.+)", "{t1} {t2}"),
    (r"本地聊天连续 (\d+) 次没生成：.+", "Local chat failed {1} times. See error.log"),
    (r"连续 (\d+) 次没生成，点开看原因", "Failed {1} times. See why"),
    (r"大约每 (\S+) 分钟聚一次，上课时不自动开始。", "About every {1} minutes, never during class."),
    (r"原创台词   ·   .*首映", "Built-in lines   ·   premiere"),
    (r"原创台词   ·   .+", "Built-in lines"),
    (r"第 (\d+) / (\d+) 页", "page {1} / {2}"),
    (r"最忙 (\d+) 点", "Peak {1}:00"),
    (r"最忙 (.+)", "Peak {1}"),
    (r"回复 Claude (\d+) 次，Codex (\d+) 次", "Replies: Claude {1}, Codex {2}"),
    (r"对话长度 (.+) token", "{t1} tokens"),
    (r"用过 (\d+) 天", "used on {n1:day|days}"),
    (r"共 (.+)", "total {t1}"),
    (r"([\d.]+ [亿万])", "{b1}"),
    (rf"({WHO}) (.+)额度重置了", "{1} {t2} quota has reset"),
    (r"(.+)额度重置了", "{t1} quota has reset"),
    (r"每周剩余 0%", "0% left this week"),
    (r"请在原窗口确认或拒绝　(.+)", "Approve or decline in the original window   {t1}"),
    (r"请回到 (\w+) 处理(?:当前请求)?", "Go to {1} to respond"),
    (r"(\w+) 看到便条了，等电脑空一点再回", "{1} saw your note and will reply later"),
    (r"(\w+) 留了张便条：(.*)", "{1} left a note: {t2}"),
    (r"(\w+) 留了张便条", "{1} left a note"),
    (r"(\w+) 回了便条：(.*)", "{1} replied: {2}"),
    (r"(\w+) 回了便条", "{1} replied"),
    (r"Muse 贴了今天的早报：(.*)", "Muse posted today's briefing: {t1}"),
    (r"有 (\d+) 张卡今天该复习了", "{n1:card|cards} to review today"),
    (r"新书上架《(.+)》", "New book: {1}"),
    (r"今晚重温第 (\d+) 集", "Rerun tonight: Ep {1}"),
    (r"今晚第 (\d+) 集", "Tonight: Ep {1}"),
    (r"第 (\d+) 集", "Ep {1}"),
    (r"《(.+)》第 (\d+) 集", "{t1}, Ep {2}"),
    (r"《(.+)》", "{t1}"),
    (r"还剩 (\d+) 分钟", "{1} min left"),
    (r"(\d+) 分钟到了，歇 (\d+) 分钟吧", "{1} minutes done. Rest for {2}"),
    (r"上次那段陪读到点了，记下 (\d+) 分钟", "Your last focus session finished: {1} min"),
    (r"(\d+) 分钟后", "in {1} min"),
    (r"开始 (\d+) 分钟", "Start {1} min"),
    (r"(\d+) 分钟", "{1} min"),
    (r"(\d+) 小时 (\d+) 分", "{1}h {2}m"),
    (r"(\d+) 小时", "{1}h"),
    (r"(\d+) 天", "{n1:day|days}"),
    (r"(\d+) 名帮手", "+{1}"),
    (r"(\d+) 个帮手", "{n1:helper|helpers}"),
    (r"(\d+) 点", "{1}:00"),
    (r"(\d+)时", "{1}h"),
    (r"(\d\d[:/]\d\d)起", "{1}"),
    (r"重置 (≈?\d\d:\d\d)", "at {1}"),
    (r"(\d\d:\d\d) 结束", "until {1}"),
    (r"(\d\d:\d\d) 开始", "since {1}"),
    (r"到(\d+月\d+日)", "until {d1}"),
    (r"约 ?(.+?) ?用完", "Out ~{r1}"),
    (r"约 (.+) 重置", "Resets ~{r1}"),
    (r"(.+) 重置", "Resets {r1}"),
    (r"((?:今天|明天|后天|昨天|\d+月\d+日)[\d:– ]*)", "{D1}"),
    (r"约 (\d+%|£[\d.]+)", "~{1}"),
    (r"(约 £[\d.]+|没花钱|不到 £[\d.]+|最多(?:再加)? £[\d.]+（预留）)，(.+)", "{t1}, {t2}"),
    (r"(\d+) 次费用(?:没算准|不清楚)", "{n1:cost|costs} unclear"),
    (r"最多再加 (£[\d.]+)（预留）", "up to {1} more held"),
    (r"最多 (£[\d.]+)（预留）", "up to {1} held"),
    (r"(.*[^ ]) 暂停", "{t1} paused"),
    (r"(.*[^ ]) 预留", "{t1} held"),
    (r"不到 (.+)", "<{1}"),
    (r"没花钱(.*)", "£0{1}"),
    (r"本月(.+)", "month {t1}"),
    (r"余 (\d+)%", "{1}% left"),
    (r"风速 (.+)", "wind {1}"),
    (r"日出 (.+)", "Sunrise {1}"),
    (r"日落 (.+)", "Sunset {1}"),
    (r"(\d\d:\d\d) 时次", "{1} reading"),
    (r"(\d+) 项", "{n1:item|items}"),
    (r"(\d+) 份资料", "{n1:source|sources}"),
    (r"(\d+) 件待赴约", "{1} to come"),
    (r"(\d+) 步已完成", "{n1:step|steps} done"),
    (r"前 (\d+) 单的用量", "{n1:task|tasks} back"),
    (r"约定  (\d+)", "Plans  {1}"),
    (r"约于 (.+)", "Agreed {1}"),
    (r"原定 (.+)", "due {1}"),
    (r"完成 (\d.+)", "done {1}"),
    (r"已于 (.+) 一起完成", "Done {1}"),
    (r"(.+)（预览）", "{t1} (preview)"),
    (r"(\d\d[:/]\d\d) +(.+)", "{1}   {t2}"),
    (r"自动聚会 (\S+)", "Meetups {t1}"),
    (r"离线客串 (\S+)", "Guests {t1}"),
    (r"模型 (\S+)", "Model {t1}"),
    (r"后台 (\S+)", "Minimized {t1}"),
    (r"去(\w+) 的房间串门…", "Off to visit {1}…"),
    (r"赴约 · (.+)，正在碰头…", "{t1}, meeting up…"),
    (r"去沙发上找位置，(.+)重温要开场啦…", "Finding a seat for {t1} again…"),
    (r"去沙发上找位置，(.+)要开场啦…", "Finding a seat for {t1}…"),
    (r"离线客串 · (.+)", "Guest · {a1}"),
    (r"离线客串 · (.+)", "Guest · {t1}"),
    (r"(.+)…", "{a1}…"),
    (r"(.+)。", "{a1}."),
    (rf"等({WHO})", "Waiting for {1}"),
    (r"在等(\w+)", "Waiting for {1}"),
    (r"正在写 (.+)", "Writing {1}"),
    (r"正在看 (.+)", "Reading {1}"),
    (r"的?帮手(等你.+)", "Helper: {t1}"),
    (r"(?:正在|在)(.+)", "{a1}"),
    (r"(?:正在|在)(.+)", "Now: {k1}"),
    (r"去(.+)", "Off to {g1}"),
    (rf"({WHO}(?:(?:、|，){WHO})+) 在等你", "{l1} waiting for you"),
    (rf"({WHO}(?:(?:、|，){WHO})+)( .+)", "{l1}{t2}"),
    (rf"({WHO}(?:(?:、|，){WHO})+)", "{l1}"),
    (rf"({WHO}) 在等你", "{1} is waiting for you"),
    (rf"({WHO}) 约 (.+)", "{1} ~{t2}"),
    (rf"({WHO}) (\S.*)", "{1} {t2}"),
    (r"共调用 (\d+) 次", "{n1:call|calls} in total"),
    (r"(\d+) 次", "{n1:call|calls}"),
    (r"输入 ([\d,]+|—)", "in {1}"),
    (r"输出 ([\d,]+|—)", "out {1}"),
    (r"([\d.]+) 秒", "{1} s"),
    (r"其中复用 (.+)", "reused {1}"),
    (r"新读 (.+)", "new {1}"),
    (r"留着下次复用 (.+)", "kept {1} for reuse"),
)]
WHOLE = [r for r in RULES if any(x in r[0].pattern for x in ("·", "  ", "\\s", " / "))]  # 自己带分隔符的，先整句认
PARTS = [Rule(a) for a in (r"(\s*·\s+)", r"(\s+/\s+|\s+→\s+)", r"(\s{2,})")]
SENTENCE = re.compile(r"[^。！]+[。！]")
ENGLISH = {b for _, b in windows_en.RULES if re.search("[A-Za-z]{2}", re.sub(r"\{[^}]*\}", "", b))}
SLOT = re.compile(r"\{([a-zA-Z]?)(\d)(?::([^}]*))?\}")


DOING = re.compile("[在去][^，。！？～…]+")  # 卡片上的「在写便条」是状态，不是说出口的「在写便条。」


class Pack:
    """一种语言。别的语言放在 lang_<代码>.py，没写到的条目用英文补上。"""
    words, acts, rules, phrases = EN, ACTS, {}, {}
    days, tomorrow, week = DAYS, "tmrw", "Mon Tue Wed Thu Fri Sat Sun".split()
    date = lambda self, month, day: f"{day} {'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[month - 1]}"
    units = (1e9, "B"), (1e6, "M"), (1e3, "K")
    comma, space, marks, font = ", ", " ", "“”", "Microsoft YaHei UI"
    speech = "英文"  # 写进团队任务，告诉模型用什么语言交稿
    code = "en"
    tale = cached_property(lambda self: story.Tale(self, self.code))  # 故事和对白，头一次用到才读

    @cached_property
    def fresh(self):
        """本地模型给写好的台词换的说法：{中文原句: 新说法}。只在这次打开时有效，不存盘。"""
        return {}

    def reword(self, said, lines):
        """lines 是这一段的全部原句，没换的那几句用回译文。"""
        keep = {k: v for k, v in list(self.fresh.items())[-200:] if k not in lines}
        self.fresh = {**keep, **said}

    def day(self, text, short=False):
        """今天 10:00 -> today 10:00，1月3日 -> 3 Jan。"""
        text = re.sub(r"(\d+)月(\d+)日", lambda m: self.date(int(m[1]), int(m[2])), text)
        text = re.sub("周([一二三四五六日])", lambda m: self.week["一二三四五六日".index(m[1])], text)
        return re.sub("今天|明天|后天|昨天", lambda m: self.tomorrow if short and m[0] == "明天" else self.days[m[0]], text)

    def big(self, text):
        n = float(text[:-2]) * (1e8 if text[-1] == "亿" else 1e4)
        n, unit = next(((n / size, unit) for size, unit in self.units if n >= size), (n, ""))
        return f"{n:.{2 if n < 10 else 1 if n < 100 else 0}f}{unit}"

    def fill(self, template, m):
        """套模板。有一格填不上就整条作废。"""
        out, at = [], 0
        for s in SLOT.finditer(template):
            how, text = s[1], m[int(s[2])]
            if how in ("a", "g"):
                text = self.acts[text][how == "g"] if text in self.acts else None
            elif how == "k":
                text = self.words.get(text)
            elif how == "t":
                text = self.translate(text)
            elif how == "l":
                text = re.sub("[、，]| *和 *", self.comma, re.sub(" *我 *", "Muse", text)).strip()  # 周报里 Muse 自称「我」
            elif how == "q":  # 引号换成外文的
                left, right = self.marks
                text = re.sub("[」》][「《]", right + self.comma + left, text).translate({ord(a): b for a, b in zip("「《」》", (left, left, right, right))})
            elif how == "n":
                one, many = s[3].split("|")
                text = f"{text} {one if text == '1' else many}"
            elif how == "b":
                text = self.big(text)
            elif how:
                text = self.day(text, how == "r")
                text = text[0].upper() + text[1:] if how == "D" else text
            if text is None:
                return None
            out += template[at:s.start()], text
            at = s.end()
        return "".join(out) + template[at:]

    @lru_cache(4096)
    def translate(self, text):
        """先认整句，再认句式，最后按分隔符拆开。认不出的原样留下：模型现写的台词和你自己写的标题都不改。"""
        if text in self.words or not CJK.search(text):
            return self.words.get(text, text)
        if extra := home_words.dynamic(text, self.words):
            return extra
        doing = DOING.fullmatch(text)  # 状态先按卡片上的短写法认
        if not doing and (said := self.tale.say(text)):
            return said
        for rules, cuts in ((WHOLE, PARTS), (RULES, ())):
            for pattern, template in rules:
                if m := pattern.fullmatch(text):
                    if template in ENGLISH and self.rules and template not in self.rules:
                        return english(text)  # 这句别的语言还没有，整句显示英文，不混着写
                    said = self.fill(self.rules.get(template, template), m)
                    if said is not None:
                        return said
            for cut in cuts:
                bits = cut.split(text)
                if len(bits) > 1:
                    return "".join(self.translate(b) if i % 2 == 0 else b for i, b in enumerate(bits))
        said = SENTENCE.findall(text)  # 几句话连着写的，一句一句认。有一句认不出就整段原样留下
        if len(said) > 1 and "".join(said) == text:
            done = [self.translate(s) for s in said]
            if all(a != b for a, b in zip(said, done)):
                return self.space.join(done)
        return doing and self.tale.say(text) or text


def table(text):
    """一行几条，分号隔开，每条是 中文|译文。"""
    return dict(item.split("|", 1) for row in text.strip().splitlines() for item in row.split(";"))


def lines(text):
    """一行一条的长句，原文|译文。"""
    return dict(row.split("|", 1) for row in text.strip().splitlines())


@lru_cache
def pack(code):
    if code in ("zh", "en"):
        own = Pack()
        own.speech = "中文" if code == "zh" else own.speech
        if code == "en":
            own.words = {**home_words.labels(code), **EN}
        return own
    own = importlib.import_module("src.i18n.lang_" + code).Pack()
    own.code = code
    own.words, own.acts = {**home_words.labels(code), **EN, **own.words}, {**ACTS, **own.acts}
    return own


def language(app):
    """设置里的语言。不认识的一律当中文。"""
    code = app.settings.get("language")
    return code if code in LANGUAGES else "zh"


def english(text):
    return pack("en").translate(text)


def tr(app, value):
    code = language(app)
    if not isinstance(value, str) or code == "zh":
        return value
    own = pack(code)
    return own.fresh.get(value) or own.translate(value)


def quoted(app, quote):
    """谁说了哪句：[谁, 话]。冒号按界面语言。"""
    from src.residents.banter import NAMES
    return NAMES[quote[0]] + ("：" if language(app) in ("zh", "ja") else ": ") + tr(app, quote[1])


def phrase(code, text, **slots):
    """代码里直接写英文的长段落，换成界面语言再填数字。"""
    return (text if code == "en" else pack(code).phrases.get(text, text)).format(**slots)


def date(app, month, day):
    """几月几日，按界面语言的写法。"""
    code = language(app)
    return f"{month} 月 {day} 日" if code == "zh" else pack(code).date(month, day)


def book_name(app, title):
    """主人起的书名，外面的符号按界面语言。"""
    return title.join("《》" if language(app) == "zh" else pack(language(app)).marks)


def face(app):
    """界面字体。日文、韩文用自己的字形。"""
    code = language(app)
    return "Microsoft YaHei UI" if code == "zh" else pack(code).font


def snug(app, text, width, font, size):
    """外文常比中文长。固定宽度里放不下就缩字号，最多缩到八成左右；中文界面不动。"""
    if width and language(app) != "zh":
        least = max(9, round(size * .78))
        while size > least and app.root.tk.call("font", "measure", font(size), text) > width:
            size -= 1
    return font(size)


def flow(app, cv, item, font, size, high):
    """画布上的长句折行后不超过 high 高，放不下就缩字号。中文界面不动。"""
    if language(app) != "zh":
        least = max(9, round(size * .7))
        while size > least and (box := cv.bbox(item)) and box[3] - box[1] > high:
            size -= 1
            cv.itemconfigure(item, font=font(size))
    return item


class Menu(tk.Menu):
    def __init__(self, app, parent, **options):
        self.app = app
        super().__init__(parent, **options)

    def add(self, itemType, cnf=None, **kw):
        kw = {**(cnf or {}), **kw}  # add_command 这些会把选项放在 cnf 里传过来
        if "label" in kw:
            kw["label"] = tr(self.app, kw["label"])
        return super().add(itemType, kw)

    def pop(self, x, y):
        """弹出来，等主人选完。Windows 先收起菜单，过一会儿才送来选了哪项，所以不能马上销毁，不然点什么都没反应。"""
        try:
            self.tk_popup(x, y)
        finally:
            self.grab_release()
            self.after(1000, self.destroy)
