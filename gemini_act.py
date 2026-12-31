"""让 Gemini 小人知道反重力版（Antigravity）在做什么。

反重力版每开始一步会运行一次本文件的副本。它只记下动作种类和时间，不记对话、文件名、命令和项目，
也不改变反重力版自己的决定：永远回一个空的 {}，出错也一样。
默认不装，在「更多 → Gemini 状态与额度」里开关。
"""
import json
import os
import re
import sys
import time
import zlib

HOME = os.path.join(os.path.expanduser("~"), ".gemini")
FOLDER = os.path.join(HOME, "ai-cottage-app")
CONFIG = os.path.join(HOME, "config", "hooks.json")
NAME = "ai-cottage-app"
OWN = r"[0-9a-f]{8}\.json(\.\d+\.tmp)?"
STALE = 30 * 60  # 这么久没有新动作，就不再算在做事
KEEP = 86400
KINDS = ("write", "read", "run", "web", "help", "ask", "think", "tool")
TOOLS = {"write_file": "write", "edit_file": "write", "write_to_file": "write", "replace_file_content": "write",
         "multi_replace_file_content": "write", "read_file": "read", "view_file": "read", "list_dir": "read", "grep_search": "read",
         "find_by_name": "read", "list_resources": "read", "read_resource": "read", "run_command": "run", "command_status": "run",
         "manage_task": "run", "search_web": "web", "read_url_content": "web", "invoke_subagent": "help", "define_subagent": "help",
         "manage_subagents": "help", "send_message": "help", "ask_question": "ask"}


def kind(tool):
    tool = tool if isinstance(tool, str) else ""
    return TOOLS.get(tool) or ("web" if re.search("browser|chrome", tool.lower()) else "tool")


def load(path):
    try:
        with open(path, "rb") as f:
            r = json.loads(f.read(512))
        if (r["act"] in KINDS or r["act"] in ("done", "stop")) and all(type(r[k]) in (int, float) for k in ("since", "at")) and type(r["main"]) is bool:
            return r
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        pass


def note(event, data, now):
    """记下一步。一场对话一个文件，名字是编号的校验码。"""
    talk, root = str(data.get("conversationId") or ""), str(data.get("rootConversationId") or "")
    main = not root or root == talk
    path = os.path.join(FOLDER, "%08x.json" % zlib.crc32(talk.encode("utf-8", "replace")))
    if event == "Stop":
        if data.get("fullyIdle") is False:
            act = "run"  # 话说完了，后台的命令还没跑完
        elif not main:
            if os.path.exists(path):
                os.remove(path)
            return
        else:
            act = "stop" if data.get("error") or data.get("terminationReason") in ("ERROR", "USER_CANCELED") else "done"
        sweep(now)
    elif event == "PreToolUse":
        call = data.get("toolCall")
        act = kind(call.get("name") if isinstance(call, dict) else "")
    elif event == "PreInvocation":
        act = "think"
    else:
        return
    old = load(path)
    since = old["since"] if old and old["act"] in KINDS and 0 <= now - old["at"] < STALE else now
    tmp = "%s.%d.tmp" % (path, os.getpid())
    with open(tmp, "w", encoding="ascii") as f:
        json.dump({"act": act, "since": since, "at": now, "main": main}, f)
    try:
        os.replace(tmp, path)
    except OSError:  # 小屋正好在读，这一步就不记了
        os.remove(tmp)


def sweep(now):
    """清掉自己留下的旧记录。"""
    for e in os.scandir(FOLDER):
        if re.fullmatch(OWN, e.name) and now - e.stat().st_mtime > KEEP:
            os.remove(e.path)


def sample(now):
    """(状态, 动作, 从什么时候开始, 上次做完的时间)。没装或没在做事时，状态是空的。"""
    try:
        names = [n for n in os.listdir(FOLDER) if re.fullmatch(r"[0-9a-f]{8}\.json", n)]
    except OSError:
        return "", "", 0, 0
    rows = [r for r in (load(os.path.join(FOLDER, n)) for n in names) if r and r["at"] <= now + 5]
    done = max((r["at"] for r in rows if r["act"] == "done"), default=0)
    live = [r for r in rows if r["act"] in KINDS and now - r["at"] < STALE]
    if not live:
        return "", "", 0, done
    ask = [r for r in live if r["act"] == "ask"]
    r = max(ask or live, key=lambda r: r["at"])
    return ("waiting" if ask else "busy"), r["act"], (r["at"] if ask else r["since"]), done


