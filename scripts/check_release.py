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
build_helper.py scripts/check_release.py scripts/make_banner.py docs/release-v0.3.6-beta.md docs/release-v0.4.0-beta.md
docs/index.html windows/Setup.cs windows/build.py windows/README.md
""".split())
# Only include exact, visually reviewed captures from a temporary profile. The banners come from make_banner.py.
CAPTURES = {
    "docs/media/workbench-en.gif": "39d094afc2f3ce757e406bec38cf1cf6c81aa145e8ef09003468178f1a4f88c8",
    "docs/media/workbench.gif": "df6df193f6d469a706c5adc6b22ba6ab09291b77abf0a03866742958540a6c8c",
    "assets/logo.png": "512bc09ba89c122ed690117848877c92014bafdc6cf4fca98b76191e9731415e",
    "icon.ico": "4a95956fe81751be31cecc711d7aeb2240013bc9b8974cb64b2c9660430a1013",
    "docs/media/banner.png": "c26d182dff16f04d0a1f3aa95ad48df16314f235a2d50dba1dfd5d1194366554",
    "docs/media/banner.zh-CN.png": "3d201372cdee155d586fc4c6dab0c804433285a1aa1848bede9ddcf08c4b21b4",
    "docs/media/social-preview.png": "22e6695c47c38304b4d8aa689f1c7b8d996d81ebf6906c71289417a752d1333b",
    "docs/media/intro-en.png": "88c21bec1423aaec68ee01dbd3ffccb848d2d3f11b6f4541e26037423beceebf",
    "docs/media/intro.png": "4ff67e94db289fe19c084a55e6660d83249ca7c52a8284ca338a6b2c1aa11f1a",
    "docs/media/chat.png": "245a214b7fc45070c64ad3d5e8f4d84bdb5a31869a0a061e059826376014c19d",
    "docs/media/cities.png": "5119242d9007c535d1ffda2280bcdd8d347bffb42c0dc94e6fd89edf394c0035",
    "docs/media/cottage.png": "5c2a95c4a51be30921045d8dba89e8e4d4394a0f9a870ef62c147218f7c56545",
    "docs/media/movie.gif": "9ae1fc71b351d9e26b5f49ab25f23ecee1bcd09a3f81b863ca512d4f0e776f01",
    "docs/media/mini.png": "4081cb53b5f126ab49eabd82c0ad204eafa0208492eb075a8dd4b43357f5d343",
    "docs/media/studio.png": "5f8c784b4f9ba8cec0c599ec58a50d0e98245f4b82fe658523ba14da9fb0a8c6",
    "docs/media/cottage-en.png": "44925a7f0dbb4f21c53d071b86f2fc8151631dcf7a1eb61403e12bcfb967e5af",
    "docs/media/mini-en.png": "f460f73368109f4dc4590a3a3d0b5793da7508080e99cb9ace7312aaf3a3076d",
    "docs/media/chat-en.png": "0b096e49880b573c8ee4b631bd6e47acb62941536dedcf93491221d7b44a4030",
    "docs/media/movie-en.gif": "d238b656c06eb2e2469a10cc5d7d0236acd4a2c8b7b28d7f1db0e327a41d3940",
    "docs/media/studio-en.png": "a1e649ff7f3378db2b5544ecb6e1bc8aacf20b72ab5dfe1691fcd31d622e7dbc",
}
FIXED.update(CAPTURES)
# A new file requires review in both .gitignore and this list.
FIXED.update("""
windows/runtime.sha256 windows/test_bundle.py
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
