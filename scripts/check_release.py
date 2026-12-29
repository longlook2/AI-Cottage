"""Read only the Git index or a source ZIP. Report filenames, never matched text."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FIXED = set("""
.gitignore .gitattributes .github/workflows/test.yml .github/ISSUE_TEMPLATE/bug_report.md ApprovalWatch.cs icon.ico
Start.cmd Configure.cmd requirements-pdf.txt LICENSE README.md README.zh-CN.md 说明.md 更新小屋日程.md
SECURITY.md CONTRIBUTING.md CHANGELOG.md PRIVACY.md examples/agenda.example.json
build_helper.py scripts/check_release.py scripts/make_banner.py docs/release-v0.3.6-beta.md docs/release-v0.4.0-beta.md docs/release-v0.4.1-beta.md
docs/index.html windows/Setup.cs windows/build.py windows/README.md
""".split())
# Only include exact, visually reviewed captures from a temporary profile. The banners come from make_banner.py.
CAPTURES = {
    "docs/media/quick-en.png": "45ad2d1ee8895fa599cb6b890d1a929b7b2dc7e9745a83a72f2c8c6eb97819cd",
    "docs/media/quick.png": "911605b7bb346b718f11cbf05c9644564bb2cc65fa6a3db616f71ad244c160ef",
    "docs/media/myroom-en.png": "f8a09cd57c8db63034151ee28b2b2be896162d897542c7fd17c8b3bcae306acb",
    "docs/media/myroom.png": "7f2bc429ad5de261b3da2619d2f45489b36a479b7bc53292c6abcd2487b7f572",
    "docs/media/workbench-en.gif": "a95c1c14049b7e7a87dc363c6d79286d481dace251e4fdcd7759ee7a80865249",
    "docs/media/workbench.gif": "fd9f783208a37a434e498f9e76b3712b34d062d7dac0df9ead32a0f0d22a676b",
    "assets/logo.png": "512bc09ba89c122ed690117848877c92014bafdc6cf4fca98b76191e9731415e",
    "icon.ico": "4a95956fe81751be31cecc711d7aeb2240013bc9b8974cb64b2c9660430a1013",
    "docs/media/banner.png": "11e8da835e55b9a08a5084a5ccbdfb75e29dc3fb0f7d15e61c6d64f5fba91648",
    "docs/media/banner.zh-CN.png": "aa1666cf63501f4e481ba3b0ca247fba172fc2a31b9d6f7b69e54b0f8ded3d01",
    "docs/media/social-preview.png": "3b9f9949a84f967aae3305a96aeeaedb79eb3642ab9d8b3346ea5fc2aced85f5",
    "docs/media/intro-en.png": "608c57c88db5296ed2697ca25d4a47fdb0d332011385eceabd1ca35de100bdf2",
    "docs/media/intro.png": "54fd2f7bca7ffe090080c1d43db0797becc87ea1fe28ec9b708c7e66a4cc77c0",
    "docs/media/chat.png": "1bbe813544d36cb659f91510f6d71b44205a94adf80bc4f3f8b80e24496ea115",
    "docs/media/cities.png": "5119242d9007c535d1ffda2280bcdd8d347bffb42c0dc94e6fd89edf394c0035",
    "docs/media/cottage.png": "79bf5dab2850bc0ffb1f45f516f2b289e73d6203dbaba9bd33358d5ac9351afd",
    "docs/media/movie.gif": "9c8aa0cc913ef4a179159cc8e33299a67c996f287d1a38a32559b3df5e9be802",
    "docs/media/mini.png": "18364062b43a2049079de5d43e950dfdf35ef0e19569ec02eeb606c4522107c2",
    "docs/media/studio.png": "45ff7ad9c39f9e6ef33b7164ff000068c995ef05bc3f72f1432b0ef74dde5a3f",
    "docs/media/cottage-en.png": "84f0118b10c4618eac8208ca76f90db205a4e17e8c62d30299da91893b285b09",
    "docs/media/mini-en.png": "2b3971b6e3f3d780333b779edd53b7c5a24e295d55501324ccb3ab779a41824c",
    "docs/media/chat-en.png": "2671e35e03d1399dd9b7235da579e7bad5062e7cd51ce489cc55c1d9a2db3cb5",
    "docs/media/movie-en.gif": "0a794366a237f71382823f0c52eb68a1c72623aec3a4775fcf309df99bf4e411",
    "docs/media/studio-en.png": "f68f818fdcf45e24c32e2ce899a50e5adda0c6d69237efbaec905bd1fcbfe88e",
}
FIXED.update(CAPTURES)
# A new file requires review in both .gitignore and this list.
FIXED.update("""
windows/runtime.sha256 windows/test_bundle.py
home_words.py shortcuts.py tests/test_quick.py docs/release-v0.5.0-beta.md
doorbell.py gift_art.py owner_friends.py owner_life.py person_card.py resident.py resident_ui.py room_art.py tests/test_doorbell.py tests/test_myroom.py tests/test_owner_life.py tests/test_presents.py tests/test_resident.py
album.py ambient.py app.py approval.py art.py banter.py cards.py chat_ui.py child_env.py codex_state.py
cottage.py crafts.py crafts_art.py crafts_ui.py days.py decor.py dock.py echoes.py focus.py
focus_ui.py guide.py guide_ui.py hearth.py house.py keep.py keep_ui.py launch.py lens.py life.py living.py
lang_de.py lang_es.py lang_fr.py lang_ja.py lang_ko.py intro.py models.py onboarding.py quota_ui.py translations.py
tests/test_beta.py tests/test_city.py tests/test_english.py tests/test_english_windows.py tests/test_french_windows.py tests/test_german_windows.py tests/test_korean_windows.py tests/test_spanish_windows.py tests/test_japanese_windows.py tests/test_languages.py tests/test_intro.py tests/test_public_setup.py tests/test_quota_ui.py tests/test_tour.py
moment_art.py moments.py morning.py motion.py muse.py muse_budget.py nook.py nook_ui.py notes.py notes_ui.py
open.pyw owner_art.py plays.py pocket.py promises.py pulse.py quiz.py quiz_ui.py records.py
reply.py river.py seat.py seat_ui.py shelf.py shelf_ui.py skyline.py social.py social_art.py studio.py
team.py team_audit.py team_bridge.py team_check.py team_pdf.py team_repair.py team_sources.py
team_ui.py team_usage.py tests/__init__.py tests/__main__.py tests/hut.py tests/live.py
tests/test_app.py tests/test_crafts.py tests/test_days.py tests/test_dialogue.py
tests/test_dislikes.py tests/test_echoes.py tests/test_focus.py tests/test_guide.py
tests/test_house.py tests/test_keep.py tests/test_living.py tests/test_memory.py
tests/test_moments.py tests/test_morning.py tests/test_motion.py tests/test_muse_budget.py tests/test_nook.py
tests/test_notes.py tests/test_owner_view.py tests/test_privacy.py tests/test_public.py
tests/test_pulse.py tests/test_quota.py tests/test_release.py tests/test_reply.py
tests/test_seat.py tests/test_study.py tests/test_team.py tests/test_team_audit.py
tests/test_team_sources.py tests/test_term.py tests/test_theatre.py tests/test_topics.py
tests/test_weekly.py tests/test_wharf.py theatre.py theatre_art.py theatre_ui.py topics.py tour.py
weekly.py weekly_ui.py wharf.py wharf_ui.py windows_en.py
""".split())


def allowed(name):
    return name in FIXED


RULES = {
    "credential assignment": (
        r"(?i)\b[\w-]{0,48}(?:api[-_]?key|token|password|passwd|secret|credentials?)"
        r"""['"]?\s*[:=]\s*(?:[rubf]{0,2}['"][^\s'"{}$]{8,}['"]|[a-z0-9_+./=-]{12,}(?=\s*(?:$|[,#;])))"""
    ),
    "authorization": r"(?i)\bbearer\s+[a-z0-9_~+./=-]{14,}",
    "network address": r"(?<![\d.])(?:192\.168\.\d{1,3}|10\.\d{1,3}\.\d{1,3})\.\d{1,3}(?![\d.])",
    "user directory": r"(?i)(?:[a-z]:[\\/]+Users[\\/]+|/home/|/Users/)[\w.-]+",
    "personal identifier": r"(?i)wxid_[a-z0-9]+|collection://[0-9a-f-]+|(?<!\w)[a-f0-9]{32}(?!\w)",
    "private page": r"(?i)notion\.(?:so|com)/[\w/-]*[0-9a-f]{24,}",
    "token": r"(?:sk-[\w-]{18,}|AIza[\w-]{30,}|gh[pousr]_[\w-]{25,}|(?:ntn_|secret_)[\w-]{28,})",
    "private key": r"-----BEGIN (?:\w+ )?PRIVATE KEY-----",
    "email": r"[\w.+-]{1,80}@[\w.-]+\.[a-zA-Z]{2,}",
}


