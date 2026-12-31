"""第一次打开：几页介绍，最后一页选完进屋。语言按 Windows 先选好。以后能重看，设置窗口照旧。"""
import json
import os
import re
import time
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src.core import cottage
from src.ui import intro
from src.life import moments
from src.ui import onboarding
from src.usage import records
from src.activities import theatre
from src.ui import wharf
from tests.hut import Room, words
from src.i18n.translations import CJK, LANGUAGES, pack, phrase


class Language(unittest.TestCase):
    def test_guess_from_windows(self):
        for code, lang in {0x0804: "zh", 0x0404: "zh", 0x0409: "en", 0x0411: "ja", 0x0412: "ko", 0x080a: "es", 0x0c0c: "fr", 0x0807: "de", 0x0415: "en"}.items():
            kernel = SimpleNamespace(GetUserDefaultUILanguage=lambda code=code: code)
            with patch("ctypes.WinDLL", return_value=kernel):
                self.assertEqual(cottage.guess_language(), lang, hex(code))
        with patch("ctypes.WinDLL", side_effect=OSError):
            self.assertEqual(cottage.guess_language(), "en")


class Window(Room):
    last = None

    def setUp(self):
        super().setUp()
        self.addCleanup(wharf.set_city, wharf.CITY)

    def root(self):
        if self.last:  # 图片跟着窗口走，上一个先关掉
            self.last.destroy()
        root = self.last = tk.Tk()
        root.withdraw()
        return root

    def tearDown(self):
        if self.last:
            self.last.destroy()

    def fresh(self, settings=None, guide=None):
        return intro.Pages(self.root(), self.home, {} if settings is None else settings, guide)

    def saved(self):
        return records.load_save(Path(self.home, "settings.json"))

    def press(self, dialog, text):
        def all_buttons(w):
            for c in w.winfo_children():
                if isinstance(c, tk.Button):
                    yield c
                yield from all_buttons(c)
        next(b for b in all_buttons(dialog.win) if b["text"] == text).invoke()