# ---------- 装上和拆掉 ----------

def config():
    """反重力版现有的钩子。读不懂就停下，不去覆盖。"""
    if not os.path.exists(CONFIG):
        return {}
    with open(CONFIG, encoding="utf-8-sig") as f:
        text = f.read()
    data = json.loads(text) if text.strip() else {}
    if not isinstance(data, dict):
        raise ValueError("hooks.json 不是认识的格式，没有改动")
    return data


def save(data):
    tmp = CONFIG + ".ai-cottage-app.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, CONFIG)


def plain(path):
    """命令里的路径尽量不带空格。Windows 的短文件名没有空格，拿不到时才加引号。"""
    if " " not in path:
        return path
    import ctypes
    buf = ctypes.create_unicode_buffer(600)
    if ctypes.WinDLL("kernel32").GetShortPathNameW(path, buf, 600) and " " not in buf.value:
        return buf.value
    return '"%s"' % path


UTF8_HEADER = b"@chcp 65001 >nul\r\n"


def script(python):
    """真正的命令写在 .cmd 里，程序文件夹带空格也不会断开。小屋被删掉了也照样回 {}。"""
    python = python.replace("%", "%%")
    header = b'' if python.isascii() else UTF8_HEADER
    return header + f'@if exist "{python}" ("{python}" -I -S -B "%~dp0hook.py" %1) else echo {{}}\r\n'.encode("utf-8")


def installed():
    try:
        return NAME in config() and os.path.isfile(os.path.join(FOLDER, "hook.cmd"))
    except (OSError, ValueError):
        return False


def mine(python=None):
    """装着的是不是这一份小屋。电脑上可能不止一份。"""
    try:
        with open(os.path.join(FOLDER, "hook.cmd"), "rb") as f:
            return f.read(2000).lower() == script(python or sys.executable).lower()
    except (OSError, UnicodeError):
        return False


def refresh():
    """程序换了位置或更新过，把装着的那份跟上。没装就什么都不做。"""
    if not installed():
        return
    with open(os.path.join(FOLDER, "hook.cmd"), "rb") as f:
        raw = f.read(2000)
        text = raw[len(UTF8_HEADER):].decode("utf-8") if raw.startswith(UTF8_HEADER) else raw.decode("oem")
        python = (re.match('@if exist "([^"]+)"', text) or ["", ""])[1].replace("%%", "%")
    with open(__file__, "rb") as new, open(os.path.join(FOLDER, "hook.py"), "rb") as old:
        same = new.read() == old.read()
    if not os.path.isfile(python) or mine() and not same:
        install()


def install(python=None):
    import shutil
    python = python or sys.executable
    text = script(python)
    data = config()
    os.makedirs(FOLDER, exist_ok=True)
    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
    hook = os.path.join(FOLDER, "hook.py")
    shutil.copyfile(os.path.abspath(__file__), hook)
    with open(os.path.join(FOLDER, "hook.cmd"), "wb") as f:
        f.write(text)
    run = lambda event: {"type": "command", "command": f"{plain(os.path.join(FOLDER, 'hook.cmd'))} {event}", "timeout": 5}
    data[NAME] = {"PreInvocation": [run("PreInvocation")], "PreToolUse": [{"matcher": "*", "hooks": [run("PreToolUse")]}], "Stop": [run("Stop")]}
    save(data)


def remove():
    """只拆自己的那一项和自己的文件，别的钩子不动。"""
    data = config()
    if data.pop(NAME, None) is not None:
        save(data)
    if os.path.isdir(FOLDER):
        for e in list(os.scandir(FOLDER)):
            if e.name in ("hook.py", "hook.cmd") or re.fullmatch(OWN, e.name):
                os.remove(e.path)
        if not os.listdir(FOLDER):
            os.rmdir(FOLDER)


def main(event):
    global FOLDER
    FOLDER = os.path.dirname(os.path.abspath(__file__))  # 记录就写在副本旁边
    try:
        data = json.loads(sys.stdin.buffer.read())
        if isinstance(data, dict):
            note(event, data, time.time())
    except Exception:
        pass  # 小屋的事不能耽误反重力版
    finally:
        print("{}")


if __name__ == "__main__":
    order = sys.argv[1] if len(sys.argv) == 2 else ""
    if order in ("PreInvocation", "PreToolUse", "Stop"):
        main(order)
    elif order == "remove" and mine():  # 卸载程序时用，只拆这一份装的
        remove()
