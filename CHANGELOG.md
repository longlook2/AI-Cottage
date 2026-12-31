# Changelog

## v0.5.4-beta

- Grouped the Python modules into nine packages under src. Source, installed and portable builds share the same imports. Save locations and formats are unchanged.
- Kept all six GIFs in the English and Chinese READMEs and moved detailed instructions into the [English](docs/guide.md) and [Chinese](docs/guide.zh-CN.md) guides.
- Added checks for dynamic modules and legacy files left by a portable upgrade.

## v0.5.3-beta

- The first visit no longer freezes. Opening Team or another window soon after the introduction could stop the cottage for more than 40 seconds, because the introduction's pictures were cleared in a background thread.
- The install guide says what to do when Windows does not recognise the unsigned installer, and when to stop.
- The Chinese settings page and web page now say that stories and dialogue follow the interface language.
- In Muse's tour, punctuation no longer wraps onto a line of its own.
- The installer, launcher and approval checker now show the product name and version in their file properties.
- A [code signing policy](CODE_SIGNING.md) says how releases will be signed. No release is signed yet.

## v0.5.2-beta

- Keep the pixel room clear of the controls on small screens and give localized quota labels and lounge buttons more space.
- Support Unicode installation paths in Windows shortcuts and the Gemini activity hook.
- Test animation preferences and first-run city selection independently of the Windows runner settings.
- Read the complete English guide first, followed by Simplified Chinese.

## v0.5.1-beta

- Gemini is online while Antigravity or the Gemini desktop app is open, and has a room, card and portrait the same size as Claude and Codex.
- New window, **More → Gemini activity and quota**, with two switches that start off. One shows what Antigravity is doing, step by step, through its official hooks. The other shows the Gemini quota left, using Google's own `agy` tool. No chats, file names, prompts or sign-in details are read.
- The floating bar now has two rows with four equal portraits. It shows quota for Claude, Codex and Gemini, and the month's budget for Muse.
- Stories and dialogue now come in all seven languages. Speech bubbles, episodes, moments, plans, notes and memories follow the interface language, and saves switch back and forth without loss. Talk to a resident in any of the seven and they answer in the one you chose.
- Replies in other languages were tried with the real local model and rebuilt around what it got wrong. In English the 4B model also rewords scenes between residents.
- The detailed result check report now follows the interface language on screen, when copied and in exports.
- Quick find lists the four residents, activities and common switches. Anyone waiting for you comes first. The mini window has a Quick find button in its title bar.
- Muse's tour now covers every button at the top of the window. In the first five you do something real: search for coffee and watch who makes it, start a chat and find it in their memories, look through sample classes and deadlines, plan a sample task without sending it, and drag an ornament to a new spot. Samples clear themselves. The tour then tries pinning and folding the mini window, and ends with a rehearsal of someone waiting for you and the small sofa.
- Planner shows how to bring in a Notion schedule in three steps: copy a prompt for your AI, choose the file it makes, and see it at once. The file is checked first and the old schedule is kept.
- During the tour everything except the button to click is greyed out. Back returns to the previous step, and the guide card no longer slips behind the cottage window.
- Choices in the More, Language and right-click menus work again. The menu was removed before Windows reported which item was chosen, so nothing happened.
- New windows keep clear of the buttons at the top, and text fields light up when you can type in them.
- Claude quota checks itself when the Claude desktop app is installed. The cottage reads the percentages the app keeps on your PC, works out the 5-hour reset and estimates in between. Add the weekly reset time once.
- The Language button works again. It has failed to open since v0.3.3. It now sits next to More.
- Source copies can build the approval checker with one click.
- A local model that is already in place is used from the first visit. The first-run pages used to switch it off without saying so.
- The cottage opens with the room already drawn. A new save used to show an empty window while it read all your old usage records. Reading now continues in the background, with progress on the cards.
- The introduction now covers Gemini too: a third example card, a clearer label on the usage switch, and a line in Muse's tour showing where its two switches are.
- [Upgrade notes](docs/release-v0.5.1-beta.md)

开着反重力版（Antigravity）或 Gemini 桌面版，Gemini 就在线，书房、卡片和头像与 Claude、Codex 一样大。「更多 → Gemini 状态与额度」里有两个默认关闭的开关：一个通过官方钩子显示反重力版每一步在做什么，一个通过官方工具 `agy` 显示剩余额度。不读对话、文件名、提示词和登录信息。悬浮条改成两行，四个头像一样大。

新手引导也讲到 Gemini 了：多了一张示例卡，用量开关写明也管它，带路时会说两个开关在哪。

点「进入小屋」后不再黑屏。以前要等旧的用量记录全部读完才画屋子，现在屋子先出来，记录在后台读，卡片上看得到进度。

