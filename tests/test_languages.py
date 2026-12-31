"""每种语言都要翻全，格子不能丢，确认框里的数字不能变。"""
import re
import time
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from src.i18n import audit_words
from src.team import team
from src.team import team_ui
from src.team import team_usage
from src.i18n import translations
from src.i18n import windows_en
from tests.hut import Room, chinese, words
from src.i18n.translations import ACTS, CJK, EN, LANGUAGES, RULES, SLOT, pack, tr

ADDED = [code for code in LANGUAGES if code not in ("zh", "en")]
NAMES = re.compile(r"\b(?:Claude|Codex|ChatGPT|Muse|Gemini|Notion|GPT|AI Cottage|Hugging Face|GGUF|llama\.cpp)\b")


# 返工会写在界面上的话。大多只在出错时出现，平时看不到。
NOTES = [n for line in Path(team_ui.__file__).with_name("team_repair.py").read_text(encoding="utf-8").splitlines()
         if "raise Stopped('" in line for n in re.findall(r"'([^']+。)'", line)] + [
    "2026-12-28 01:20:46 本机 · Claude 返工完成，需修改 2 → 0。", "Claude 返工完成，需修改 2 → 1。  成果验收 · 需修改 · 篇幅。",
    "复验未改善或出现新问题（需修改 1 → 1），保留原稿。", "2026-12-28 01:20:46 本机 · 退出时已中止。结果未知，已发送请求可能计费。",
    "2026-12-28 01:20:46 本机 · 已确认，登录检查未完成，未派单。", "任务已变化，取消返工。", "无法保存返工状态，未派单。",
    "已进入发送阶段，结果未知，请核对用量后再决定是否重试。", "Claude 尚未就绪，请在接口设置检查登录。未派单。",
    "当前成品无需返工。 无法保存本次返工记录，请先复制结果。"]


