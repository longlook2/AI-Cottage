"""Draw the README banners and the social preview from the cottage's own pixel art. Text is set by Microsoft Edge."""
import base64
from pathlib import Path
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
from src.art.art import Pixels, cat, person  # noqa: E402
from src.art.river import ferry, harbour, train  # noqa: E402

ZOOM = 4
FONT = '"Segoe UI","Microsoft YaHei UI",sans-serif'
# name: width, height, skyline centre, first resident, title size, [title, line, small print]
SHEETS = {
    "banner.png": (430, 120, 292, 236, 104,
                   ["AI Cottage", "See what Claude and Codex are up to,<br>with four pixel residents for company", "Windows · Python · MIT"]),
    "banner.zh-CN.png": (430, 120, 292, 236, 112,
                         ["AI 小屋", "一眼看到 Claude 和 Codex 在忙什么，<br>还有四位像素伙伴陪你干活", "Windows · Python · MIT"]),
    "social-preview.png": (320, 160, 208, 126, 96,
                           ["AI Cottage", "See what Claude and Codex are up to,<br>with four pixel residents for company",
                            "AI 小屋 · 一眼看到 Claude 和 Codex 在忙什么"]),
}


def stamp(page, p, x, y):
    """Copy a sprite, blending its translucent pixels."""
    for j in range(p.h):
        for i in range(p.w):
            r, g, b, a = p.buf[(j * p.w + i) * 4:(j * p.w + i) * 4 + 4]
            if a and 0 <= x + i < page.w and 0 <= y + j < page.h:
                page.rect(x + i, y + j, 1, 1, "#%02x%02x%02x%02x" % (r, g, b, a))


def telescope(page, x, y):
    R = page.rect
    for i in range(12):
        R(x - i // 2, y + i, 2, 1, "#3a2a3c"), R(x + 1 + i // 2, y + i, 2, 1, "#3a2a3c")
    for i in range(9):
        R(x - 8 + i * 2, y - i // 2, 3, 5, "#2d3c66")
        R(x - 8 + i * 2, y - i // 2, 3, 1, "#5877ad")
    R(x - 10, y + 1, 3, 3, "#ffc97c"), R(x + 1, y - 2, 2, 5, "#ffc97c"), R(x + 10, y - 5, 2, 6, "#92d9f5")


def scene(width, height, centre, first):
    reach = .95 if width > 400 else 1.3
    page = Pixels(width, height, "#141022")
    deck = height - 33
    stamp(page, harbour(centre * 2, deck + 4, "night", "clear"), 0, 0)
    bank = (deck + 4) * 4 // 5
    stamp(page, train(), centre + 60, bank - 12)
    stamp(page, ferry(1), first - 44, bank + 1)
    R = page.rect
    R(0, deck, width, 33, "#8a5746")
    for j in range(0, 33, 8):
        R(0, deck + j, width, 1, "#6d4340"), R(0, deck + j + 1, width, 1, "#a06a50")
        for i in range(j // 8 % 2 * 17 + 5, width, 34):
            R(i, deck + j, 1, 8, "#6d4340")
    for x in range(8, width, 38):  # railing and lamps
        R(x, deck - 9, 2, 10, "#3a2a3c"), R(x - 1, deck - 12, 4, 4, "#ffdf9a"), R(x - 3, deck - 14, 8, 8, "#ffd08030")
    R(0, deck - 6, width, 1, "#3a2a3c"), R(0, deck - 2, width, 1, "#3a2a3c")
    for x in range(width):  # keep the words readable, residents stay bright
        a = round(225 * max(0, min(1, 1.35 - x / (first * reach))))
        if a:
            R(x, 0, 1, height, "#110f20%02x" % a)
    feet = height - 12
    for i, (who, pose, face) in enumerate((("claude", "wave", "down"), ("gpt", "book", "down"), ("muse", "stand", "down"))):
        stamp(page, person(who, pose, face), first + i * 40, feet - 33)
    telescope(page, first + 163, feet - 15)
    stamp(page, person("gemini", "stand", "right"), first + 126, feet - 33)
    stamp(page, cat("sit", "right"), first + 22, feet - 12)
    return page


def html(page, size, words):
    title, line, small = words
    data = base64.b64encode(page.png()).decode()
    wide = page.w > 400
    return f"""<!doctype html><meta charset="utf-8"><style>
*{{margin:0;box-sizing:border-box}}body{{width:{page.w * ZOOM}px;height:{page.h * ZOOM}px;overflow:hidden;position:relative;font-family:{FONT};color:#fff1d4}}
img{{position:absolute;inset:0;width:100%;height:100%;image-rendering:pixelated}}
div{{position:absolute;left:{72 if wide else 64}px;top:{0 if wide else 56}px;{"height:100%;display:flex;flex-direction:column;justify-content:center" if wide else ""}}}
h1{{font-size:{size}px;line-height:1.1;font-weight:800;letter-spacing:-2px;text-shadow:0 5px #71506b}}
p{{font-size:{38 if wide else 34}px;line-height:1.4;font-weight:600;margin-top:20px;color:#f3f2fc}}small{{font-size:26px;margin-top:20px;color:#8ce6c8;font-weight:600;display:block}}
</style><img src="data:image/png;base64,{data}"><div><h1>{title}</h1><p>{line}</p><small>{small}</small></div>"""


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/media"
    edge = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft/Edge/Application/msedge.exe"
    for name, (width, height, centre, first, size, words) in SHEETS.items():
        with tempfile.TemporaryDirectory(prefix="cottage-banner-", ignore_cleanup_errors=True) as tmp:
            source = Path(tmp) / "banner.html"
            source.write_text(html(scene(width, height, centre, first), size, words), encoding="utf-8")
            made = Path(tmp) / name
            subprocess.run([edge, "--headless", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                            "--force-device-scale-factor=1", f"--user-data-dir={Path(tmp) / 'edge'}",
                            f"--window-size={width * ZOOM},{height * ZOOM}", f"--screenshot={made}", source.as_uri()],
                           check=True, timeout=60, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            (out / name).write_bytes(made.read_bytes())
            print(name, (out / name).stat().st_size)


if __name__ == "__main__":
    main()