剧情和对白有了七种语言。气泡、连载、奇遇、约定、便条和记忆都跟着界面语言换，存档不受影响。你用哪种语言说话，伙伴都能接上，用你选的语言回答。外文回话拿真的本地模型逐句试过再改，英文界面里伙伴之间的聚会也会换说法。验收报告的明细跟着界面语言走。装了 Claude 桌面版，Claude 额度会自动核对，每周重置时间填一次就行。快捷入口能找到四位伙伴、活动和常用开关，在等你的人排最前。小窗顶栏加了入口。引导会带着把顶栏每个按钮点一遍，前五个真的用一次：搜咖啡看谁去冲，听四个人聊一段再到记忆里找到它，看示例课表，排一次不派单的示例任务，拖一件摆设。示例练完自动清掉。接着试小窗的固定和收起，最后演习一次有人在等你。码头手账能照三步导入 Notion 日程。引导时周围压成灰色，只亮着要点的按钮，能退回上一步。「更多」、换语言和右键菜单以前选了没反应，已修好。「切换语言」从 v0.3.3 起一直点不开，也修好了，并挪到「更多」前面。新窗口不再压着顶上那排按钮。源码版能一键生成审批检查程序。本地模型已经放好的，第一次进屋就会用上，以前会被悄悄关掉。

## v0.5.0-beta

- Move around the cottage with your own avatar. Visit your room, keep a desk note, greet friends, exchange gifts and respond to invitations.
- Find activities, focus tools and backups with Ctrl+K. The More menu groups activities and previews separately.
- Open a resident card, join an active conversation or bring a waiting app forward. The Windows taskbar badge tracks real waits.
- Reduce font measurements for long labels and release Windows COM resources after updating the badge.
- Retain previous four-desk artwork, city selection and seven interface languages. New messages may fall back to English.
- [Upgrade notes and known limits](docs/release-v0.5.0-beta.md)

## v0.4.1-beta

- Four residents, four outfits: Claude in terracotta, Codex in green, Muse in blue and Gemini in violet. Rooms, beds, cards, names and screens now match the clothes.
- Chairs and keyboard lights follow the same colours. The keyboard lights up when someone sits down.
- Each desk has a keepsake: a fox, a robot, a pen pot and a little Saturn. They move gently on mains power and stay still on battery or in static mode.
- Meetups look back over a week before repeating a subject. Past events and discoveries have their own titles. Crude lines are filtered out.

四人换上新配色，房间、床、卡片、对白名字和电脑特写都跟上。椅子和键盘灯同色，入座亮灯。桌上多了小狐狸、机器人、彩笔筒和土星仪，插电时会轻轻动。聚会按一周的记录轮换话题，往事和奇遇有自己的标题，不雅的话会被拦下。

## v0.4.0-beta

- Hover over four new workstations for animated close-ups. Badges follow residents and indicate waiting and sleep. No screen capture or extra AI calls.
- Vary group activities and invitation wording. Keep scheduled meetings and manual choices.
- Separate cached images by zoom level, track their area incrementally and avoid repeated setup callbacks.
- Clarify the optional first-run settings in all seven languages. Disable weather for My city.
- Check the installer, portable ZIP, source ZIP and checksums as a set. Test portable upgrades with sample saves.

四款工作台可悬停放大，伙伴有专属徽章。减少自动聚会和邀约的重复，修复跨倍率图片缓存和反复翻页留下的监听。首次设置支持一键取消三项可选功能。打包验收增加便携覆盖升级与三个文件的一致性检查。

## v0.3.6-beta

- First launch opens with a six-page introduction: what the cottage is for, how to read status and quota, who lives here, what there is to do, how it helps with work, then your city and three switches. You can skip it. People with existing saves go straight to the last page.
- Muse's tour has five steps, on the real window: the cards, the small sofa, decorating, the mini window and the guide. Clicking what she points at counts as done. More → Replay intro shows it all again.
- You can type in your Claude quota from the official usage page, from the Claude card or the More menu. Before, this needed a command.
- Usage reading, approval alerts, language and city now apply at once. Usage and alerts used to need a restart.
- All seven languages cover every window. Korean, Spanish, French and German used to show English in the smaller ones. Only the chosen language is loaded.
- About a quarter less memory with the window open, and a quicker start.
- The London view is now simply called London. Saves with the old name are moved over, and the weather is for central London.
- Fixes: the Muse card no longer fails when there are no records yet, long labels on the floating bar no longer cover the portraits, and the 30-day table says so when it is empty.
- New screenshots and a new recording, made with sample numbers.

## v0.3.5-beta

- Residents walk side-on with an eight-frame step, start and stop gently, and take corners in a small curve. Standing and seated residents breathe, blink and look around, each at their own pace.
- The cat walks on four legs, swings its tail, twitches its ears and breathes in its sleep.
- The river ripples, clouds drift by day, distant windows switch on and off at night, and rain and snow show in the lounge window.
- On battery the cottage draws fewer frames, as before. With Windows animation effects off, nobody walks and the background stays still.
- Backups now include the encrypted quiz cards and review progress stored beside the books. Create a fresh backup after updating.

## v0.3.4-beta