class Intro(Window):
    def test_every_page_fits_in_every_language(self):
        """字不出窗口、不互相压住，外文里不剩中文。"""
        dialog = self.fresh()
        allowed = "".join(LANGUAGES.values()) + "语言言語"
        for code, (dialog.helper, dialog.unmade) in ((c, h) for c in LANGUAGES for h in ((True, False), (False, False), (False, True))):  # 带着检查程序、没带、没生成成功
            dialog.lang.set(code)
            for page in range(6):
                dialog.at = page
                dialog.draw()
                dialog.win.update_idletasks()
                cv, name = dialog.cv, f"{code} 第 {page + 1} 页"
                self.assertLess(dialog.win.winfo_reqheight(), 680, name)
                width, height, boxes = int(cv["width"]), int(cv["height"]), []
                for i in cv.find_all():
                    if cv.type(i) == "text":
                        boxes.append((cv.itemcget(i, "text"), *cv.bbox(i)))
                for b in cv.winfo_children():
                    if b is not dialog.view.cv:
                        x, y, w, h = b.winfo_x(), b.winfo_y(), b.winfo_reqwidth(), b.winfo_reqheight()
                        at = b.place_info()
                        x = int(at["x"]) - (w if at["anchor"] == "ne" else 0)
                        w = int(at["width"] or w)
                        if isinstance(b, tk.Button):
                            self.assertLessEqual(tk.font.Font(font=b["font"]).measure(b["text"]), w, f"{name}：{b['text']}")
                        boxes.append((b["text"] if isinstance(b, tk.Button) else "一格", x, int(at["y"]), x + w, int(at["y"]) + int(at["height"] or h)))
                for n, (a, x0, y0, x1, y1) in enumerate(boxes):
                    self.assertTrue(x0 >= 0 and y0 >= 0 and x1 <= width and y1 <= height, f"{name}：「{a}」出界")
                    for b, u0, v0, u1, v1 in boxes[n + 1:]:
                        self.assertFalse(min(x1, u1) - max(x0, u0) > 1 and min(y1, v1) - max(y0, v0) > 4, f"{name}：「{a}」和「{b}」叠在一起")
                said = " ".join(words(dialog.win))
                for hard in ("CUDA", "GGUF", "llama", "£", "{"):
                    self.assertNotIn(hard, said, name)
                if code not in ("zh", "ja"):
                    self.assertFalse([c for c in said if CJK.match(c) and c not in allowed], name)

    def test_people_explains_team_roles_before_the_cards(self):
        dialog = self.fresh()
        dialog.lang.set("zh")
        dialog.at = 2
        dialog.draw()
        text = "".join(words(dialog.win))
        for phrase in ("团队协作", "默认分工", "默认关闭", "确认", "费用", "不花额度"):
            self.assertIn(phrase, text)
        self.assertLess(text.index("团队协作"), text.index("主笔"))

    def test_cards_never_run_over(self):
        """每格里的字都留在自己那格底色里。"""
        for scale in (1, 1.25, 1.5):
            dialog = self.fresh()
            dialog.picture = lambda name: None  # 只看字，不画上面那幅画
            dialog.scale = scale
            dialog.fonts = {}
            for code in LANGUAGES:
                dialog.lang.set(code)
                for page in (0, 2, 3, 4):
                    dialog.at = page
                    dialog.draw()
                    cv = dialog.cv
                    boxes = [cv.bbox(i) for i in cv.find_all() if cv.type(i) == "rectangle" and cv.itemcget(i, "fill") == intro.CARD]
                    for i in cv.find_all():
                        if cv.type(i) == "text":
                            x0, y0, x1, y1 = cv.bbox(i)
                            for a, b, c, d in boxes:
                                if a <= x0 < c and b <= y0 < d:
                                    self.assertLessEqual((x1, y1), (c + 3, y1), f"{code} {page} {cv.itemcget(i, 'text')}")
                                    self.assertLessEqual(y1, d + 3, f"{code} {page} {cv.itemcget(i, 'text')}")

    def test_words_never_touch(self):
        """每一页的字互相不压，也不压到底下那条线。"""
        for scale in (1, 1.25, 1.5):
            dialog = self.fresh()
            dialog.picture = lambda name: None
            dialog.scale = scale
            dialog.fonts = {}
            for code in LANGUAGES:
                dialog.lang.set(code)
                for page in range(5):
                    dialog.at = page
                    dialog.draw()
                    cv, foot = dialog.cv, dialog.px(intro.H - 58)
                    texts = [(cv.bbox(i), cv.itemcget(i, "text")) for i in cv.find_all() if cv.type(i) == "text"]
                    for n, ((a, b, c, d), said) in enumerate(texts):
                        if b < foot:
                            self.assertLessEqual(d, foot + 2, f"{code} {page} {said}")
                        for (e, f, g, h), other in texts[n + 1:]:
                            self.assertFalse(min(c, g) - max(a, e) > 2 and min(d, h) - max(b, f) > 3, f"{code} {page} {scale}: {said} / {other}")

    def test_says_what_it_is_for_first(self):
        dialog = self.fresh({"language": "zh"})
        dialog.at = 0
        dialog.draw()
        said = "".join(words(dialog.win))
        self.assertLess(said.index("额度还剩多少"), said.index("四个像素小人"))
        self.assertNotIn("金丝雀", said)

    def test_numbers_are_real(self):
        """写着几部连载、几个奇遇、几座城市，都照实数来。"""
        dialog = self.fresh({"language": "zh"})
        dialog.at = 3
        dialog.draw()
        said = "".join(words(dialog.win))
        for n, what in ((len(theatre.PLAYS), "部像素连载"), (len(moments.TALES), "个小故事"), (len(cottage.CITIES) - 1, "座城市")):
            self.assertIn(f"{n} {what}", said)
        for what in ("自己的房间", "好感", "礼物", "睡觉"):  # 这些都有了
            self.assertIn(what, said)
        self.assertNotIn("以后会加", said)

    def test_language_of_windows(self):
        with patch.object(cottage, "guess_language", return_value="de"):
            for settings, code in (({"language": "ja"}, "ja"), ({"setup_complete": True}, "zh"), ({}, "de")):  # 用惯中文的老用户还是中文
                self.assertEqual(self.fresh(settings).lang.get(), code)

    def test_turning_pages(self):
        dialog = self.fresh({})
        dialog.switch("zh")
        self.assertEqual(dialog.at, 0)
        dialog.turn(-1)
        self.assertEqual(dialog.at, 0)
        for page in range(1, 6):
            self.press(dialog, "下一步")
            self.assertEqual(dialog.at, page)
        self.assertIn("进入小屋", list(words(dialog.win)))
        self.assertNotIn("跳过介绍", list(words(dialog.win)))
        self.press(dialog, "上一步")
        self.assertEqual(dialog.at, 4)
        self.press(dialog, "跳过介绍")  # 跳过也要停在选开关那页，不替人决定
        self.assertEqual(dialog.at, 5)
        self.assertFalse(dialog.saved)
        self.assertFalse(Path(self.home, "settings.json").exists())

    def test_source_copy_builds_the_checker(self):
        """源码版没有审批检查程序：点「一键生成」就能勾。生成不了，说清楚用哪个版本。"""
        from src.core import build_helper
        for works in (True, False):
            with patch.object(cottage, "ROOT", Path(self.home)), patch.object(build_helper, "build", return_value=works) as build:
                dialog = self.fresh({"language": "zh"})
                dialog.at = 5
                dialog.draw()
                self.assertIn("待审批提醒：这份源码版缺少检查程序", [w["text"] for w in self.every(dialog.win) if isinstance(w, tk.Checkbutton)])
                self.press(dialog, "一键生成")
                self.assertIn("正在生成…", list(words(dialog.win)))
                until = time.time() + 5
                while dialog.making and time.time() < until:
                    dialog.win.update()
                build.assert_called_once_with(Path(self.home))
                said = list(words(dialog.win)) + [w["text"] for w in self.every(dialog.win) if isinstance(w, tk.Checkbutton)]
                self.assertEqual((dialog.helper, "一键生成" in said, "没生成成功，请用安装版或便携版" in said), (works, False, not works))
                box = next(w for w in self.every(dialog.win) if isinstance(w, tk.Checkbutton) and str(w["variable"]) == str(dialog.approval))
                self.assertEqual(box["state"], "normal" if works else "disabled")
                self.assertFalse(dialog.approval.get())  # 生成好了也不替主人勾上

    def every(self, w):
        for c in w.winfo_children():
            yield c
            yield from self.every(c)

    @unittest.skipUnless(__import__("src.core.build_helper", fromlist=["tools"]).tools(), "没有 .NET Framework 编译器")
    def test_build_helper(self):
        from src.core import build_helper
        self.assertTrue(build_helper.build(self.home))
        self.assertGreater(Path(self.home, "ApprovalWatch.exe").stat().st_size, 5000)
        with patch.object(build_helper.subprocess, "run", side_effect=OSError):
            self.assertFalse(build_helper.build(self.home))
        self.assertFalse(Path(self.home, "ApprovalWatch.new.exe").exists())
        self.assertTrue(Path(self.home, "ApprovalWatch.exe").exists())

    def test_enter_saves_and_asks_for_a_tour(self):
        dialog = self.fresh()
        dialog.switch("zh")
        dialog.skip()
        self.press(dialog, "进入小屋")
        saved = self.saved()
        self.assertTrue(saved["tour"] and saved["setup_complete"] and dialog.saved)
        self.assertEqual((saved["monthly_gbp"], saved["monitor"], saved["weather"], saved["approval"]), (3, False, False, False))

    def test_cottage_opens_right_after(self):
        """介绍和小屋在同一个进程里先后开窗，图片不能串。"""
        seen = []
        def look(root, win):
            dialog = seen[0]
            for page in range(6):
                dialog.at = page
                dialog.draw()
            dialog.finish()
        make = intro.Pages.__init__
        with patch.object(intro.Pages, "__init__", lambda s, *a: (seen.append(s), make(s, *a))[1]), patch.object(tk.Tk, "wait_window", look):
            self.assertTrue(onboarding.welcome(self.home))
        from src.core import app
        hut = app.App(self.home)
        self.addCleanup(hut.root.destroy)
        hut.update()
        hut.show()
        hut.views[0].draw(1.)
        self.assertEqual(hut.tour.step, "find")

    def test_people_who_lived_here_start_at_the_choices(self):
        """老用户不用从头听一遍，想看可以往回翻。原来选的都留着，也不带路。"""
        dialog = self.fresh({"language": "en", "local_chat": "智能", "monthly_gbp": 8, "setup_complete": True})
        self.assertTrue(dialog.first)
        self.assertEqual(dialog.at, 5)
        dialog.finish()
        saved = self.saved()
        self.assertNotIn("tour", saved)
        self.assertEqual((saved["local_chat"], saved["monthly_gbp"]), ("智能", 8))

    def test_a_model_already_in_place_is_used(self):
        """模型已经放好的，第一次进屋就开着。没有模型、只有空文件夹、主人自己关过的，都保持关闭。"""
        from src.core import hearth
        engine = Path(self.home, "engine")
        for ready, old, want in ((None, {}, "关闭"), ([], {}, "关闭"), (["4B"], {}, "智能"), (["4B"], {"local_chat": "关闭"}, "关闭")):
            if ready is not None:
                engine.mkdir(exist_ok=True)
            with patch.object(hearth, "available", return_value=ready or []):
                dialog = self.fresh({"language": "zh", **old})
                dialog.skip()
                dialog.finish()
            self.assertEqual(self.saved()["local_chat"], want, (ready, old))

    def test_looks_for_records_only_after_the_tick(self):
        dialog = self.fresh({"language": "zh"})
        dialog.skip()
        with patch.object(os.path, "isdir", side_effect=AssertionError):
            dialog.look()
        self.assertEqual(dialog.found["text"], "")
        dialog.monitor.set(True)
        self.assertIn("还没有", dialog.found["text"])
        os.mkdir(os.environ["CLAUDE_CONFIG_DIR"])
        dialog.monitor.set(False)
        self.assertEqual(dialog.found["text"], "")
        dialog.monitor.set(True)
        self.assertIn("Claude 的文件夹", dialog.found["text"])
        self.assertNotIn("找到了 Claude 的记录", dialog.found["text"])

    def test_choice_navigation_and_offline_reset(self):
        dialog = self.fresh({"language":"zh", "weather":True, "city":"伦敦"})
        self.assertTrue(dialog.weather.get())
        for _ in range(4):
            dialog.turn(-1)
            self.assertFalse(dialog.monitor.trace_info())
            dialog.turn(1)
            self.assertEqual(len(dialog.monitor.trace_info()), 1)
        dialog.monitor.set(True)
        dialog.approval.set(True)
        self.press(dialog, "全部取消")
        self.assertFalse(dialog.monitor.get() or dialog.approval.get() or dialog.weather.get())
        self.assertFalse((Path(self.home)/"settings.json").exists())
        dialog.finish()
        self.assertFalse(any(self.saved()[k] for k in ("monitor", "approval", "weather")))

    def test_weather_needs_a_city(self):
        dialog = self.fresh({"language":"zh", "weather":True, "city":"伦敦"})
        for name in (cottage.HERE, "东京"):
            dialog.city_box.set(name)
            dialog.city_box.event_generate("<<ComboboxSelected>>")
            dialog.win.update()
            self.assertEqual(str(dialog.weather_box["state"]), "disabled" if name == cottage.HERE else "normal")
            self.assertFalse(dialog.weather.get())

    def test_city_changes_the_view(self):
        dialog = self.fresh({"language": "zh"})
        dialog.skip()
        dialog.city_box.set("东京")
        dialog.city_box.event_generate("<<ComboboxSelected>>")
        dialog.win.update()
        self.assertEqual((dialog.city, wharf.CITY), ("东京", "东京"))
        dialog.view.draw(1.)
        self.assertEqual(dialog.view.items["back"][1][1], "东京")

    def test_closing_stops_the_pictures(self):
        dialog = self.fresh({"language": "zh"})
        dialog.still = False
        dialog.draw()
        self.assertTrue(dialog.timer)
        dialog.close()
        self.assertIsNone(dialog.timer)
        self.assertFalse(dialog.saved)

    def test_gemini_is_introduced_like_the_others(self):
        """Gemini 和另两家一起出现。最后一页要写明那个开关也管它，不然关着时会以为坏了。"""
        dialog = self.fresh({})
        said = lambda: [dialog.cv.itemcget(i, "text") for i in dialog.cv.find_all() if dialog.cv.type(i) == "text"]
        for code in LANGUAGES:
            dialog.lang.set(code)
            with self.subTest(code):
                dialog.at = 0
                dialog.draw()
                self.assertIn("Gemini", " ".join(said()))
                dialog.at = 1
                dialog.draw()
                self.assertTrue({"Claude", "Codex", "Gemini", "72%"} <= set(said()))
                self.assertIn("Gemini", dialog.switches()[0][0])

    def test_words_exist_in_every_language(self):
        """这几页的句子，五种外文都要有自己的，不能悄悄退回英文。"""
        pairs = [p for table in (intro.HOME, intro.CARDS, intro.PLAY, intro.WORK, intro.PEOPLE.values()) for row in table for p in row]
        self.assertGreater(len(pairs), 40)
        for name in ("intro.py", "onboarding.py"):
            source = Path(cottage.ROOT, "src/ui", name).read_text(encoding="utf-8")
            pairs += re.findall(r'\btr\(\s*"([^"]*[\u4e00-\u9fff][^"]*)",\s*"([^"]+)"', source)
        for code in LANGUAGES:
            if code not in ("zh", "en"):
                missing = [en for _, en in pairs if en not in pack(code).phrases]
                self.assertFalse(missing, code)
        self.assertEqual(phrase("en", "Found folders for {names}. Usage depends on the available records.", names="Claude"), "Found folders for Claude. Usage depends on the available records.")


