"""验证纯净安装及日程入口。"""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from src.core import cottage
from src.core import keep
from src.ui import wharf
from src.ui.wharf import Agenda


class PublicSetup(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.agenda = Agenda(folder.name)

    def write(self, **fields):
        data = dict(updated="2027-01-01", coverage="2027-01-30", items=[]) | fields
        Path(self.agenda.file).write_text(json.dumps(data), encoding="utf-8")
        self.agenda.read()

    def test_clean_install(self):
        self.agenda.read()
        self.assertFalse(self.agenda.error)
        self.assertFalse(self.agenda.overview)

    def test_custom_overview_and_removal(self):
        page = "https://app.notion.com/p/" + "b" * 32
        self.write(overview=page)
        self.assertEqual(self.agenda.overview, page)
        self.write()
        self.assertFalse(self.agenda.overview)

    def test_untrusted_links_do_not_disable_schedule(self):
        for link in ["file:///bad", "https://app.notion.com.example.org/p/" + "a"*32, 123]:
            self.write(overview=link, items=[dict(kind="学习", title="复习", link=link)])
            self.assertFalse(self.agenda.error)
            self.assertFalse(self.agenda.overview)
            self.assertFalse(self.agenda.items[0].get("link"))

    def test_taking_a_file(self):
        """读得懂才换，换之前留一份旧的。读不懂就什么都不动。"""
        folder = Path(self.agenda.file).parent
        new = folder / "from-ai.json"
        def put(text):
            new.write_text(text, encoding="utf-8-sig")
            return self.agenda.take(str(new))
        good = lambda title: json.dumps(dict(updated="2027-01-01", coverage="2027-01-30", items=[dict(kind="学习", title=title)]))
        self.assertEqual(put(good("复习甲")), "")
        self.assertEqual([r["title"] for r in self.agenda.other], ["复习甲"])  # 不用等下一次读取
        self.assertEqual(put(good("复习乙")), "")
        self.assertIn("复习甲", json.dumps(json.loads(Path(self.agenda.file + ".old").read_text(encoding="utf-8")), ensure_ascii=False))
        for bad in ("{", "[]", "{}", "[" * 100000, good("").replace("学习", "x").replace('"items"', '"rows"'), '{"updated":"明天","coverage":"2027-01-01","items":[]}',
                    '{"updated":"2027-01-01","coverage":"2027-01-01","items":[{"kind":["课程"],"title":"甲"}]}', " " * 2100000):
            self.assertIn("读不了", put(bad), bad[:40])
        self.assertIn("读不了", self.agenda.take(str(folder / "missing.json")))
        self.assertEqual([r["title"] for r in self.agenda.items], ["复习乙"])
        with mock.patch.object(wharf, "save_json", side_effect=OSError):
            self.assertIn("没存上", put(good("复习丙")))
        self.assertEqual([r["title"] for r in self.agenda.items], ["复习乙"])

    def test_the_recipe_works(self):
        """说明里的例子，小屋自己读得懂。说明里没有本机的路径和名字。"""
        for code in ("zh", "en", "de"):
            text = wharf.recipe(code)
            sample = Path(self.agenda.file).with_name("sample.json")
            sample.write_text(text[text.index("{\n"):], encoding="utf-8")
            self.assertEqual(self.agenda.take(str(sample)), "", code)
            self.assertEqual((len(self.agenda.events), len(self.agenda.tasks), len(self.agenda.other)), (2, 1, 1))
            for private in (str(Path.home()), os.environ.get("USERNAME") or "?", str(self.agenda.file)):
                self.assertNotIn(private, text)
            for must in ("agenda.json", "课程", "日程", "学习", "截止", "UTF-8"):
                self.assertIn(must, text)


class Saves(unittest.TestCase):
    """存档位置不跟版本号走。旧版的复制过来，原件一个字不动。"""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        patch = mock.patch.dict(os.environ, {"LOCALAPPDATA": folder.name})
        patch.start()
        self.addCleanup(patch.stop)

    def old(self, name):
        home = self.base / name
        for path, body in {"settings.json": b'{"language": "fr", "setup_complete": true}', "memories.json": b"{}", "history.json": b"{}",
                           "life_logs/2026-12-27.json": b"[]", "team_private/last.bin": b"locked", "team_private/books/shelf.bin": b"books",
                           "engine/model.gguf": b"weights", "engine/cuda/llama-completion.exe": b"exe", "app.py": b"code", "private.json": b"{}"}.items():
            (home / path).parent.mkdir(parents=True, exist_ok=True)
            (home / path).write_bytes(body)
        return home

    def tree(self, home):
        return {p.relative_to(home).as_posix(): p.read_bytes() for p in home.rglob("*") if p.is_file()}

    def test_where_saves_live(self):
        new, copy = self.base / "app-0.3.0", self.base / "portable"
        new.mkdir(), copy.mkdir()
        (copy / "portable.txt").touch()
        self.assertEqual(cottage.places(new), (self.base / "AI-Cottage/profile", self.base / "AI-Cottage/backups"))
        self.assertEqual(cottage.places(copy), (copy, self.base / "AI Cottage 备份/自动"))

    def test_old_saves_are_copied_once(self):
        old, new = self.old("AI Cottage Data"), self.base / "AI-Cottage/profile"
        before = self.tree(old)
        self.assertEqual(cottage.bring_saves(new, [self.base / "none", old]), old)
        self.assertEqual(self.tree(old), before)
        got = self.tree(new)
        self.assertEqual(got, {k: v for k, v in before.items() if k not in ("app.py", "private.json")})
        (new / "memories.json").write_text('{"new": 1}')
        self.assertIsNone(cottage.bring_saves(new, [old]))  # 已经住下了，不再覆盖
        self.assertEqual((new / "memories.json").read_text(), '{"new": 1}')
        self.assertEqual((old / "memories.json").read_bytes(), b"{}")

    def test_existing_alpha_profile_wins(self):
        old, alpha = self.old("AI Cottage Data"), self.old("AI-Cottage/profile")
        (alpha / "memories.json").write_text('{"alpha": 1}')
        self.assertIsNone(cottage.bring_saves(alpha, [old]))
        self.assertEqual((alpha / "memories.json").read_text(), '{"alpha": 1}')

    def test_failed_copy_is_not_half_a_home(self):
        old, new = self.old("AI Cottage Data"), self.base / "AI-Cottage/profile"
        with mock.patch.object(cottage.shutil, "copytree", side_effect=OSError("full")):
            self.assertRaises(OSError, cottage.bring_saves, new, [old])
        self.assertFalse(new.exists())
        self.assertEqual(cottage.bring_saves(new, [old]), old)

    def test_backups_follow_the_saves(self):
        data, box = self.base / "profile", self.base / "backups"
        with mock.patch.object(keep, "PROFILE", data), mock.patch.object(keep, "BACKUPS", box):
            self.assertEqual(keep.shelf(data), box)
            self.assertIsNone(keep.shelf(self.base / "elsewhere"))
