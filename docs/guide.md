# AI Cottage guide

[Home](../README.md) · [简体中文](guide.zh-CN.md)

## Move in

Press **Ctrl+K** in the main window and type **My room**. Quick find also lists the four residents, activities such as brewing coffee, and switches such as Sound. The mini window has the same button in its title bar. Press Enter to sit at the window, read or leave a desk note. Search for **Gifts**, **Bonds** or **Invites** to spend time with the others.

| [Quick find](media/quick-en.png) | [My room](media/myroom-en.png) |
| :---: | :---: |
| ![Find an activity or tool by name](media/quick-en.png) | ![A desk, bed, bookcase and lamp overlooking the river](media/myroom-en.png) |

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
| [![Decorating](media/studio-en.png)](media/studio-en.png) | [![Chat window](media/chat-en.png)](media/chat-en.png) | [![Mini window](media/mini-en.png)](media/mini-en.png) |

## What you can do

| Feature | How it works |
| --- | --- |
| Check AI usage | Optional. Reads local Claude, Codex and Muse records. Codex figures update after each reply. With the Claude desktop app installed, the cottage checks Claude's quota by itself and estimates in between. You add the weekly reset time once. Without the app, copy the numbers from Claude's usage page. Gemini's quota is a separate switch and needs Google's `agy` tool. |
| Things to do together | Sit in the lounge and talk, watch a series, build a puzzle, water the mint, leave notes, meet small surprises, decorate. No account needed. |
| Focus and study | Focus sessions, notes, a book shelf, practice cards and a calendar snapshot you import yourself. |
| Give the team a task | Off by default. Preview the task and sources, choose who writes, then confirm each job. Finished work gets a free local check. If it finds errors, you can approve one revision by Claude. |

## Install

Find the Windows builds under **Assets** in the [v0.5.4 Beta release](https://github.com/longlook2/AI-Cottage/releases/tag/v0.5.4-beta).

Most people want the installer. The beta is not code-signed, so Windows may stop it. See [what to do](#if-windows-stops-it) below.

- **Installer**: open `AI-Cottage-v0.5.4-beta-setup.exe`. It installs for the current user, includes Python, and adds desktop and Start menu shortcuts. See the [Windows guide](../windows/README.md).
- **Portable**: extract `AI-Cottage-v0.5.4-beta-win-x64.zip` to a new writable folder and open Start.cmd. Saves stay in that folder.
- **Source**: with 64-bit Python 3.14 and Tcl/Tk, open Start.cmd or run `python open.pyw`.

### If Windows stops it

The first time you run it, Windows may say "Windows protected your PC" and show an unknown publisher. The usual reason is that the file is unsigned and new to Windows. That alone does not mean it is safe, so check it first.

1. Download only from this repository's Releases page.
2. Open PowerShell in your downloads folder, run `Get-FileHash .\AI-Cottage-v0.5.4-beta-setup.exe` and compare the result with its line in SHA256SUMS.txt. If they differ, delete the file.
3. If both are right and you trust this project, choose **More info**, then **Run anyway**.

Stop if Windows says it found a virus or a threat, or if there is no **Run anyway**. Never turn off Windows protection to install the cottage. A matching checksum shows the download is intact. It does not prove who made it.

No release is signed yet. The [Code signing policy](../CODE_SIGNING.md) says how signing will work.

### First launch

Six short pages say what the cottage is for, how to read status and quota, who lives here, what there is to do and how it helps with work. You can skip them.

[![The first page of the introduction](media/intro-en.png)](media/intro-en.png)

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

![Pixel skylines of eight cities](media/cities.png)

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

Saves are in `%LOCALAPPDATA%\AI-Cottage\profile` and backups are beside them. Team tasks send the content you select to the services you choose and may use quota or cost money. The Muse budget covers only what the cottage itself sends. Read [Privacy](../PRIVACY.md) and [Security](../SECURITY.md) before connecting an account.

## Development

Run `python -m tests` on Windows. Tests use temporary folders and simulated replies. See [Contributing](../CONTRIBUTING.md), the [Chinese manual](说明.md) and the [changelog](../CHANGELOG.md).

This is an independent project. Provider names identify integrations and belong to their owners. Model weights, CUDA tools, optional PDF components and accounts are separate and have their own terms.
