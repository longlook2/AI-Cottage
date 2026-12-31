"""Synthetic data only. No real client or user profile is required."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from src.core import keep
from src.team import team_bridge


class Privacy(unittest.TestCase):
    def test_child_allowlist(self):
        values = dict(USERPROFILE="home", SystemRoot="sys", PATH="bin", LOCALAPPDATA="local",
                      GITHUB_TOKEN="dummy", NOTION_TOKEN="dummy", NEW_SERVICE="dummy",
                      HF_TOKEN="dummy", AWS_SESSION_TOKEN="dummy", HTTP_PROXY="dummy",
                      PYTHONPATH="dummy", LLAMA_ARG_PROMPT="dummy")
        with patch.dict(os.environ, values, clear=True):
            env=team_bridge.environment()
            self.assertEqual(env["USERPROFILE"], "home")
            self.assertEqual(env["PATH"], "bin")
            self.assertNotIn("dummy",env.values())
            from src.core.child_env import child_environment
            for name in ("model","pdf","approval","launcher","system","cli"):
                extra=child_environment(name)
                self.assertNotIn("dummy",extra.values())
                self.assertEqual(extra["SYSTEMROOT"],"sys")
            with self.assertRaises(ValueError):child_environment("unknown")

    def test_quiz_backup_uses_the_actual_deck_path(self):
        from src.life import cards
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            deck = cards.Deck(home / 'team_private' / 'books')
            deck.path.parent.mkdir(parents=True, exist_ok=True)
            deck.path.write_bytes(b'quiz progress')
            archive = home / 'backup.zip'
            keep.write(archive, keep.collect(home))
            with zipfile.ZipFile(archive) as z:
                self.assertEqual(z.read(deck.path.relative_to(home).as_posix()), b'quiz progress')

    def test_backup_allowlist(self):
        with tempfile.TemporaryDirectory() as temp:
            home=Path(temp)
            wanted={'social.json','memories.json','agenda.json','life_logs/2026-12-28.json',
                    'team_private/books/abcdef123456.bin','team_private/books/shelf.bin',
                    'team_private/quiz.bin','muse_budget.json','promises.json'}
            blocked={'team_private/last.bin','team_private/notion.bin','team_private/muse.bin',
                     'team_private/gemini.bin','work.json','history.json','limits.json','secret.json',
                     'team_private/books/random.bin','life_logs/private.json','life_logs/2000-99-00.json',
                     'team_private/unused.bin','wharf-weather-city.json'}
            for name in wanted|blocked:
                p=home/name
                p.parent.mkdir(exist_ok=True,parents=True)
                p.write_bytes(b'fixture')
            self.assertEqual(set(keep.collect(home)),wanted)
            self.assertTrue(all((home/n).exists() for n in blocked))

    def test_old_backup_removal_is_manual_and_atomic(self):
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)
            z=folder/'存档-20261227.zip'
            other=folder/'unrelated.zip'
            payload={'team_private/last.bin':b'protected','memories.json':b'{}','other.txt':b'other'}
            keep.write(z,payload)
            other.write_bytes(z.read_bytes())
            with patch.object(keep.os,'replace',side_effect=OSError('busy')):
                with self.assertRaises(OSError):keep.remove_old_tasks(folder)
            self.assertEqual(z.read_bytes(),other.read_bytes())
            self.assertEqual(keep.remove_old_tasks(folder),1)
            self.assertEqual(keep.remove_old_tasks(folder),0)
            with zipfile.ZipFile(z) as src:
                self.assertEqual({k:src.read(k) for k in src.namelist()},
                                 {'memories.json':b'{}','other.txt':b'other'})
            with zipfile.ZipFile(other) as src:
                self.assertIn('team_private/last.bin',src.namelist())
