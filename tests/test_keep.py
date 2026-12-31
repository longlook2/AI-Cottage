"""存档备份：在临时文件夹里真的写出来、解开核对。绝不写进主人的文档。"""
import json
import tempfile
import threading
import time
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from src.core import keep
from tests.hut import Room, words


class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="hut-keep-")
        self.addCleanup(folder.cleanup)
        self.home, self.to = Path(folder.name, "小屋"), Path(folder.name, "备份")
        for name, body in {"memories.json": "{}", "life_logs/2026-12-26.json": "[]", "team_private/last.bin": "密文",
                           "team_private/muse.bin": "密钥", "team_private/gemini.bin": "密钥", "team_private/notion.bin": "密钥",
                           "team_private/books/abcdef123456.bin": "书", "app.py": "程序", "engine/model.gguf": "模型"}.items():
            p = self.home / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body, encoding="utf-8")

    def test_daily_copy_holds_the_saves_but_no_keys(self):
        state = keep.save(self.home, self.to, "20261227", wait=True)
        self.assertEqual((state["error"], state["busy"]), ("", False))
        with zipfile.ZipFile(self.to / "存档-20261227.zip") as z:
            self.assertEqual(sorted(z.namelist()), ["life_logs/2026-12-26.json", "memories.json", "team_private/books/abcdef123456.bin"])
            self.assertNotIn("team_private/last.bin",z.namelist())
        self.assertEqual([p.name for p in self.to.iterdir()], ["存档-20261227.zip"])

    def test_old_copies_go_but_month_firsts_and_strangers_stay(self):
        self.to.mkdir()
        days = [f"202611{d:02}" for d in range(3, 31)] + [f"202612{d:02}" for d in range(1, 28)]
        for name in [f"存档-{d}.zip" for d in days] + ["存档-备忘.zip", "照片.zip"] + [f"存档-20261227-0{i:05}.zip" for i in range(13)]:
            (self.to / name).write_bytes(b"")
        keep.prune(self.to)
        left = {p.name for p in self.to.iterdir()}
        self.assertTrue({"存档-备忘.zip", "照片.zip", "存档-20261103.zip", "存档-20261201.zip"} <= left)
        self.assertEqual(sum(not hand for _, _, hand in keep.copies(self.to)), keep.DAYS + 2)
        self.assertEqual(sum(hand for _, _, hand in keep.copies(self.to)), keep.BY_HAND)
        self.assertIn("存档-20261227.zip", left)

    def test_an_old_copy_in_use_does_not_spoil_todays(self):
        self.to.mkdir()
        for d in range(1, 21):
            (self.to / f"存档-202612{d:02}.zip").write_bytes(b"")
        with open(self.to / "存档-20261203.zip", "rb"):  # 主人正翻着旧的那份
            state = keep.save(self.home, self.to, "20261227", wait=True)
        self.assertEqual(state["error"], "")
        left = [day for _, day, _ in keep.copies(self.to)]
        self.assertIn("20261227", left)
        self.assertIn("20261203", left)
        self.assertNotIn("20261204", left)

    def test_a_half_written_copy_never_counts(self):
        with mock.patch.object(keep.os, "replace", side_effect=OSError("磁盘满了")):
            state = keep.save(self.home, self.to, "20261227", wait=True)
        self.assertIn("磁盘满了", state["error"])
        self.assertEqual(list(self.to.iterdir()), [])
        with mock.patch.object(zipfile.ZipFile, "read", return_value=b"?"):
            self.assertIn("对不上", keep.save(self.home, self.to, "20261227", wait=True)["error"])
        self.assertEqual(keep.copies(self.to), [])

    def test_only_the_real_hut_writes_to_documents(self):
        self.assertIsNone(keep.shelf(self.home))
        with mock.patch.object(keep, "save") as save:
            keep.morning(self.home)
            save.assert_not_called()
            with mock.patch.object(keep, "shelf", return_value=self.to):
                keep.morning(self.home)
                save.assert_called_once()
                self.to.mkdir()
                (self.to / time.strftime("存档-%Y%m%d.zip")).write_bytes(b"")
                keep.morning(self.home)  # 今天已经有了
                save.assert_called_once()


