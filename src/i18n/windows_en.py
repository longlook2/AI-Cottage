"""小窗口、布置页和图鉴的英文。别的语言在各自的 lang_*.py，加了新句子每种都要补。"""

WORDS = dict(row.split("|", 1) for row in """
一|Mo
二|Tu
三|We
四|Th
五|Fr
六|Sa
日|Su
你|You
在忙|busy
不在|away
在等你处理请求|waiting for you
未启用|Off
配色|Colors
枫糖|Maple
潮汐|Tide
莓果|Berry
松林|Pine
绿萝|Pothos
书柜|Bookcase
暖灯|Lamp
鱼缸|Fish tank
花瓶|Vase
茶几|Table
留白|Empty
6 个安全摆位|6 places
自主生活|Own plans
保存失败，原布置已保留|Not saved. The old layout is kept.
已保存，大小窗都已换装|Saved. Both windows are updated.
拖动绿框交换摆件，或先选下方物件再点绿框。|Drag a green frame to swap, or pick an item below, then click a frame.
当前布置|Current layout
预览中  /  未保存|Preview  /  not saved
窗边放鱼缸会喂鱼，放花草会浇水。|A fish tank by the window gets fed, and plants get watered.
四位伙伴  /  六段关系|Four friends  /  six bonds
每对取最近 40 场完整活动|Last 40 full events per pair
熟悉|Closeness
默契|Teamwork
信任|Trust
最近一起做了什么|Last time together
等第一次碰面|Not met yet
知心好友|Close friends
默契搭档|Great team
老朋友|Old friends
刚认识|New friends
初见|Just met
保存失败，会在下次聚会重试。|Not saved. Will try again after the next meetup.
聊天增进熟悉，游戏和拼图培养默契，守约和为伙伴做准备增加信任。|Chats build closeness, games and puzzles teamwork, kept plans and small favors trust.
奇遇正在上演，等它结束再试。|A discovery is playing. Try again when it ends.
已有聚会，等这场结束再试。|A meetup is on. Try again when it ends.
你发起的活动|Started by you
空闲时主动准备|Ideas of their own
各自活动中|Everyone is doing their own thing
主动准备已暂停，仍然可以手动发起。|Their own ideas are paused. You can still start one below.
有提醒、预览或额度限制，暂缓发起活动。|On hold because of an alert, a preview or the quota.
空闲时的想法|Idea
先留些时间给日常聊天和约定。|Leaving time for daily chats and plans.
两人以上有空才能开始。中途忙起来会停下，完成后才会记入关系。|Needs two or more who are free. Work stops it. Only finished events count.
合拼河岸拼图|River puzzle
筹备电影夜|Movie night
给伙伴送咖啡|Coffee for a friend
沿用原来的聚会间隔和模型设置，不额外启动推理。|Uses your meetup and model settings. No extra model runs.
最近完成|Recently finished
生活日志  ›|Life log  ›
完成一次主动准备后，记录会出现在这里。|Finished events appear here.
咖啡时间|Coffee time
河岸拼图|River puzzle
沙发影院|Sofa cinema
忙完来杯热的|A hot cup after work
先从四个角拼起|Corners first
天黑后更想看电影|Best after dark
从咖啡机到沙发|Coffee machine to sofa
从唱片柜到沙发|Record shelf to sofa
磨豆冲泡|Grind the beans
把咖啡送到沙发|Serve the coffee
去唱片柜|Go to the shelf
取出拼图盒|Take out the puzzle
把拼图带到桌边|Bring it to the table
拼出码头|Build the wharf
挑选影片|Pick a film
带回放映碟|Bring the disc
有人刚忙完，送杯咖啡|Someone just finished work, so bring coffee
天黑了，放一场电影|It is dark out, so put on a film
天凉或刚起床，喝点热的|Cold out or just up, so have something hot
一起动手拼出窗外的河岸|Build the riverside outside the window
给伙伴留一杯咖啡|Save a coffee for a friend
在沙发上看一场电影|Watch a film on the sofa
奇遇图鉴  ›|Discoveries  ›
图鉴|Collection
额度已用完，暂停奇遇|Quota used up, discoveries paused
等这段聊天结束后再来吧|Try again after this chat
先退出动作预览，再来一次|Leave the preview first, then try again
陪读中，到点了再来|Focus session on. Try again when it ends
你正坐在客厅，起身后再来|You are in the lounge. Get up first
等处理完待确认事项再来吧|Deal with the pending request first
回到当前奇遇|Current story
随机选个结局|Random ending
选个结局|Pick an ending
尚未遇见|Not met yet
稀有|Rare
关上图鉴也会自动继续|It goes on if you close this
静静看一会儿，故事会自己继续。|Just watch. The story goes on by itself.
结局未解锁|Ending locked
码头边的小故事|Little stories by the wharf
故事会在窗景旁出现。点下面的邮票看线索和已经遇见的结局。|Stories appear by the window. Click a stamp for hints and endings.
不会响铃、弹窗，也不会打断正在工作的角色。|No sounds or pop-ups, and nobody at work is interrupted.
有工作提醒或正在预览，奇遇已暂停。|Paused because of a work alert or a preview.
课堂期间不自动开启新故事。|No new stories during class.
陪读中或你正坐在客厅，奇遇先等等。|Waiting while you focus or sit in the lounge.
最近记录|Recent
保存在这台电脑上|Saved on this PC
本次保存失败，请检查文件权限|Not saved. Check file permissions
未遇见|Not met
稀有奇遇|Rare find
第一段故事结束后，会在这里留下纪念。|Your first finished story will be kept here.
剧情|Story
混合|Mixed
安静|Quiet
互动|Interactive
全部自动上演|All play by themselves
大多自动上演，偶尔请你挑结局|Mostly automatic, sometimes you choose
每次都能选，不操作也会继续|You can always choose, or just watch
频率|Pace
仅手动触发|By hand only
约 15–25 分钟|Every 15–25 min
约 5–10 分钟|Every 5–10 min
约 1–3 分钟|Every 1–3 min
仅在小屋可见时计时。点窗景仍可打开日程，按 Esc 收起图鉴。|Counts only while the cottage is visible. The window view still opens the planner. Esc closes this.
看团队成品和验收清单，也能自己放书|Team results and checks, plus your own books
把书拆成问答卡，到该复习那天提醒你|Turns books into cards and reminds you to review
每晚一集短剧，看简介，也能重温|A short episode every night, with replays
你的小人进屋坐下，和他们说话|Take a seat and talk with them
看拼到第几块了，也能叫他们来拼|See the puzzle so far, or ask them to do some
选 15 到 45 分钟，他们陪你看书|Pick 15 to 45 minutes and they read with you
每天浇一次水，长满了能采来泡茶|Water it daily, then pick it for tea
每次合照留一张，配一句当时的话|Every group photo, with a line from that moment
贴张便条，小人看到会走过去回|Leave a note and someone will come and answer
周日晚上，Muse 写好这周的小结|Muse sums up the week every Sunday evening
存档每天自动打包，也能马上备份|Daily backup of your saves, or back up now
一起拼的拼图|Shared puzzle
窗台的薄荷|Mint on the sill
都看过了|All seen
没看过|New
‹ 上一页|‹ Prev
下一页 ›|Next ›
每天第一次打开小屋时自动留一份|One copy a day, on first opening
正在备份…|Backing up…
还没有备份。|No backups yet.
关掉再打开小屋，或点下面的「立即备份」。|Reopen the cottage, or choose Back up below.
包含记忆、日程和书架。新备份排除密钥、用量历史和任务交接。|Memories, calendar and books. No keys, usage history or handovers.
打开存档文件夹|Save folder
清理旧交接|Clear handovers
退回旧版本…|Roll back…
要恢复时：先关掉小屋，把某一份里的文件解压到存档文件夹，覆盖同名的就行。|To restore: close the cottage, unzip one copy into the save folder and replace the files there.
备份里大多是明文，请勿公开。书架加了密，只有这台电脑上你的账户能打开。旧版备份可能还留着加密的任务交接。|Most of a backup is plain text, so keep it private. Books are encrypted for your account on this PC. Older backups may still hold an encrypted handover.
对新版不满意，可以点「退回旧版本」，会再问你一次，现在这版也会先留好。|Not happy with the new version? Choose Roll back. It asks first and keeps a copy of this version.
从所有旧版小屋备份中移除协作交接副本？|Remove task handovers from all older backups?
这会永久移除各份备份中的 last.bin，可能涉及不同任务。当前任务、书架和其他备份内容不变。|This permanently removes last.bin from every backup and may affect several tasks. The current task, Books and everything else in the backups stay.
正在清理旧交接…|Clearing old handovers…
清理中断，请检查备份。已完成的清理不会撤销。|Clearing was interrupted. Check the backups. Copies already cleared stay cleared.
清理未完成，请核对备份。|Clearing did not finish. Check the backups.
打不开文件夹。|Cannot open the folder.
打开退回工具？|Open the rollback tool?
会弹出一个小窗口，让你选全部退回，还是只退程序、保留新的记忆。选了才会动。|A small window lets you roll back everything, or only the program and keep new memories. Nothing changes until you choose.
打不开退回工具。|Cannot open the rollback tool.
备份文件夹是链接|the backup folder is a link
备份过大或含重名条目|the backup is too large or has duplicate entries
写出来的备份和存档对不上|the copy does not match the saves
没有写入权限|no write permission
磁盘满了|the disk is full
等一下就有人来看|Someone will come and read it soon
大家都在忙，便条先留着|Everyone is busy. The note will wait
先写点什么，再贴上去。|Write something first.
没存上，过一会儿再试一次。|Not saved. Try again in a while.
刚才没存上，正在重试。|Not saved, trying again.
刚才没存上，正在重试|Not saved, trying again
写一句，他们空了就来看|Write a line. They read it when free
小人会走到秘书室看便条，再回你一两句。|Someone will walk to the office, read it and write back.
板上还空着|Nothing here yet
随便写点什么，今天过得怎么样也行。|Write anything, even just how your day went.
‹ 较新|‹ Newer
较早 ›|Older ›
早报|Briefing
确定撕掉|Tear it off
本地聊天关着|Local chat is off
没找到本地模型|No local model found
电脑在用电池|On battery
有程序在全屏|A program is in full screen
内存不够|Not enough memory
显卡正忙|The GPU is busy
这种语言要用 4B 模型|This language needs the 4B model
这句没写好|That line came out wrong
小屋最小化了|The cottage is minimized
本地模型没回应|The local model did not answer
大家先散了，各自回去看书|Everyone is off to read
陪读结束|Focus session over
还不到一分钟，这次没记。|Under a minute, not recorded.
到点任务栏会闪一下|The taskbar flashes when time is up
到点会响一次|One chime when time is up
再来一段|Again
开始以后，小人各自回书房看书，不聚会也不打扰你。|Once you start, everyone reads in their own room. No meetups, no interruptions.
看多久|Time
日程里暂时没有课和任务，自己写就行|No classes or tasks found. Type your own
标题藏起来了，自己写就行|Titles are hidden. Type your own
自己写|Your own
大家都回书房看书了。关掉这个窗口也照样计时。|Everyone is reading. The timer goes on if you close this window.
确定结束|End now
接着看|Keep going
黑|Black
深棕|Brown
栗|Chestnut
亚麻|Flaxen
灰|Gray
酒红|Wine
鹅黄|Yellow
藏青|Navy
奶白|Cream
松绿|Green
粉|Pink
先写一句再说。|Write a line first.
你已经起身了，想回来随时坐下|You got up. Come back any time
先自己坐会儿，看看河景|Just you for now. Enjoy the river
再坐一会儿|Sit down again
想说什么都行|Say anything
叫名字就由那位来答，不叫就看谁先接话。|Use a name to ask that person, or let anyone answer.
‹ 更早|‹ Older
更新 ›|Newer ›
说|Say
一起做|Together
看一集连载|Watch an episode
关掉窗口也算起身。说过的话会留着，下次还能翻到。|Closing the window means getting up. Your talk is kept.
话先记着，看完书再聊。|Noted. Talk after the focus session.
没人空着，话先记下了。他们来了会接。|Nobody is free. They will answer when they come.
他们正玩着，想说什么照样说。|They are busy playing. You can still talk.
回车就能说。十分钟没动静，大家会散。|Press Enter to speak. After ten quiet minutes everyone leaves.
选了就换上，下次坐下还是这一身。|Changes show at once and are kept.
陪读中，大家在看书|Focus session on, everyone is reading
陪读中，到点了再一起玩。|Focus session on. Play when it ends.
他们正在聚会，散了再来。|They are at a meetup. Try again later.
得有两位空着才行，等他们忙完吧。|Two of them need to be free first.
主人想一起|You want to join in
刚插下的小枝|a fresh cutting
冒新芽了|first shoots
小苗|a seedling
长开了|spreading out
满满一盆|a full pot
可以采了|ready to pick
伦敦的夜|London at Night
窗边的猫|Cat at the Window
泰晤士河上的渡船|Ferry on the Thames
屋顶花园|Roof Garden
雪天的轻轨|DLR in the Snow
格林尼治的傍晚|Greenwich at Dusk
最后几块拼上才看清，栏杆边站着四个人。|The last pieces showed four people at the railing.
最后几块是一只知更鸟，猫一直盯着它。|The last pieces were a robin. The cat had been watching it.
最后几块里探出一只海豹。|A seal popped up in the last pieces.
花箱底下睡着一只狐狸。|A fox was asleep under the planter.
高架桥底下堆了一个雪人。|There was a snowman under the viaduct.
山坡上有一只小鹿。|There was a little deer on the hill.
先等他们这一场聚完。|Wait for this meetup to end.
大家正在陪读，读完再来。|Focus session on. Try again when it ends.
他们一起做的，都留在这儿|Everything they made together
这就去准备。|Getting ready.
这就去站好。|Getting into place.
主人请大家拼图|You asked for a puzzle
拼一会儿|Do some puzzle
拼完了|Finished
正在拼|In progress
还没拼到|Not yet
还没开始。下次他们一起拼图，就从四个角拼起。|Not started. Next time they will begin with the corners.
回到茶几上|Current puzzle
长成了。下次他们喝咖啡，会先采一把泡茶。|Fully grown. They will pick some for tea at the next coffee.
今天浇过了|Watered today
浇水|Water it
摘了薄荷，泡一壶茶|Picked mint for a pot of tea
采来泡茶|Pick for tea
最近一周谁浇了水|Watered this week by
长到「可以采了」，他们就会采一把泡茶，剪回小苗再长。|Once it is ready, they pick some for tea and it grows again.
小人浇花的时候会顺手给它浇一点。几天没人管会蔫，不会死。|They water it with the other plants. It may droop, but it never dies.
今天已经浇过了。|Already watered today.
浇好了。|Watered.
拍一张|Take a photo
还没有合照。他们拍了，就会贴在这里。|No photos yet. New ones will appear here.
‹ 新一点|‹ Newer
早一点 ›|Older ›
抽问题|quiz
这次的记录没存上，请检查磁盘空间。|Not saved. Check the disk space.
这本书删了，这一轮先停。|That book was deleted, so this round stops.
练过的卡会隔 1、3、7、14、30 天再来问一次。|Cards come back after 1, 3, 7, 14 and 30 days.
今天该复习|Due today
开始|Start
去挑|Pick
挑一本书|Pick a book
把书里的「词：解释」和问答拆成卡，马上能练。免费。|Turns terms and Q&A in a book into cards. Free.
只练常错|Weak cards
还没有常错的卡。|No weak cards yet.
想要更难的题|Harder questions
请 Claude 看着书出题，Codex 再逐题追问。最多 2 次请求，会用套餐额度，每次都先问你，你同意才开始。|Claude writes questions from a book and Codex adds follow-ups. Up to 2 requests on your plan quota. It always asks first.
去出题|Set up
卡片和记录只加密存在这台电脑上。|Cards and results are encrypted on this PC only.
书架还空着。团队做完一单会自动上架，也可以自己放一份笔记或课件。|No books yet. Finished team tasks appear here, or add your own notes or slides.
去书架放一本|Add a book
没拆出现成的卡|no ready cards
请 Claude 出题|Ask Claude
练习|Practice
‹ 回首页|‹ Home
回首页|Home
「请 Claude 出题」会用团队额度，另外确认。其余都免费。|Ask Claude uses your plan quota and asks first. The rest is free.
《这本书》|This book
没有拆出现成的卡。|No ready cards found.
免费拆卡只认两种写法。一种是加粗的词后面跟着解释，另一种是先写「问：」、下一行写「答：」。这本书里没有。|Free cards need one of two formats: a bold term followed by its meaning, or a line starting with 问： and the next with 答：. This book has neither.
可以请 Claude 看着这本书出题，Codex 再追问。最多 2 次请求，会用套餐额度，先确认再开始。|Claude can write questions from this book and Codex can add follow-ups. Up to 2 requests on your plan quota, after you confirm.
请 Claude 出题、Codex 追问|Ask Claude and Codex
换一本|Another book
再来一次|Once more
新卡|New card
先在心里答一遍。|Answer in your head first.
出处|Source
Codex 追问|Codex follow-up
Codex 提醒|Codex warning
明天再问|again tomorrow
这轮末尾再来一次|again this round
按 1、2、3 自评。|Rate it with 1, 2 or 3.
空格看答案。|Space shows the answer.
这一轮练完了|Round finished
再练没记住的|Missed cards
再来一轮|Another round
模糊|Unsure
记得|Got it
忘了|Forgot
以前的抽问记录打不开，已经另存，从今天重新记。|The old quiz record cannot be opened. It was set aside and a new one starts today.
抽问暂时打不开。|The quiz cannot be opened right now.
协作|Team task
文献|Literature
辩论|Debate
自己放的|Your own
没有名字|Untitled
主笔稿|Draft
修订稿|Revised draft
检索结果|Search results
附注|Notes
这本是你自己放进来的，没有协作过程。|You added this one yourself, so there are no steps.
用到的资料|Sources used
还没有内容，先粘贴或选一个文件。|Nothing to save yet. Paste text or choose a file.
文件超过 4 MB，请拆开再放。|The file is over 4 MB. Split it first.
认不出这个文件的文字，请另存为 UTF-8 再试。|Cannot read this file's text. Save it as UTF-8 and try again.
PDF 读取失败，请检查文件。|Cannot read the PDF. Check the file.
成果|Result
这份还没存进书架，关掉就没了。要关吗？|This is not saved to Books yet and will be lost. Close anyway?
这本书已经不在书架上了。|This book is no longer on the shelf.
新|New
没有找到。换个词试试。|Nothing found. Try another word.
团队协作每做完一单，会自动收进这里：最终成品、每一步原文、用量和费用都在。|Every finished team task is kept here with its result, each step, usage and cost.
也可以点「放一本书」，把笔记或课件放进来，拿去抽问。|You can also choose Add book for notes or slides, then quiz yourself.
只加密存在这台电脑的当前账户里。换电脑前请先导出。|Encrypted for your account on this PC. Export before you change computers.
改好了|Renamed
没有用量记录|no usage recorded
用量和费用|Usage
粘贴文字，或选 .txt、.md、.pdf。不派单，不联网。|Paste text, or choose a .txt, .md or .pdf. Nothing is sent.
书名|Title
选文件…|File…
PDF 页码|Pages
如 2-8，空着读全部，最多 80 页|e.g. 2-8. Blank reads all, up to 80
已复制这一页。|Page copied.
导出这本书|Export this book
没有导出。|Not exported.
写不进那个位置，换个文件夹再试。|Cannot write there. Try another folder.
成品|result
每一步原文|every step
书名不能空着。|The title cannot be blank.
没存上，请检查文件夹权限。|Not saved. Check folder permissions.
这次没存下来，请检查文件夹权限。|Not saved. Check folder permissions.
删了找不回来。它的抽问卡和练习记录也一起删。|This cannot be undone. Its quiz cards and results are deleted too.
要留一份的话，先点「导出 .md」。|To keep a copy, choose Export first.
没删掉，请检查文件夹权限。|Not deleted. Check folder permissions.
所有文件|All files
笔记和课件|Notes and slides
选一份文件|Choose a file
框里已经有内容，换成这个文件吗？|Replace the text already in the box with this file?
正在这台电脑上读 PDF，扫描页会慢一点…|Reading the PDF on this PC. Scans take longer…
打不开这个文件。|Cannot open this file.
已停止读取。|Stopped reading.
没存上，请检查磁盘空间和文件夹权限。|Not saved. Check disk space and folder permissions.
放好了。可以拿去抽问。|Added. You can quiz yourself on it.
先等他们聚完这一场。|Wait for this meetup to end.
大家正在陪读，读完再看。|Focus session on. Watch when it ends.
开场啦，回客厅看。|It is starting. Go to the lounge.
每晚一集，傍晚五点以后开演|One episode a night, after 5 pm
已演完|finished
还没开始|not started
换成这部|Switch to this
客厅里正聚着，等这一场结束再放。|The lounge is in use. Wait for the meetup to end.
演完才算这一集，中途停了下次重来。|An episode counts once it finishes. If it stops, it starts over next time.
五部都演完了，下一个晚上接着重温。|All five have finished. Replays go on tomorrow night.
五部都演完了，每晚挑一集很久没看的。|All five have finished. Each night replays an old episode.
他们有空就会自己开演，也可以现在就放。|They start it when they are free, or you can play it now.
傍晚五点以后他们会自己开演，也可以现在就放。|They start it after 5 pm, or you can play it now.
停着|paused
在演|playing
没看|unseen
演完|done
未放映|Not shown yet
看过，那天的记录没留下来。|Watched, but no record of that day is left.
重温|Replay
太空旅途|Space voyage
海边谜案|Seaside mystery
雪夜冒险|Snowy adventure
海底奇遇|Undersea tale
街角喜剧|Street comedy
最慢的一艘货船上，老船长和新来的机修工小满，运着一只不许打开的箱子。|On the slowest freighter there is, an old captain and a new mechanic carry a crate nobody may open.
阿岚接手一座旧灯塔。每晚两点十分，海上总有一盏灯跟她打招呼。|A new keeper takes over an old lighthouse. At ten past two each night, a light at sea says hello.
末班车开往山顶的雪线站。列车员小樵数来数去，车尾多出了一节。|The last train climbs to the snow line. The conductor keeps counting one carriage too many.
漂流瓶都会寄到海底邮局。见习邮差小贝收到一封信，地址只写着「最深处」。|Bottles from the sea end up at an undersea post office. One letter is addressed only to "the deepest place".
阿圆的面包店夜夜失窃。小偷每次只拿一样，还要留下一张评语。|A bakery is robbed every night. The thief takes one thing and leaves a review.
窝在沙发上聊天|Sofa chat
这周就记到这儿。|That is all for this week.
写好了，放进柜子里。|Written and filed.
下周日晚上再写一份。|Another one next Sunday evening.
好，这一页归档。|Done. Filing this page.
短剧|Episodes
这周还没有记录。小人们聚过一场，这里就会开始写。|Nothing yet this week. The report starts after the first meetup.
‹ 上一周|‹ Previous
下一周 ›|Next ›
已复制|Copied
草稿，周日 18:00 定稿|Draft, final on Sunday 18:00
听到的几句|Overheard
还记下了|Also noted
下周|Next week
还在写，周日晚上定稿。|Still writing. Final on Sunday evening.
没露面|not seen
每天用量|Daily
上周的周报写好了，在文件柜里。|Last week's report is in the filing cabinet.
上周的小屋周报好了，点文件柜就能看！|Last week's report is ready. Click the filing cabinet!
明天就有一个截止，今天先看它。|A deadline is due tomorrow, so look at it today.
最近的截止是明天，留点时间给它！|The next deadline is tomorrow. Leave time for it!
窗台的薄荷长满了，能摘了。|The mint on the sill is ready to pick.
薄荷今天可以摘了，能泡茶！|The mint is ready today. Time for tea!
小屋刚打开，等几秒再试。|The cottage just opened. Try again in a few seconds.
Codex 每周额度用完了，等重置后再聚。|Codex weekly quota is used up. Meetups wait for the reset.
正在预览动作，等它结束再试。|A preview is on. Try again when it ends.
团队正在干活，做完再试。|The team is working. Try again when it is done.
先等他们聊完，或点「结束这段」。|Wait for them to finish, or choose End chat.
本地模型已关闭|Local model is off
记下了，以后不聊这个|Noted, topic dropped
记下了，这几句不再说|Noted, lines dropped
没存上，过一会儿再试|Not saved, try later
撤回|Undo
准备完成|Prepared
临时散场，稍后再约|Cut short, to be planned again
保留原来的搭档，有空时优先补约。|Same people, first in line when they are free.
已错过，自动聚会关闭时可手动补约。|Missed. Start it by hand while meetups are off.
每人保留最近 80 则。新记忆摘自完整对话和赴约现场。|Up to 80 each, taken from finished chats and kept plans.
智能模式优先 4B，资源紧张时改用 1.7B 或原创台词。|Auto prefers 4B, then 1.7B or built-in lines.
有待处理提醒，稍后再聚。|Something needs your attention first.
这份约定已经结束。|This plan is already over.
这个活动暂不可用。|This activity is not available right now.
请选择一种准备活动。|Choose one of the prepared activities.
有课或正在喝咖啡，稍后再试。|Class or coffee time. Try again later.
先给快到时间的约定留座。|A plan is about to start. It goes first.
暂时约不了这个活动。|This cannot be planned right now.
请选择三人或四人。|Pick three or four people.
等原来的搭档都有空再赴约。|Wait until the same people are free.
等四人都有空再聚，离线角色需要开启客串。|All four need to be free. Offline ones need Guests on.
等三人都有空再聚，离线角色需要开启客串。|All three need to be free. Offline ones need Guests on.
这对搭档暂时没空，换一组试试。|These two are not free. Try another pair.
等有两位小人能参加时再聚。|Two residents need to be free first.
请选择不同的搭档。|Pick two different people.
串门需要一位访客和一位主人。|A visit needs one guest and one host.
先让他们喝完咖啡。|Let them finish their coffee first.
大家已约好啦，点「约定」就能查看或提前赴约。|It is planned. See Plans to check or start early.
Claude 额度|Claude quota
只存在这台电脑上|Stays on this PC
装了 Claude 桌面版会自动核对，一般只缺每周重置时间。没装就照官方页面填：打开 Claude 的「设置 → 用量」，或在 Claude Code 里输入 /usage。|The Claude desktop app fills this in for you, except the weekly reset time. Without it, copy the numbers from Settings → Usage in Claude, or type /usage in Claude Code.
已用|Used
几点重置|Resets at
周几重置|Resets on
小时|hr
分|min
没在用就空着。右边填还有多久重置。|Leave empty if not in use. On the right, how long until it resets.
之后按这台电脑上的用量往后估，写成「约」。网页和手机上用掉的算不进来，差得多了就再填一次。|From here it is estimated from the usage on this PC and marked with ~. Use on the web or a phone is not counted. If it drifts, enter it again.
每周已用填 0 到 100 的数。|For the week, enter a number from 0 to 100.
选周几，再写几点重置，比如 16:00。|Pick the day and enter the reset time, such as 16:00.
5 小时那行要填已用多少，还有几小时几分重置。没在用就都空着。|For 5 hours, enter how much is used and the time left. Leave all three empty if not in use.
没存上，请检查存档文件夹。|Not saved. Check the save folder.
记下了，卡片已经更新。|Saved. The card is up to date.
温柔细心，先问清楚再帮忙，会注意到小细节，偶尔轻声打趣。|Gentle and careful. Asks first, then helps. Notices small things and jokes quietly.
务实，话少，说做就做，一本正经地开玩笑，输了嘴硬，不说技术术语。|Practical, says little, gets things done. Jokes with a straight face and never admits losing.
好奇，爱顺着别人的话往下想，偶尔问一个出人意料的小问题。|Curious. Follows other people's thoughts and sometimes asks a small, surprising question.
活泼俏皮的插画师，点子多，爱拉着大家试新鲜事。|A lively illustrator, full of ideas, always getting everyone to try something new.
""".strip("\n").splitlines())