class Again(Window):
    def test_replay_has_no_choices(self):
        ran = []
        before = {"language": "zh", "setup_complete": True, "monitor": False}
        dialog = self.fresh(dict(before), lambda: ran.append(1))
        self.assertEqual((dialog.at, dialog.count), (0, 5))
        for _ in range(4):
            self.press(dialog, "下一步")
        self.press(dialog, "带我走一圈")
        self.assertEqual(ran, [1])
        self.assertFalse(dialog.win.winfo_exists())
        self.assertFalse(Path(self.home, "settings.json").exists())  # 重看不改设置
        dialog = self.fresh(dict(before), lambda: ran.append(1))
        self.press(dialog, "关上")
        self.assertFalse(dialog.win.winfo_exists())
        self.assertEqual(ran, [1])


class Settings(Window):
    def test_settings_shortcut_still_has_everything(self):
        """开始菜单里的「设置」和「更多」里的是同一个窗口，什么都不能少。"""
        dialog = onboarding.Setup(self.root(), self.home, {"language": "zh", "setup_complete": True, "monitor": False})
        said = list(words(dialog.win))
        self.assertFalse(dialog.first)
        for text in ("设置", "保存", "本地对白 →", "取消", "Muse 月预算 £"):
            self.assertIn(text, said)
        with patch.object(dialog, "run"):
            dialog.next()
        dialog.draw()
        self.assertIn("导入 GGUF", list(words(dialog.win)))

    def test_choices_work_at_once(self):
        """用量读取和审批提醒改完就生效，不用重开，也不弹窗。"""
        from src.core import app
        hut = self.open(monitor=False)
        self.assertEqual((hut.monitor, hut.muse), (False, None))
        settings = lambda: next(w for w in hut.root.winfo_children() if "Setup" in getattr(w, "title", str)())
        for on in (True, False):
            with patch.object(onboarding.messagebox, "showinfo", side_effect=AssertionError), patch.object(onboarding, "Setup", wraps=onboarding.Setup) as made:
                hut.open_setup()
            dialog = settings()
            self.assertEqual(made.call_count, 1)
            boxes = [w for f in dialog.winfo_children() for w in f.winfo_children() if isinstance(w, tk.Checkbutton)]
            boxes[0].invoke()
            hold = [b for f in dialog.winfo_children() for r in f.winfo_children() for b in r.winfo_children() if isinstance(b, tk.Button) and b["text"] == "保存"]
            hold[0].invoke()
            self.assertEqual((hut.monitor, hut.records.enabled, bool(hut.muse)), (on, on, on))
            self.assertEqual(json.loads(Path(self.home, "settings.json").read_text(encoding="utf-8"))["monitor"], on)
            self.assertEqual("用量读取未开启" in list(words(hut.root)), not on)
            hut.show()
            self.assertEqual("未启用" in list(words(hut.root)), not on)
        made = []
        with patch.object(app.cottage, "ROOT", Path(self.home)), patch.object(app, "Watch", lambda: made.append(1) or SimpleNamespace(sample=lambda: (), close=lambda: made.append(2))):
            Path(self.home, "ApprovalWatch.exe").touch()
            for on, seen in ((True, [1]), (True, [1]), (False, [1, 2])):
                hut.settings["approval"] = on
                hut.switch_usage()
                self.assertEqual((made, bool(hut.watch)), (seen, on))


if __name__ == "__main__":
    unittest.main()
