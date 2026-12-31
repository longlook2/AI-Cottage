import hashlib
import io
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from tests.hut import Room, words


class Beta(Room):
    def test_language_and_setup(self):
        hut = self.open(language="en", mini=False)
        hut.update()
        self.assertIn("More", list(words(hut.root)))
        from src.ui.onboarding import Setup
        dialog = Setup(hut.root, hut.home, hut.settings)
        self.assertIn("Save", list(words(dialog.win)))
        dialog.lang.set("zh")
        dialog.draw()
        self.assertIn("保存", list(words(dialog.win)))
        dialog.win.destroy()

    def test_verified_import(self):
        from src.core import models
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "model.gguf")
            sha = hashlib.sha256(b"GGUF").hexdigest()
            for blob in (b"bad!", b"GGU", b"GGUFextra"):
                with self.assertRaises(ValueError):
                    models.copy_verified(io.BytesIO(blob), path, 4, sha, threading.Event())
                self.assertFalse(list(Path(folder).iterdir()))
            models.copy_verified(io.BytesIO(b"GGUF"), path, 4, sha, threading.Event())
            self.assertEqual(path.read_bytes(), b"GGUF")
            with self.assertRaises(FileExistsError):
                models.copy_verified(io.BytesIO(b"GGUF"), path, 4, sha, threading.Event())

    def test_cancel_and_probe(self):
        from src.core import models
        flag = threading.Event()
        flag.set()
        with self.assertRaises(InterruptedError):
            models.copy_verified(io.BytesIO(b"data"), Path(self.home, "demo"), 4, "", flag)
        with patch("src.core.hearth.gpu_guard", return_value=("显卡不可用", 0)):
            self.assertIn("GPU", models.probe(Path(self.home), "en"))

    def test_save_and_skip_welcome(self):
        from src.ui.onboarding import Setup, welcome
        from src.usage.records import load_save
        hut = self.open(language="zh", mini=True)
        dialog = Setup(hut.root, hut.home, hut.settings, hut.build)
        dialog.switch("en")
        dialog.local.set(True)
        dialog.finish()
        saved = load_save(Path(self.home, "settings.json"))
        self.assertEqual(saved["language"], "en")
        self.assertEqual(saved["local_chat"], "智能")
        self.assertTrue(saved["mini"])
        self.assertFalse(saved["weather"])
        with patch("src.ui.onboarding.tk.Tk", side_effect=AssertionError):
            self.assertTrue(welcome(self.home))

    def test_download_with_fake_response(self):
        from src.core import hearth, models
        root = Path(self.home, "engine")
        data = b"GGUF"
        spec = ("fake", len(data), hashlib.sha256(data).hexdigest(), "revision")
        with patch.dict(models.SPECS, {"4B": spec}), patch("src.core.models.urllib.request.urlopen", return_value=io.BytesIO(data)) as request:
            models.install(root, "4B", None, threading.Event(), lambda pct: None)
            self.assertIn("/revision/", request.call_args.args[0])
            self.assertFalse(hearth.available(root))
            (root / "cuda").mkdir()
            (root / "cuda" / "llama-completion.exe").touch()
            self.assertEqual(hearth.available(root), ["4B"])