W = "(?:Claude|Codex|Muse|Gemini)"
L = rf"{W}(?:(?:、| 和 ){W})*"
DAY = r"周[一二三四五六日]"
EP = r"《[^《》]+》第 \d+ 集"
RULES = (
    # 布置、关系、活动
    (r"已选「(.+)」 · 点击绿框放置，再点物件取消选择。", "Selected: {t1}. Click a green frame, or the item again to cancel."),
    (r"伙伴们正在(.+)", "Now: {k1}"),
    (r"主动准备  (开|关)", "Own ideas  {t1}"),
    (r"聚会频率 · (\S+)     最小化 · (\S+)     临近上课或赴约会让出时间", "Meetups: {t1}     Minimized: {t2}     Gives way before class and plans"),
    # 图鉴
    (r"已遇见 (\d+) / (\d+)    ·    已收藏 (\d+) / (\d+) 个结局", "Met {1} / {2}    ·    Collected {3} / {4} endings"),
    # 导览、备份
    (r"还有 (\d+) 样没看过", "{1} still to see"),
    (r"最近一份：(.+)，(.+)", "Latest: {1}, {2}"),
    (r"共 (\d+) 份，占 (.+?)。自动的留最近两周和每月第一份。", "{n1:copy|copies}, {2}. Keeps two weeks of daily copies and the first of each month."),
    (r"没备份成功，隔十分钟会自动再试：(.+)", "Backup failed, trying again in ten minutes: {t1}"),
    (r"没备份成功：(.+)", "Backup failed: {t1}"),
    (r"已清理 (\d+) 份备份中的旧交接。", "Cleared old handovers from {n1:backup|backups}."),
    # 便条
    (r"最多 (\d+) 个字，后面的没放进去。", "{1} characters at most. The rest was left out."),
    (rf"({W}) 正走过去看", "{1} is walking over"),
    (rf"({W}) 在看便条", "{1} is reading it"),
    (rf"({W}) 在想怎么[回接]…", "{1} is thinking…"),
    (rf"({W}) 看到了，等电脑空一点再回（(.+)）", "{1} saw it and will reply later ({t2})"),
    (rf"({W}) 看到了，等电脑空一点再回", "{1} saw it and will reply later"),
    (rf"({W}) 等一下就来看", "{1} will come and read it soon"),
    (rf"({W}) 在聚会，散了就来看", "{1} is at a meetup and will come after"),
    (rf"({W}) 在忙，便条先给他留着", "{1} is busy. The note will wait"),
    (rf"({W}) 在等你处理请求，便条先留着", "{1} is waiting for you. The note will wait"),
    (rf"({W}) 不在，回来再看", "{1} is away and will read it later"),
    (r"(\d+) 张便条", "{n1:note|notes}"),
    (rf"写给 (大家|{W})", "To {t1}"),
    (rf"({W}) 留的条", "From {1}"),
    (r"Muse 的早报", "Muse's briefing"),
    # 陪读
    (r"看了 (\d+) 分钟，也算数。", "{1} min, and it counts."),
    (r"看完了 (\d+) 分钟，歇 (\d+) 分钟再来。", "{1} minutes done. Rest for {2} first."),
    (r"共 (\d+) 分钟，(\d\d:\d\d) 结束", "{1} min in all, ends {2}"),
    (r"([^·]+) · 还剩 (\d+) 分钟", "{t1} · {2} min left"),
    # 客厅
    (rf"({L}) 陪你坐着", "With you: {l1}"),
    (rf"({L}) (在忙|不在|在等你处理请求)，(.+)", "{l1} {k2}, {t3}"),
    (rf"({L}) (在忙|不在|在等你处理请求)", "{l1} {k2}"),
    (rf"({W}(?:、{W})* 和 {W})", "{l1}"),
    (rf"({W}) 忙去了。", "{1} went back to work."),
    (rf"({W}) 先回去了。", "{1} went home."),
    (rf"({W}) 没在这儿，先忙着呢。", "{1} is not here, still busy."),
    (rf"({W}) 没在这儿，先听听别人怎么说。", "{1} is not here. Someone else will answer."),
    (r"(.+)，这句是写好的回答。", "{t1}. That was a ready-made reply."),
    # 拼图、薄荷、合照
    (r"《([^《》]+)》拼完了，挂在客厅墙上(?:。)?", "{t1} is finished and hangs in the lounge."),
    (r"采了一把薄荷，泡了第 (\d+) 壶茶(?:。)?", "Picked some mint for tea. Pots so far: {1}."),
    (r"第 (\d+) 幅 · (.+)", "No. {1} · {t2}"),
    (r"第 (\d+) 幅", "No. {1}"),
    (r"(\d+) / (\d+) 块", "{1} / {2} pieces"),
    (rf"({W}) (\d+) 场", "{1} {2}×"),
    (r"\s*([^。]+?)拼完，一共 (\d+) 场。", "Finished {d1} after {n2:session|sessions}."),
    (rf"上次是([^，]+)，({L}) 拼上了 (\d+) 块。", "Last time: {d1}. {l2} added {n3:piece|pieces}."),
    (r"搬上窗台第 (\d+) 天，采过 (\d+) 次", "Day {1} on the sill, picked {2}×"),
    (r"搬上窗台第 (\d+) 天", "Day {1} on the sill"),
    (r"(\d+) 天没浇水，叶子蔫了。浇了水就会缓过来。", "No water for {n1:day|days}, so it is drooping. Water will bring it back."),
    (r"天天有人浇的话，再过 (\d+) 天左右换下一个样子。你浇过的那天长得快一点。", "With daily water it changes in about {n1:day|days}. It grows faster on days you water it."),
    (rf"上次采是([^，]+)，({L}) 泡了茶。采过以后剪回小苗，再从头长。", "Last picked {d1}, tea by {l2}. It was cut back and grows again."),
    (r"(\d+) 张 · 第 (\d+) / (\d+) 页 · 最多留 60 张", "{n1:photo|photos} · page {2} / {3} · keeps 60"),
    # 抽问
    (r"练过 (\d+) 张", "{1} practiced"),
    (r"(\d+) 张到日子了。一轮先练 (\d+) 张。", "{n1:card|cards} due, {2} per round."),
    (r"(\d+) 张到日子了。", "{n1:card|cards} due."),
    (r"今天没有到日子的。下一批是 (\d+月\d+日)，(\d+) 张。", "None due today. Next: {d1}, {n2:card|cards}."),
    (r"(\d+) 张忘过，还没连着记住三次。", "{n1:card|cards} forgotten before."),
    (r"(\d+) 本，另有 (\d+) 本打不开", "{n1:book|books}, {2} cannot be opened"),
    (r"(\d+) 本", "{n1:book|books}"),
    (r"(\d+) 张卡，练过 (\d+) 张", "{n1:card|cards}, {2} practiced"),
    (r"(\d+) 张卡", "{n1:card|cards}"),
    (r"第 (\d+) 张，共 (\d+) 张", "Card {1} of {2}"),
    (r"忘过 (\d+) 次", "forgotten {1}×"),
    (r"(\d+) 天后再问", "again in {n1:day|days}"),
    (r"还有 (\d+) 张", "{1} more"),
    (r"(「.+」)讲的是什么？", "What does {q1} mean?"),
    (r"主人，这轮 (\d+) 张全记得。", "You got all {1} this round."),
    (r"主人，这轮练了 (\d+) 张，(\d+) 张记得。", "This round: {n1:card|cards}, {2} remembered."),
    (r"(「[^。！]+」)等 (\d+) 张又忘了，明天我再拿出来问。", "Forgot {q1} and others again, {2} in all. I will ask again tomorrow."),
    (r"(「[^。！]+」)等 (\d+) 张忘了，明天我再拿出来问。", "Forgot {q1} and others, {2} in all. I will ask again tomorrow."),
    (r"(「[^。！]+」)又忘了，明天我再拿出来问。", "Forgot {q1} again. I will ask tomorrow."),
    (r"(「[^。！]+」)忘了，明天我再拿出来问。", "Forgot {q1}. I will ask tomorrow."),
    (r"(\d+) 张还模糊，明天再问一次。", "Unsure on {1}. I will ask again tomorrow."),
    (r"还有 (\d+) 张模糊的，也放到明天。", "Unsure on {1} more, also for tomorrow."),
    (r"剩下 (\d+) 张，想练随时叫我。", "{1} left whenever you like."),
    # 书架
    (r"(\d+) 步", "{n1:step|steps}"),
    (r"(\d+) 字", "{n1:character|characters}"),
    (r"这份有 (\d+) 字，超过 30 万字，请拆开再放。", "This has {1} characters, over 300,000. Split it first."),
    (r"已导出(成品|每一步原文|成果验收)：(.+)", "Exported {t1}: {2}"),
    (r"删掉《(.+)》？", "Delete “{1}”?"),
    (r"已删除《(.+)》。", "“{1}” deleted."),
    (r"读好了，(\d+) 字。(?:(.+?) ?。)?看一眼，再点「存进书架」。", "Read {1} characters. Check them, then choose Save."),
    (r"提醒：(.+)", "Note: {t1}"),
    # 剧场
    (r"换好了。这部从第 1 集放起。", "Switched. It starts at Ep 1."),
    (r"换好了。这部接着上次往下放。", "Switched. It goes on from last time."),
    (r"看到第 (\d+) 集", "up to Ep {1}"),
    (r"现在放第 (\d+) 集", "Play Ep {1} now"),
    (r"重温第 (\d+) 集", "Replay Ep {1}"),
    (r"回到(《[^《》]+》)", "Back to {t1}"),
    (rf"正在放({EP})（重温）", "Replaying {t1}"),
    (rf"正在放({EP})", "Now showing: {t1}"),
    (rf"今天放过了：({EP})", "Shown today: {t1}"),
    (rf"今晚放({EP})", "Tonight: {t1}"),
    (rf"今晚重温({EP})", "Tonight, again: {t1}"),
    (rf"下一个晚上放({EP})。", "Next evening: {t1}."),
    (rf"(\d+/\d+) ({DAY})", "{d2} {1}"),
    # 周报
    (rf"(?:这周小屋聚了|翻了翻日志，这周一共聚了|这一周大家碰头) (\d+) [回次]，光?({DAY})(?:最热闹，有|就有|那天占了) (\d+) [回次]。", "{n1:meetup|meetups} this week, {3} of them on {d2}."),
    (rf"(\d+) 场聚会都记下了，({DAY})最多，(\d+) 场。", "{n1:meetup|meetups} this week, {3} of them on {d2}."),
    (r"这周小屋聚了 (\d+) 回。", "{n1:meetup|meetups} this week."),
    (r"这周不算热闹，聚了 (\d+) 次。", "A quiet week with {n1:meetup|meetups}."),
    (r"这周的聚会一共 (\d+) 场。", "{n1:meetup|meetups} in all this week."),
    (r"最常做的是([^，]+)，(\d+) 回。", "Most often: {t1}, {n2:time|times}."),
    (r"数下来，([^，]+)次数最多，有 (\d+) 回。", "Top of the list: {t1}, {n2:time|times}."),
    (r"要说大家爱做什么，([^，]+)排第一，(\d+) 回。", "The favorite: {t1}, {n2:time|times}."),
    (r"([^，]+?)凑在一起最多，(\d+) 回。", "Most time together: {l1}, {n2:time|times}."),
    (r"最常同场的是([^，]+)，(\d+) 回。", "Most often together: {l1}, {n2:time|times}."),
    (r"([^，]+?)碰面 (\d+) 回，比谁都多。", "{l1} met {n2:time|times}, more than any other pair."),
    (r"一起出现最多的是([^，]+)，(\d+) 回。", "Seen together most: {l1}, {n2:time|times}."),
    (r"([^，]+?)露面最勤，(\d+) 场都在。", "{l1} came most, to {n2:meetup|meetups}."),
    (r"出场最多的是([^，]+)，(\d+) 场。", "Most present: {l1}, at {n2:meetup|meetups}."),
    (r"([^，]+?)来得最多，一共 (\d+) 场。", "{l1} came to the most, {2} in all."),
    (r"话最少的是([^，]+)，一周说了 (\d+) 句。", "The quietest was {l1}, with {n2:line|lines}."),
    (r"([^，]+?)说得最少，(\d+) 句。", "{l1} said the least, {n2:line|lines}."),
    (r"([^，]+?)话不多，这周 (\d+) 句。", "{l1} was quiet, with {n2:line|lines} this week."),
    (rf"({DAY}(?: \d\d:\d\d)?)", "{d1}"),
    (rf"({DAY} \d\d:\d\d)，(.+)", "{d1}, {t2}"),
    (rf"(「.+」) ({W})，({DAY} \d\d:\d\d)，(.+)", "{q1} {2}, {d3}, {t4}"),
    (rf"({W})：(\d+) 场，(\d+) 句", "{1}: {n2:meetup|meetups}, {n3:line|lines}"),
    (r"(\d+) 场 (\d+) 句", "{n1:meetup|meetups}, {n2:line|lines}"),
    (r"小屋周报 · (\d+) 年 (.+)", "Weekly report · {2} {1}"),
    (r"(奇遇|剧场|拼图|薄荷|合照|陪读|抽问|书架|便条|短剧)：\s?(.+)", "{t1}: {t2}"),
    (r"下周：\s?(.+)", "Next week: {t1}"),
    (rf"(\d+ 节课，.+?|{DAY}(?: \d\d:\d\d)? 截止.*?)；(.+)", "{t1}; {t2}"),
    (rf"(\d+) 节课，第一节是({DAY}(?: \d\d:\d\d)?) 的 (.+)", "{n1:class|classes}, first {d2}: {3}"),
    (rf"(\d+) 节课，第一节是({DAY}(?: \d\d:\d\d)?)", "{n1:class|classes}, first {d2}"),
    (rf"({DAY}(?: \d\d:\d\d)?) 截止：(.+)", "Due {d1}: {2}"),
    (rf"({DAY}(?: \d\d:\d\d)?) 截止", "Due {d1}"),
    (r"(\d+) 回，最近是(.+)", "{1} this week, latest: {2}"),
    (r"最近是(.+)", "latest: {1}"),
    (r"拼完了((?:《[^《》]+》)+)", "Finished {t1}"),
    (r"《([^《》]+)》((?:《[^《》]+》)+)", "{t1}, {t2}"),
    (r"(《[^《》]+》)看到第 (\d+) 集", "{t1}, up to Ep {2}"),
    (r"拼了 (\d+) 场，(第 \d+ 幅|《[^《》]+》)到 (\d+) / (\d+) 块", "{n1:session|sessions}, {t2} at {3} / {4} pieces"),
    (r"采了 (\d+) 次泡茶，剪回去再长", "Picked {1}× for tea, growing again"),
    (r"第 (\d+) 天，(.+)", "Day {1}, {t2}"),
    (r"拍了 (\d+) 张，在相册里", "{n1:new photo|new photos} in the album"),
    (r"陪你看了 (.+)", "Read with you for {t1}"),
    (r"(\d+) 小时 (\d+) 分钟", "{1}h {2}m"),
    (r"练了 (\d+) 张卡，记得 (\d+) 张", "{n1:card|cards} practiced, {2} remembered"),
    (r"新到 (\d+) 本：(.+)", "{n1:new book|new books}: {q2}"),
    (r"新到 (\d+) 本", "{n1:new book|new books}"),
    (r"你贴了 (\d+) 张", "{1} from you"),
    # 早报
    (r"(?:今天日程上有|今天有|先看今天：|今天还有|后面还剩) ?([^，]+)，(\d\d:\d\d) 开始(?:，别忘了)?[。！]", "Today: {t1} at {2}."),
    (r"(?:今天日程上有|今天有|先看今天：) ?([^，]+)，第一[节件] (\d\d:\d\d)(?:，别忘了)?[。！]", "Today: {t1}, first at {2}."),
    (r"(?:今天还有|后面还剩) ?([^，]+)，([下第]一[节件] \d\d:\d\d)。", "Still to come: {t1}, {t2}."),
    (r"下一[节件] (\d\d:\d\d)", "next at {1}"),
    (r"第一[节件] (\d\d:\d\d)", "first at {1}"),
    (r"(?:今天日程上有|今天要做) ?([^，]+)，(?:没写几点|几点做你来定)。", "Today: {t1}, no time given."),
    (r"(\d+) 节课和 (\d+) 件别的事", "{n1:class|classes} and {n2:other thing|other things}"),
    (r"(\d+) 节课", "{n1:class|classes}"),
    (r"(\d+) 件事", "{n1:thing|things} to do"),
    (r"(?:离最近的截止还有|最近的截止只剩) (\d+) 天(?:了，先做它)?[。！]", "{n1:day|days} until the next deadline."),
    (r"(\d+) 天后有一个截止。", "A deadline is due in {n1:day|days}."),
    (r"(?:今天有一个截止|最近的截止就是今天)((?: \d\d:\d\d)?)(?:，先做它)?[。！]", "A deadline is due today{1}."),
    (r"(?:有|今天该复习|抽问卡今天到期) (\d+) 张(?:抽问卡)?(?:该复习了|，抽空过一遍)?[。！]", "{n1:quiz card|quiz cards} to review today."),
    (rf"(?:昨晚大家看了|昨晚放到|连载昨晚演到)({EP})。", "Last night: {t1}."),
    (rf"昨晚放完了({EP})，整部演完了。", "Last night: {t1}, the final one."),
    (rf"({EP})昨晚放了，这部到此演完。", "Last night: {t1}, the final one."),
    (r"昨天大家拼完了(《[^《》]+》)。", "The {t1} puzzle was finished yesterday."),
    (r"(《[^《》]+》)拼图昨天拼完了，去看看！", "The {t1} puzzle was finished yesterday. Take a look!"),
    # 对话
    (rf"({W}) 在等你处理请求，处理完再试。", "{1} is waiting for you. Try again after that."),
    (r"(\S+) (\+\d+)", "{t1} {2}"),
)