class Window(Room):
    def test_window_midnight_and_failure(self):
        hut = self.open(mini=True)
        hut.update()
        part, to = hut.nook["keep"], Path(self.home, "备份")
        with mock.patch.object(keep, "shelf", return_value=to), mock.patch.dict(keep.STATE, clear=True):
            hut.nook_open(part)
            part.win.top.withdraw()
            self.assertIn("还没有备份。", list(words(part.win.top)))
            self.check_layout(hut, "备份窗口", part.win.cv)
            part.tick(time.time())
            self.assertFalse(to.exists())  # 当天那份由开机时负责
            part.tick(time.time() + 86400)
            for _ in range(200):
                if not keep.STATE.get("busy"):
                    break
                time.sleep(.01)
            self.assertEqual(len(keep.copies(to)), 1)
            part.tick(time.time() + 86400)
            self.assertIn("最近一份", " ".join(words(part.win.top)))
            self.check_layout(hut, "备份窗口", part.win.cv)
            keep.STATE["error"] = "没有写入权限，" * 9
            part.tick(time.time() + 86400)
            self.check_layout(hut, "备份失败", part.win.cv)
            self.assertIn("没备份成功", part.news(0)[3])
            tool = to.parent / "回退点-20261227-0304" / "退回这一版.cmd"
            tool.parent.mkdir()
            tool.write_text("", encoding="utf-8")
            keep.STATE["error"] = ""
            part.redraw()
            self.check_layout(hut, "带退回按钮", part.win.cv)
            with mock.patch("tkinter.messagebox.askyesno", return_value=False), mock.patch.object(keep.os, "startfile", create=True) as go:
                next(b for b in part.win.pool if b["text"] == "退回旧版本…").invoke()
                go.assert_not_called()  # 主人没点头就不动
                with mock.patch.object(keep,"remove_old_tasks") as clean:
                    next(b for b in part.win.pool if b["text"] == "清理旧交接").invoke()
                    clean.assert_not_called()
            part.win.say("正在清理旧交接…")
            self.assertIn("正在清理旧交接…", list(words(part.win.top)))

    def test_a_failed_morning_is_tried_again_quietly(self):
        hut = self.open(mini=True)
        part, to, now = hut.nook["keep"], Path(self.home, "备份"), time.time()

        def later(minutes):
            part.tick(now + minutes * 60)
            for t in threading.enumerate():
                if t.name == "HutBackup":
                    t.join()

        day = time.strftime("%Y%m%d", time.localtime(now))
        fixed = mock.patch.object(keep.time, "strftime", side_effect=lambda f, t=None: day if f == "%Y%m%d" else "12:00")  # 半夜跑也不跨天
        with fixed, mock.patch.object(keep, "shelf", return_value=to), mock.patch.dict(keep.STATE, clear=True):
            with mock.patch.object(keep.os, "replace", side_effect=OSError("磁盘满了")) as disk:
                def tried():  # 别的存档也走 os.replace，只数备份
                    return sum(str(c.args[1]).endswith(".zip") for c in disk.call_args_list)
                keep.save(self.home, to, day, keep.STATE, wait=True)
                later(0)
                self.assertEqual((tried(), part.news(now)), (1, None))
                hut.nook_open(part)
                part.win.top.withdraw()
                self.assertIn("会自动再试", " ".join(words(part.win.top)))
                self.check_layout(hut, "等着再试", part.win.cv)
                later(9)
                self.assertEqual(tried(), 1)
                for m in (10, 11, 20, 22, 32, 33, 50, 90):
                    later(m)
                self.assertEqual(tried(), 4)  # 早上一次，再试三次
                self.assertIn("没备份成功", part.news(now)[3])
            part.tries, part.again = 0, 0
            later(100)
            later(111)
            self.assertEqual((len(keep.copies(to)), keep.STATE["error"], part.news(now)), (1, "", None))


if __name__ == "__main__":
    unittest.main()