def index():
    def git(*args, data=None):
        return subprocess.check_output(["git", *args], cwd=ROOT, input=data)
    items = []
    for line in git("ls-files", "--stage", "-z").split(b"\0"):
        if not line:
            continue
        header, name = line.split(b"\t", 1)
        mode, oid, stage = header.split()
        if mode not in (b"100644", b"100755") or stage != b"0":
            raise ValueError("Unexpected Git entry")
        items.append((name.decode("utf-8"), oid))
    batch = git("cat-file", "--batch", data=b"".join(oid+b"\n" for _, oid in items))
    for name, oid in items:
        header, batch = batch.split(b"\n", 1)
        key, kind, size = header.split()
        if key != oid or kind != b"blob":
            raise ValueError("Unexpected Git object")
        yield name, batch[:int(size)]
        batch = batch[int(size)+1:]


def archive(filename):
    with zipfile.ZipFile(filename) as z:
        for info in z.infolist():
            if not info.filename.startswith("AI-Cottage/") or ".." in info.filename.split("/"):
                raise ValueError("Unexpected ZIP root")
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("Unexpected link")
            if not info.is_dir():
                yield info.filename.split("/", 1)[1], z.read(info)


def check(files):
    seen, errors = set(), []
    for name, body in files:
        if name in seen or not allowed(name):
            errors.append(f"{name} - review filename")
            continue
        seen.add(name)
        if name in CAPTURES:
            if hashlib.sha256(body).hexdigest() != CAPTURES[name]:
                errors.append(f"{name} - screenshot needs privacy review")
            continue
        try:
            text = body.decode("utf-8")
        except UnicodeError:
            errors.append(f"{name} - unexpected binary content")
            continue
        if name.endswith(".json"):
            json.loads(text)
        if name.endswith(".py") or name.endswith(".pyw"):
            compile(text, name, "exec")
        for category, pattern in RULES.items():
            if re.search(pattern, text):
                errors.append(f"{name} - {category}")
    missing = FIXED.union({"open.pyw", "app.py", "cottage.py", "tests/test_public.py"}) - seen
    errors.extend("Missing " + name for name in sorted(missing))
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Release check OK ({len(seen)} files)")


if __name__ == "__main__":
    check(archive(sys.argv[1]) if len(sys.argv) > 1 else index())
