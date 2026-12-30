<div align="center">
<img src="docs/media/banner.png" alt="Four pixel residents and a cat on a deck by the Thames, with London at night behind them">

# AI Cottage · AI 小屋

**See whether Claude and Codex are busy or waiting for you, and how much quota is left, without switching windows. Four pixel residents live here and keep you company.**

Windows x64 · v0.5.1 Beta · [MIT](LICENSE) · [简体中文](README.zh-CN.md)

<img width="860" src="docs/media/cottage-en.png" alt="A London cottage with four desks, a shared lounge, the owner's avatar and two activity cards">

*Activity and usage figures are simulated.* [Monitor close-up](docs/media/workbench-en.gif) · [Movie night](docs/media/movie-en.gif) · [Release notes](docs/release-v0.5.1-beta.md)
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

## Install

Look under **Assets** for this version in GitHub Releases.

Most people want the installer. The beta is not code-signed, so Windows may stop it. See [what to do](#if-windows-stops-it) below.

- **Installer**: open `AI-Cottage-v0.5.1-beta-setup.exe`. It installs for the current user, includes Python, and adds desktop and Start menu shortcuts. See the [Windows guide](windows/README.md).
- **Portable**: extract `AI-Cottage-v0.5.1-beta-win-x64.zip` to a new writable folder and open Start.cmd. Saves stay in that folder.
- **Source**: with 64-bit Python 3.14 and Tcl/Tk, open Start.cmd or run `python open.pyw`.

### If Windows stops it

The first time you run it, Windows may say "Windows protected your PC".

1. Check the file first. Open PowerShell in your downloads folder, run `Get-FileHash .\AI-Cottage-v0.5.1-beta-setup.exe` and compare the result with its line in SHA256SUMS.txt.
2. A matching hash does not identify the publisher. This beta is unsigned. Stop if the source is uncertain, the checksum differs or Windows blocks the installer. Leave Windows protection enabled.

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
| Beta 0.3.0 to 0.5.0, or Alpha 0.1.0 or 0.1.1 | Run the new setup. It uses the same saves. |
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