class Languages(unittest.TestCase):
    def test_every_pack_is_complete(self):
        for code in ADDED:
            own = __import__("src.i18n.lang_" + code, fromlist=["*"])
            with self.subTest(code):
                self.assertFalse(set(EN) - set(own.WORDS))
                self.assertFalse(set(own.WORDS) - set(EN))
                self.assertEqual(set(ACTS), set(own.ACTS))
                self.assertTrue(all(len(v) == 2 and all(v) for v in own.ACTS.values()))
                self.assertTrue(all(v.strip() for v in own.WORDS.values()))
                plain = {t for _, t in RULES if re.search("[A-Za-z]{2}", NAMES.sub("", SLOT.sub("", t)))}
                self.assertFalse(plain - set(own.RULES))
                self.assertFalse({t for _, t in windows_en.RULES if "|" in t} - set(own.RULES))  # 只有数量词的也要写，不然会冒出英文单词
                self.assertFalse(set(own.RULES) - {t for _, t in RULES})

    def test_no_slot_is_lost(self):
        flat = lambda s: Counter(m[2] for m in SLOT.finditer(s))
        for code in ADDED:
            own = pack(code)
            for english, said in own.rules.items():
                with self.subTest(code, rule=english):
                    self.assertEqual(flat(english), flat(said))
                    self.assertFalse(re.search("[{}]", SLOT.sub("", said)))
                    self.assertTrue(all(len(m[3].split("|")) == 2 for m in SLOT.finditer(said) if m[1] == "n"))
            for english, said in own.phrases.items():
                with self.subTest(code, phrase=english[:40]):
                    names = lambda s: sorted(re.findall(r"\{\w+\}", s))
                    self.assertEqual(names(english), names(said))

    def test_saying_it_twice_changes_nothing(self):
        """界面有时会把译好的字再翻一遍，日文又和中文共用汉字。"""
        for code in ADDED:
            own = pack(code)
            said = [*own.words.values(), *(x for pair in own.acts.values() for x in pair)]
            said += [own.translate(s) for s in ("更新于 19:40", "明天 10:00", "1月3日", "3 名帮手", "正在看电影")]
            self.assertFalse([(s, own.translate(s)) for s in said if own.translate(s) != s], code)

    def test_only_chinese_and_japanese_keep_han(self):
        for code in ADDED:
            own = pack(code)
            said = [*(v for k, v in own.words.items() if "「问：」" not in k), *own.rules.values(), *own.phrases.values(), *(x for pair in own.acts.values() for x in pair)]
            if code != "ja":
                self.assertFalse([s for s in said if CJK.search(s.replace("更新小屋日程.md", ""))], code)
            else:  # 简体字混进日文最容易看漏
                self.assertFalse([s for s in said if chinese(s.replace("更新小屋日程.md", ""))], code)

    def test_numbers_and_dates(self):
        for code, big, day in (("ja", "1.20億", "1月3日"), ("ko", "1.20억", "1월 3일"), ("es", "120 M", "3 ene"), ("fr", "120 M", "3 janv."), ("de", "120 Mio.", "3. Jan.")):
            self.assertEqual(pack(code).translate("1.2 亿"), big)
            self.assertIn(day, pack(code).translate("1月3日"))

    def test_usage_details(self):
        """用量明细关系到花钱，每种语言都要翻全，数字一个不能变。"""
        row = dict(step="plan", who="muse", status="完成", model="spark", at=1.7e9, limit=None, elapsed_ms=2300, input=1200, output=300, read=200, write=None, cost=1200000, hold=None)
        rows = [row, {**row, "who": "claude", "write": 50, "cost": None}, {**row, "who": "gpt", "read": None}, {**row, "cost": None, "hold": 5000000, "status": "输出截断"},
                {**row, "who": "gemini", "cost": None, "status": "失败"}]
        plain = (team_usage.details(rows) + "\n" + team_usage.details([])).split("\n")
        digits = lambda s: sorted(re.findall(r"\d", s))
        for code in ("en", *ADDED):
            for line in plain:
                said = pack(code).translate(line)
                with self.subTest(code, line=line):
                    if code != "ja":
                        self.assertIsNone(CJK.search(said), said)
                    if CJK.search(line):
                        self.assertNotEqual(said, line)
                    if "£" in line or "次" in line:
                        self.assertEqual(digits(said), digits(line))

    def test_history_headings(self):
        t = team.Ticket("任务里的中文不动", replies={"plan": "分工也不动"})
        said = t.notes(pack("en").translate)
        self.assertTrue(said.startswith("Task\n任务里的中文不动"))
        self.assertIn("Muse · Plan\n分工也不动", said)
        self.assertIn("任务\n", t.notes())

    def test_team_writes_in_the_chosen_language(self):
        """交稿语言写进任务，存盘再续也不变。程序要认的标记仍用中文。"""
        for code in LANGUAGES:
            t = team.Ticket("Compare tides", speech=code)
            self.assertIn(f"只在本轮用{pack(code).speech}输出成果", t.prompt())
            self.assertEqual("标记照抄中文" in t.prompt(), code != "zh")
            self.assertEqual(team.Ticket(**t.data()).speech, code)
        self.assertEqual(len({pack(code).speech for code in LANGUAGES}), len(LANGUAGES))
        self.assertRaises(team.Stopped, team.Ticket, "Compare tides", speech="xx")

    def test_check_reports_are_translated(self):
        """验收报告里会出现的每一句，六种语言都有。存档里的旧报告也照样翻。"""
        slots = dict(S="S1、S3", p="3–5、8", n="7", m="9", w="至少", k="汇报", u="个英文词", b="条目", i="条", x="alpha、beta", d="正方、分歧")
        for row in audit_words.ROWS.strip("\n").split("\n"):
            cells = row.split("|")
            self.assertEqual(len(cells), 7, row)
            zh = audit_words.SLOT.sub(lambda m: slots[m[1]], cells[0])
            self.assertEqual(audit_words.sentence("zh", zh), zh)
            for code, said in zip(audit_words.CODES, cells[1:]):
                self.assertEqual({*audit_words.SLOT.findall(said)}, {*audit_words.SLOT.findall(cells[0])} - {"i"}, said)
                got = audit_words.sentence(code, zh)
                self.assertNotIn("{", got)
                self.assertTrue(got != zh or code == "ja", zh)
                self.assertTrue(code == "ja" and not chinese(got) or not CJK.search(got), got)

    def test_check_report_sentences_are_all_known(self):
        """team_audit 里写给人看的句子，改了就要在 audit_words 里跟着改。"""
        import ast, inspect
        from src.team import team_audit
        slots = dict(k="1", ps="2", p="2", n="3")
        for node in ast.walk(ast.parse(inspect.getsource(team_audit))):
            if not (isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "add" and len(node.args) == 3):
                continue
            item, detail = node.args[1:]
            for part in (n for n in ast.walk(item) if isinstance(n, ast.Constant)):
                self.assertNotEqual(audit_words.sentence("en", part.value), part.value)
            if isinstance(detail, ast.Constant):
                self.assertNotEqual(audit_words.sentence("en", detail.value), detail.value)
        cases = [("保留页码和原始链接", "结论", dict(names=["课件"], sources={"gpt": "[S1 第 11 页] 内容"})),
                 ("列出三条建议，用表格，必须包含：风险、收益。汇报 20 字内", "1. 甲\n2. 乙\nS1 第 40 页；S3 第 13 页；S1 条目 9 待核实 https://example.org/x", dict(names=["a"], sources={"claude": "[S1 第 11 页] 甲\n[S1 条目 3] 乙"})),
                 ("写五条，举一个例子", "没有分条", {}), ("保留链接，逐页看第 2-4 页", "S1 第 2 页 " * 3, dict(names=["a"], sources={"claude": "[S1 第 2 页] 甲"}))]
        for task, body, extra in cases:
            t = team.Ticket(task, return_ok=False, **extra)
            for step in t.route():
                t.accept(step, {"draft": "S1 第 11 页 S9", "report": body, "review": "待核实"}.get(step, "分工"))
            a = t.audit()
            for level, item, detail in a.rows:
                for s in (level, item, detail):
                    self.assertNotEqual(audit_words.sentence("en", s), s)
            for text in (a.text(), a.suggestions()):
                left = re.sub("风险|收益|待核实", "", audit_words.tell("de", text)).replace("【", "").replace("】", "")
                self.assertFalse(CJK.search(left), left)

    def test_debate_in_another_language_is_not_always_doubted(self):
        t = team.Ticket("Remote work is better", return_ok=False, kind="debate", speech="en")
        while t.next:
            t.accept(t.next, "The strongest point in favour: time. Against: isolation. Evidence is thin. They still disagree on output.")
        self.assertIn(("通过", "辩论结构", "涵盖双方、证据和分歧。"), t.audit().rows)

    def test_length_limits(self):
        """七种语言写的字数要求都认得，不是要求的数字不乱认。"""
        from src.team.team_check import count, word_limit
        for text, limit in (("写 300 字以内的报告", (0, 300, "字")), ("Write a 300-word report", (0, 300, "词")), ("潮汐について300字以内で", (0, 300, "字")),
                            ("보고서 300자 이내", (0, 300, "字")), ("200단어 이내로 요약", (0, 200, "词")), ("Escribe un informe de 300 palabras", (0, 300, "词")),
                            ("Rédige un rapport de 300 mots maximum", (0, 300, "词")), ("Bericht mit höchstens 250 Wörtern", (0, 250, "词")),
                            ("read 300 words of notes", None), ("lee 300 palabras del texto", None), ("300 Wörter Notizen lesen", None)):
            self.assertEqual(word_limit(text), limit, text)
        self.assertEqual([count("été à Zürich", "词"), count("潮の満ち引き"), count("밀물과 썰물", "词")], [3, 6, 2])

    def test_none_in_other_languages(self):
        """「回派：」后面写了外文的“没有”，不能当成一条要求再花一次钱。"""
        for word in ("无", "None", "なし", "없음", "Ninguno.", "aucun", "Keine"):
            self.assertEqual(team.request("ok\n回派：" + word, "回派"), "", word)
        self.assertEqual(team.request("ok\n回派：Add dates", "回派"), "Add dates")

    def test_unknown_language_is_chinese(self):
        app = mock.Mock(settings={"language": "xx"})
        self.assertEqual(translations.language(app), "zh")
        self.assertEqual(translations.tr(app, "设置"), "设置")