- First launch is one short page with a single Enter button. The local model page and the Muse budget moved to setup, and usage reading comes first for people who use Claude or Codex.
- The first page opens in the Windows display language, or English if the cottage does not have it. Languages already chosen are kept.
- Muse shows new users around in three short steps: the seat in the lounge, decorating, and the mini window. It appears once and can be skipped. People with existing saves do not see it.
- The tip about sitting down pointed at the big sofa, which does something else. It now names the small sofa.
- The guides explain what to do when Windows stops the unsigned installer.
- The first window shows the cottage icon.

## v0.3.3-beta

- The view follows your city. 17 cities have their own skyline, and the clock, weather and holidays follow too. New users get a suggestion from the Windows time zone and region, with nothing sent online. Saved cities are kept.
- My city, for everywhere else: it uses this PC's clock and has no weather.
- Daylight saving now works in European, North American and Australian cities.
- Changing city applies at once. Lines and holidays that only fit London or the UK stay there.
- A 中 / EN button in the big window switches language straight away.
- With usage reading off, the cards suggest things to try and link to setup. They used to say Codex was not found.
- Setup opened from the cottage is titled Settings and has Save and Cancel buttons.
- In a new cottage, the first get-together starts within seconds.

## v0.3.2-beta

- Japanese covers every window, like Chinese and English. The smaller windows used to show English there.
- Japanese text now uses its own quotation marks, weekday names and spacing between sentences.
- Korean, Spanish, French and German still show English for most text in the smaller windows.

Known limits are the same as v0.3.1-beta. No native speaker has reviewed the Japanese text.

## v0.3.1-beta

- English covers every window. Decorating, the album, books, quiz, notes, focus, theater, shared projects, backup, the guide and the weekly page used to be mostly Chinese.
- In Japanese, Korean, Spanish, French and German the new text appears in English, one whole sentence at a time.
- Labels that share a line with a button or another label now make room for longer text. This also fixes overlaps in the Korean, French and German windows.
- Banners, a social preview image, release notes, and English screenshots with a recording for the English README.

Known limits are the same as v0.3.0-beta. Stories, dialogue, the residents' notes and the detailed result check report are in Chinese.

## v0.3.0-beta

Brings the Alpha and Beta lines together as one version.

- License is now MIT. Beta 0.1.0 to 0.2.0 were released under GPL-3.0-only, and copies already received keep that license.
- One setup window for language, city, Muse budget, privacy switches and local models, in seven languages. Weather is now off by default. Usage reading and approval alerts are opt-in. People upgrading from a beta are asked again.
- One save location for installed and source copies. Saves and models from older betas are copied on first launch, and the originals are not changed.
- One-shot Claude revision after a failed result check, now in every UI language. The check reads length limits in all seven languages.
- Installer with an uninstaller, plus a portable ZIP, a source ZIP and checksums from one reviewed build.
- Restricted helper environments, and backups limited to known saves, from Alpha 0.1.1.
- Fixed: local dialogue never started in Alpha 0.1.1, because llama-completion has no `--stdin` option. The prompt now goes through a short-lived private temporary file and still never appears on the command line.

Known limits: not code-signed, five translations have no native review, dialogue and stories are in Chinese, city time zones other than the UK use fixed offsets, and command-line tools do not receive proxy variables such as HTTP_PROXY.

## v0.2.0-beta

- Seven UI languages and Team results in the chosen language.

## v0.1.1-beta

- Saves kept outside the versioned program folder.

## v0.1.0-beta

- English option, model download with verification, installer and portable ZIP.

## v0.1.1-alpha

- Use explicit environments for CLI, model, PDF, approval and launcher processes.
- Send the Qwen3 prompt over stdin. Store output grammar only in a short-lived restricted folder. No command-line fallback.
- Limit new backups to known saves, dated diaries and book IDs. Keep the active team handoff out of new ZIPs. Removing archived handoffs requires a separate confirmation.
- Check individual release filenames, common credential assignments and reviewed asset hashes. Build from clean tracked files with pinned runtime inputs.
- Test the settings entry separately for source and installed layouts. Verify the packaged interpreter against the same test suite.

## v0.1.0-alpha

Windows release candidate with a source ZIP and a separate per-user installer. The desktop UI is in Chinese.

- Four pixel residents, activities, group scenes, relationships, memories, movie dates, room decoration and compact mode.
- Offline first launch, separate user data and backup directories, seven city presets, opt-in weather and activity monitoring.
- Local study tools, agenda example and optional Qwen3, PDF/OCR and Notion integrations.
- Explicit team orders, selectable lead, optional four-person participation, usage and cache reporting, a configurable Muse spending estimate and review handback.
- Local acceptance checks and one-shot Claude repair. Repair status is checkpointed before authentication and dispatch. Ordinary orders retain the earlier storage format.
- Windows starter scripts, optional helper build, release checks and test workflow.
- Bilingual GitHub introduction, an offline interactive tour and original in-app screenshots and movie-night recording.
- Standalone Windows x64 setup with bundled Python and Tk, Start menu settings and profile-preserving uninstall.

Known limitations include client-version-dependent status detection, preset time zones, estimated charges and an unsigned installer. Models, CLI clients, cloud credentials and PDF extensions are supplied separately.
