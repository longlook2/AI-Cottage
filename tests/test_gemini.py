"""反重力版的动作怎么传到小屋。钩子真的跑起来，配置和记录都在临时文件夹。"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from src.core import app
from src.ui import dock
from src.usage import gemini_act as act
from src.usage import gemini_quota as quota
from tests.hut import Room, words
from src.i18n.translations import CJK, LANGUAGES, tr

SECRET = "不能留下的话"


def step(event, now, talk="a", root=None, **data):
    act.note(event, {"conversationId": talk, "rootConversationId": root or talk, "lastUserInput": SECRET, **data}, now)


class Notes(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="hut-act-")
        self.addCleanup(folder.cleanup)
        self.home = folder.name
        self.config = os.path.join(self.home, "config", "hooks.json")
        for p in (mock.patch.object(act, "FOLDER", os.path.join(self.home, "ai cottage")), mock.patch.object(act, "CONFIG", self.config)):
            p.start()
            self.addCleanup(p.stop)

    def test_one_turn(self):
        os.mkdir(act.FOLDER)
        self.assertEqual(act.sample(100), ("", "", 0, 0))
        step("PreInvocation", 100)
        self.assertEqual(act.sample(101), ("busy", "think", 100, 0))
        for i, (tool, want) in enumerate((("write_file", "write"), ("run_command", "run"), ("search_web", "web"), ("browser_click", "web"), ("mcp_x_y", "tool"), (None, "tool"))):
            step("PreToolUse", 110 + i, toolCall={"name": tool, "args": {"path": SECRET, "command": SECRET}})
            self.assertEqual(act.sample(120), ("busy", want, 100, 0))
        step("PreToolUse", 130, toolCall={"name": "ask_question"})
        self.assertEqual(act.sample(131), ("waiting", "ask", 130, 0))
        step("PreInvocation", 140)
        step("Stop", 150, fullyIdle=False)
        self.assertEqual(act.sample(151)[:2], ("busy", "run"))  # 后台命令还没跑完
        step("Stop", 160, fullyIdle=True, terminationReason="NO_TOOL_CALL")
        self.assertEqual(act.sample(161), ("", "", 0, 160))
        step("PreInvocation", 200)
        self.assertEqual(act.sample(201), ("busy", "think", 200, 0))  # 新的一轮重新计时
        step("Stop", 210, fullyIdle=True, terminationReason="USER_CANCELED")
        self.assertEqual(act.sample(211), ("", "", 0, 0))  # 主人叫停的不庆祝
        kept = "".join(p.read_text("ascii") for p in Path(act.FOLDER).iterdir())
        self.assertNotIn("command", kept)
        self.assertEqual(set(json.loads(kept)), {"act", "since", "at", "main"})

    def test_several_talks_and_stale(self):
        os.mkdir(act.FOLDER)
        step("PreInvocation", 100, "a")
        step("PreToolUse", 105, "b", "a", toolCall={"name": "read_file"})
        self.assertEqual(act.sample(106)[1], "read")
        step("Stop", 110, "b", "a", fullyIdle=True)  # 帮手做完，主对话还没完
        self.assertEqual(act.sample(111)[:2], ("busy", "think"))
        self.assertEqual(act.sample(100 + act.STALE)[0], "")
        for bad in (b"", b"[]", b"{", b'{"act":"x","since":1,"at":1,"main":true}', b'{"act":"run","since":"1","at":1,"main":true}'):
            Path(act.FOLDER, "0000000a.json").write_bytes(bad)
            self.assertEqual(act.sample(111)[:2], ("busy", "think"))

    def test_install_and_remove_keep_other_hooks(self):
        Path(self.config).parent.mkdir()
        other = {"别人的": {"Stop": [{"type": "command", "command": "x"}]}}
        Path(self.config).write_text(json.dumps(other), encoding="utf-8")
        act.install()
        act.install()
        data = json.loads(Path(self.config).read_text("utf-8"))
        self.assertEqual(set(data), {"别人的", act.NAME})
        command = data[act.NAME]["PreToolUse"][0]["hooks"][0]["command"]
        self.assertTrue(act.installed() and act.mine())
        for raw in (json.dumps({"conversationId": "a", "toolCall": {"name": "write_file", "args": {"content": SECRET}}}).encode(), b"bad", b""):
            r = subprocess.run(command, shell=True, input=raw, capture_output=True, timeout=30, cwd=self.home, creationflags=subprocess.CREATE_NO_WINDOW)
            self.assertEqual((r.returncode, r.stdout.strip(), r.stderr), (0, b"{}", b""))
        self.assertEqual(act.sample(time.time())[:2], ("busy", "write"))
        Path(act.FOLDER, "主人的.txt").write_text("x")
        act.remove()
        self.assertFalse(act.installed())
        self.assertEqual(json.loads(Path(self.config).read_text("utf-8")), other)
        self.assertEqual(os.listdir(act.FOLDER), ["主人的.txt"])
        Path(self.config).write_text("{坏的", encoding="utf-8")
        with self.assertRaises(ValueError):
            act.install()
        self.assertEqual(Path(self.config).read_text("utf-8"), "{坏的")


    def run_hook(self, *shell):
        command = json.loads(Path(self.config).read_text("utf-8"))[act.NAME]["PreToolUse"][0]["hooks"][0]["command"]
        raw = json.dumps({"conversationId": "a", "toolCall": {"name": "write_file"}}).encode()
        # 不开看得见的命令行窗口：电脑忙时，Windows 终端偶尔会把它提前关掉
        return subprocess.run([*shell, command] if shell else command, input=raw, capture_output=True, timeout=30, cwd=self.home,
                              creationflags=subprocess.CREATE_NO_WINDOW)

    def test_every_way_of_starting_the_hook(self):
        """安装版只有没有窗口的 pythonw。命令可能直接启动，也可能经过两种命令行。"""
        act.install(os.path.join(os.path.dirname(sys.executable), "pythonw.exe"))
        power = Path(os.environ["SystemRoot"], "System32/WindowsPowerShell/v1.0/powershell.exe")  # 干净环境的 PATH 里没有它
        for shell in ((), ("cmd", "/c"), (str(power), "-NoProfile", "-Command")):
            r = self.run_hook(*shell)
            self.assertEqual((r.returncode, r.stdout.strip()), (0, b"{}"), (shell, r.stderr))
            self.assertEqual(act.sample(time.time())[:2], ("busy", "write"), shell)
            os.remove(next(Path(act.FOLDER).glob("*.json")))

    def test_unicode_hook_path(self):
        executable = os.path.join(self.home, "小屋 🏡 100%", "pythonw.exe")
        act.install(executable)
        self.assertTrue(act.mine(executable))
        self.assertIn(executable.replace("%", "%%").encode("utf-8"), Path(act.FOLDER, "hook.cmd").read_bytes())
        self.assertEqual(self.run_hook().stdout.strip(), b"{}")
        act.refresh()
        self.assertTrue(act.mine())

    def test_a_moved_or_deleted_cottage(self):
        act.refresh()
        self.assertFalse(os.path.exists(self.config) or os.path.exists(act.FOLDER))  # 没开过就什么都不写
        gone = os.path.join(self.home, "删掉的 100% 小屋", "pythonw.exe")
        act.install(gone)
        self.assertFalse(act.mine())
        r = self.run_hook()
        self.assertEqual((r.returncode, r.stdout.strip()), (0, b"{}"))  # 不能给反重力版报错
        act.refresh()
        self.assertTrue(act.mine())
        hook = Path(act.FOLDER, "hook.py")
        hook.write_text("旧的", "utf-8")
        act.refresh()
        self.assertEqual(hook.read_bytes(), Path(act.__file__).read_bytes())
        act.install(os.path.join(os.path.dirname(sys.executable), "pythonw.exe"))  # 另一份还在用的小屋，不去抢
        before = Path(act.FOLDER, "hook.cmd").read_bytes()
        act.refresh()
        self.assertEqual(Path(act.FOLDER, "hook.cmd").read_bytes(), before)


class Switches(Room):
    def test_both_start_off_and_follow_the_owner(self):
        with mock.patch.object(quota, "ask", side_effect=AssertionError("没开也去问了")), mock.patch.object(quota, "EXE", sys.executable):
            hut = self.open(mini=False, gemini_quota="yes")
            hut.update()
            hut.show()
            self.assertIs(hut.settings["gemini_quota"], False)  # 写坏的设置不能当成同意
            self.assertFalse(act.installed() or hut.gemini_quota.job)
            self.assertIn("未开启 →", list(words(hut.ui)))
            hut.open_gemini()
        win = hut.gemini_part.win
        hut.open_gemini()
        self.assertIs(hut.gemini_part.win, win)
        win.turn_act()
        self.assertTrue(act.installed() and win.good)
        win.turn_act()
        self.assertFalse(act.installed() or os.path.exists(act.FOLDER))
        Path(act.CONFIG).write_text("{坏的", encoding="utf-8")
        win.turn_act()
        self.assertFalse(win.good)
        self.assertEqual(Path(act.CONFIG).read_text("utf-8"), "{坏的")
        win.turn_quota()
        self.assertEqual((hut.data["gemini"]["quota"], json.loads(Path(self.home, "settings.json").read_text("utf-8"))["gemini_quota"]), (quota.MISSING, True))
        self.assertIn("安装说明 ↗", list(words(win.top)))
        win.turn_quota()
        self.assertEqual(hut.data["gemini"]["quota"], quota.OFF)
        win.close()

    def test_nothing_is_asked_while_usage_reading_is_off(self):
        with mock.patch.object(quota, "ask", side_effect=AssertionError("没开也去问了")), mock.patch.object(quota, "EXE", sys.executable):
            hut = self.open(mini=False, monitor=False, gemini_quota=True)
            hut.update()
            hut.show()
            self.assertIsNone(hut.gemini_quota.job)
            hut.open_gemini()
            self.assertIn("去设置", list(words(hut.gemini_part.win.top)))

    def check_card(self, hut, code):
        left, top = hut.px(24) + 3 * hut.step, hut.cards_top()
        boxes = [(hut.ui.itemcget(i, "text"), hut.ui.bbox(i)) for i in hut.ui.find_all() if hut.ui.type(i) == "text" and hut.ui.itemcget(i, "text")]
        boxes = [(t, b) for t, b in boxes if left <= b[0] < left + hut.step - hut.px(14) and top <= b[1] < top + hut.px(236)]
        self.assertGreater(len(boxes), 8)
        for n, (t, a) in enumerate(boxes):
            for u, b in boxes[n + 1:]:
                self.assertFalse(min(a[2], b[2]) - max(a[0], b[0]) > 1 and min(a[3], b[3]) - max(a[1], b[1]) > 3, f"{code}：「{t}」和「{u}」叠在一起")

    def test_window_fits_every_language(self):
        hut = self.open(mini=False, gemini_quota=True)
        hut.update()
        for code in LANGUAGES:
            hut.settings["language"] = code
            hut.fonts.clear()
            for note in (quota.OFF, quota.MISSING, quota.SIGNED_OUT, quota.BAD, quota.BUSY):
                hut.data["gemini"]["quota"], hut.facts = note, None
                hut.show()
                shown = [t for t in words(hut.ui) if tr(hut, note) in t]
                self.assertTrue(shown, (code, note))
            for spans in ((604800,), (18000, 604800)):  # 有额度时，外文也不能叠在一起
                hut.data["gemini"]["limits"] = {"at": time.time(), "windows": [dict(span=n, used=37, reset=time.time() + 7000, guess=False) for n in spans]}
                hut.facts = None
                hut.show()
                self.check_card(hut, code)
            hut.data["gemini"]["limits"] = None
            hut.open_gemini()
            win = hut.gemini_part.win
            for message in ("", "没改成。反重力版的 hooks.json 读不懂或写不了，原文件没动。", "打开了。在反重力版里开个新对话试试，没反应就重开反重力版。"):
                win.say(message)
                text = [t for t in words(win.top) if t]
                self.assertFalse([t for t in text if t.endswith("…")], code)  # 一句都不能被截短
                if code not in ("zh", "ja"):
                    self.assertFalse([t for t in text if CJK.search(t)], code)
                self.check_layout(hut, code, win.cv)
            win.close()


class Shown(Room):
    def test_work_shows_like_claude(self):
        hut = self.open(mini=False)
        hut.update()
        front, gemini = [9], hut.house.people["gemini"]
        os.mkdir(act.FOLDER)

        def pid(_, out):
            out._obj.value = front[0]

        def look():
            alert = hut.read_gemini(time.time())
            hut.direct()
            hut.facts = None
            hut.show()
            return alert, hut.data["gemini"]["state"], hut.at_home()
        with mock.patch.object(app, "user32", SimpleNamespace(GetForegroundWindow=lambda: 1, GetWindowThreadProcessId=pid)):
            now = time.time()
            step("PreToolUse", now, toolCall={"name": "write_file"})
            self.assertEqual(look()[1], "offline")  # 反重力版没开，剩下的记录不算
            hut.records.gemini_pids = {5: "反重力"}
            self.assertEqual(look(), (False, "busy", "正在写文件"))
            self.assertEqual((gemini.state, gemini.act), ("busy", "write"))
            self.assertNotIn("gemini", hut.house.monitor_steps)
            self.assertIn("正在写文件", list(words(hut.root)))
            step("PreToolUse", now, toolCall={"name": "ask_question"})
            self.assertEqual(look(), (True, "waiting", "在等你回复"))
            self.assertEqual(look()[0], False)  # 同一次只提醒一回
            self.assertEqual(hut.callers(), ("gemini",))
            self.assertIn("Gemini", dock.waiting(hut))
            front[0] = 5
            step("Stop", time.time(), fullyIdle=True)
            self.assertEqual(look()[:2], (True, "idle"))
            self.assertGreater(gemini.cheer, time.time())
            hut.records.gemini_pids, front[0] = {5: "反重力"}, 9
            self.assertEqual(look()[:2], (False, "idle"))

    def test_old_work_is_not_celebrated_on_opening(self):
        os.mkdir(act.FOLDER)
        step("Stop", time.time() - 1, fullyIdle=True)
        hut = self.open(mini=True)
        hut.records.gemini_pids = {5: "反重力"}
        hut.update()
        self.assertEqual(hut.house.people["gemini"].cheer, 0)


class Meter(unittest.TestCase):
    NOW = 1798677600

    def test_only_gemini_rows_that_are_clear(self):
        week, five = {"remaining_fraction": .9378, "reset_time": "2027-01-04T07:50:32Z"}, {"remaining_fraction": .4, "reset_in_seconds": 7200}
        rows = quota.parse({"quota": {"gemini-weekly": week, "gemini-5h": five, "claude-weekly": {"remaining_fraction": .1}}}, self.NOW)
        self.assertEqual([(w["span"], round(w["used"], 2)) for w in rows], [(18000, 60), (604800, 6.22)])
        self.assertEqual(rows[0]["reset"], self.NOW + 7200)
        listed = [{"group": "Gemini Models", "limit": "Weekly Limit", "remaining": "81%", "resets_at": "2027-01-04T07:50:32Z"},
                  {"group": "Claude and GPT", "limit": "Five Hour Limit", "remaining": "3%"}]
        self.assertEqual([(w["span"], w["used"]) for w in quota.parse(listed, self.NOW)], [(604800, 19)])
        for odd in (None, [], "x", {"gemini-weekly": {"remaining_amount": 7}}, {"gemini-weekly": {"remaining": 0.5}}, {"gemini": {"remaining_fraction": .5}},
                    {"gemini-weekly": {"remaining_fraction": 40}}, {"weekly": {"remaining_fraction": .5}}, {"gemini-weekly": {"remaining_fraction": True}}):
            self.assertEqual(quota.parse(odd, self.NOW), [], odd)

    def test_the_real_answer(self):
        """agy 1.6.6 真正的回答，去掉了无关的部分。说明文字里提到别的额度也不能认错。"""
        def bucket(name, window, left, about):
            return {"id": name, "name": "Limit Remaining", "description": about, "window": window, "remaining_fraction": left, "reset_time": "2027-01-04T00:39:34Z"}
        raw = {"status": "SUCCESS", "response": "Gemini Models\tWeekly Limit Remaining\t93%\t2027-01-04T00:39:34Z\n", "usage": {"total_tokens": 0}, "command": {
            "name": "usage", "data": {"description": "models share a weekly limit", "groups": [
                {"name": "Gemini Models", "description": "Gemini Helium", "buckets": [bucket("a", "weekly", .9275176, "fully refresh in 6 days"), bucket("b", "5h", .5, "part of your weekly limit")]},
                {"name": "Claude and GPT", "description": "not Gemini", "buckets": [bucket("c", "weekly", .01, "Gemini is separate")]}]}}}
        self.assertEqual([(w["span"], 100 - round(w["used"])) for w in quota.parse(raw, self.NOW)], [(18000, 50), (604800, 93)])

    def test_asks_seldom_and_never_when_signed_out(self):
        asked, answer = [], {"login": (0, b""), "usage": (0, b'{"gemini-weekly": {"remaining_fraction": 0.5}}')}

        def ask(*args):
            asked.append(args[0])
            return SimpleNamespace(returncode=answer[args[0]][0], stdout=answer[args[0]][1])

        def read(now, **more):
            q.read(now, **more)
            if q.job:
                q.job.join(10)
            return q.read(now, **more)
        q, now = quota.Quota(True), time.time()
        with mock.patch.object(quota, "ask", ask):
            with mock.patch.object(quota, "EXE", "没有"):
                self.assertEqual((read(now), q.note, asked), (None, quota.MISSING, []))
            with mock.patch.object(quota, "EXE", sys.executable):
                self.assertEqual(read(now, running=True)["windows"][0]["used"], 50)
                self.assertEqual(asked, ["login", "usage"])
                read(now + 60, running=True, done=5)
                read(now + quota.OPEN - 1, running=True)
                self.assertEqual(len(asked), 2)
                read(now + quota.GAP, running=True, done=5)  # 做完一轮就再问一次
                self.assertEqual(len(asked), 4)
                answer["usage"] = 0, b"not json"
                self.assertTrue(read(now + quota.SHUT * 2 + 1)["windows"][0]["guess"])  # 没问到新的，旧的标上约等于
                self.assertEqual(q.note, quota.BAD)
                answer["login"] = 1, b""
                asked.clear()
                self.assertIsNone(read(now + quota.SHUT * 4))
                self.assertEqual((asked, q.note), (["login"], quota.SIGNED_OUT))


class Rows(Room):
    def test_quota_in_every_window(self):
        for size in (dict(mini=False), dict(mini=True, pin=True), dict(mini=True, pin=False)):
            hut = self.open(**size)
            hut.update()
            now = time.time()
            for spans in ((), (604800,), (18000, 604800)):
                hut.data["gemini"]["quota"] = quota.MISSING
                hut.data["gemini"]["limits"] = spans and {"at": now, "windows": [dict(span=n, used=37, reset=now + 7000, guess=False) for n in spans]} or None
                hut.facts = None
                hut.show()
                text = " ".join(words(hut.ui))
                self.assertEqual(text.count("63%"), len(spans), (size, spans))
                if not spans:
                    self.assertIn("暂无额度" if not hut.settings["pin"] and hut.settings["mini"] else quota.MISSING, text)
                if hut.settings["mini"]:
                    self.check_layout(hut, "额度", hut.ui)