class Windows(Room):
    def each(self, look, codes=ADDED):
        """每种语言一间新屋。图片缓存跟着窗口走，不能混用。"""
        for code in codes:
            self.doCleanups()
            self.setUp()
            with self.subTest(code):
                hut = self.open(language=code, mini=False, tab="today")
                hut.data = hut.records.view()
                hut.data["gemini"], hut.data["muse"] = hut.gemini_status(), hut.muse.sample((), time.time())
                look(code, hut)

    def clean(self, code, root, *allowed):
        if code != "ja":
            self.assertFalse([s for s in words(root) if CJK.search(s) and s not in allowed])

    def test_dashboard_and_chat(self):
        def look(code, hut):
            for tab in ("today", "days30"):
                hut.settings["tab"] = tab
                hut.facts = None
                hut.show()
                self.clean(code, hut.root)
            hut.open_chat()
            for view in (None, "plans", "settings", "life", "claude", "gpt", "muse", "gemini"):
                hut.book(view)
                self.clean(code, hut.chat_win)
                self.check_layout(hut, f"{code} {view}")
                self.check_fit(hut.chat_win, f"{code} {view}")

        self.each(look)

    def test_mini_and_bar(self):
        def look(code, hut):
            hut.settings["mini"] = True
            hut.build()
            for who, state in (("claude", "busy"), ("gpt", "waiting")):
                hut.data[who].update(state=state, doing=("write", "写文件"), limits=dict(at=time.time(), windows=[
                    dict(span=n, used=50, reset=time.time() + n, guess=False) for n in (18000, 604800)]))
            for folded in (False, True):
                if folded:
                    hut.fold()
                hut.facts = hut.wharf_key = None
                hut.show()
                hut.draw_banner(time.time())
                self.clean(code, hut.root)
                self.check_layout(hut, f"{code} bar {folded}", hut.ui)
                self.check_layout(hut, f"{code} ticker {folded}", hut.canvas)

        self.each(look)

    def test_team(self):
        def look(code, hut):
            hut.open_team()
            desk = hut.team
            self.addCleanup(lambda desk=desk: desk.top and desk.close())
            for kind in ("", "debate", "quiz"):
                desk.switch(kind)
                for page in range(4):
                    desk.change(page=page)
                    desk.top.update()
                    self.clean(code, desk.top)
                    self.check_fit(desk.body, f"{code} team {kind} {page}")

        self.each(look)

    def test_revision(self):
        """返工从确认、状态到结果都用所选语言，发给 Claude 的指令也写明语言。"""
        def look(code, hut):
            hut.data["gpt"]["limits"], hut.zero = None, False
            hut.open_team()
            desk = hut.team
            self.addCleanup(lambda: desk.top and desk.close())
            t = desk.ticket = team.Ticket("Write a 30-word report", "claude", return_ok=False, speech=code)
            while t.next:
                t.accept(t.next, "word " * 60 if t.next == t.final else "draft")
            desk.change(page=1, receipt_index="audit")
            self.check_fit(desk.body, f"{code} checks")
            self.clean(code, desk.top)
            report = audit_words.tell(code, t.audit().text())
            self.assertNotEqual(report, t.audit().text())
            self.assertTrue(code == "ja" or not CJK.search(report.replace("【", "").replace("】", "")), report)
            with mock.patch.object(team_ui.messagebox, "askyesno", return_value=True) as box, mock.patch.object(desk, "background") as run:
                desk.repair()
                ready = run.call_args.args[1]
                self.clean(code, desk.top)
                ready(({"claude": "已登录"}, {}))
                self.assertEqual(run.call_count, 2)
                with mock.patch.object(team_ui.bridge, "send") as send:
                    run.call_args.args[0](None)
            title, text = box.call_args.args
            sent = send.call_args.args[1]
            self.assertIn(translations.pack(code).speech, sent)
            self.assertIn(str(len(sent)), text)
            if code != "ja":
                self.assertFalse(CJK.search(title + text))
            desk.received("repair", '[[1,"Short and clear."]]')
            self.assertEqual(t.product(), "Short and clear.")
            self.clean(code, desk.top)
            self.check_fit(desk.body, f"{code} revised")
            for index in (None, 0):
                desk.show_receipt(index)
                self.clean(code, desk.top)
                self.check_fit(desk.body, f"{code} log {index}")
            for note in NOTES:
                self.assertNotEqual(tr(hut, note), note)
                self.assertTrue(code == "ja" or not CJK.search(tr(hut, note)), tr(hut, note))

        self.each(look, ("en", *ADDED))

    def test_confirmation_keeps_its_numbers(self):
        """付费前那段话：次数、收件人、费用在每种语言里都一样。"""
        figures = lambda s: Counter(re.sub(r"\D", "", n) for n in re.findall(r"\d+(?:[.,\u202f ]\d{3})*(?:[.,]\d+)?", s))
        people = lambda s: Counter(n for n in ("Claude ×", "Codex ×", "Muse ×", "Gemini ×", "Meta", "Google", "OpenAI") if n in s)
        said = {}

        def ask(code, hut):
            hut.data["gpt"]["limits"] = {"windows": [dict(span=18000, used=100, reset=time.time() + 900)]}
            hut.open_team()
            desk = hut.team
            self.addCleanup(lambda: desk.top and desk.close())
            jobs = (dict(gemini=True, sources={"claude": "moon"}, names=["notes.pdf"]), dict(kind="debate", return_ok=False), dict(gemini=True, required=True, return_ok=False, query="tides"))
            for n, extra in enumerate(jobs):
                with mock.patch.object(team_ui.messagebox, "askyesno", side_effect=[True, False]) as box, mock.patch.object(desk, "background") as run:
                    desk.ask(team.Ticket("Write a 300-word report", "claude", speech=code, **extra))
                run.assert_not_called()
                said[code, n] = [call.args for call in box.call_args_list]
                self.assertEqual(len(said[code, n]), 2)

        def compare(code, hut):
            ask(code, hut)
            for n in range(3):
                for mine, theirs in zip(said[code, n], said["en", n]):
                    self.assertEqual(figures(mine[1]), figures(theirs[1]))
                    self.assertEqual(people(mine[1]), people(theirs[1]))
                self.assertIn(LANGUAGES[code], said[code, n][0][1])

        self.each(compare, ("en", *ADDED))


if __name__ == "__main__":
    unittest.main()
