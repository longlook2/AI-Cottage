"""并排跑测试：在项目文件夹运行 python -m tests，每个文件一个进程。
只跑几个就写文件名：python -m tests test_app keep"""
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLOW = "english_windows japanese_windows korean_windows spanish_windows french_windows german_windows intro languages app theatre focus english seat notes study".split()  # 先跑慢的，最后不用等它们


def pick(names):
    """文件名写全写短都行。写错了直接报，不当成通过。"""
    have = {p.stem: p for p in sorted(HERE.glob("test_*.py"))}
    if not names:
        return list(have)
    want = [re.split(r"[\\/.]", re.sub(r"\.py$", "", n))[-1] for n in names]
    want = [n if n.startswith("test_") else "test_" + n for n in want]
    if missing := [n for n in want if n not in have]:
        sys.exit("没有这个测试文件：" + "、".join(missing))
    return list(dict.fromkeys(want))


def run(name):
    start = time.time()
    try:
        r = subprocess.run([sys.executable, "-X", "utf8", "-B", "-m", "unittest", "tests." + name], cwd=HERE.parent, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)  # 电脑忙时，最慢的一组能到五分钟
        code, out = r.returncode, r.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired as e:
        code, out = 1, (e.stdout or b"").decode("utf-8", "replace") + "\n超过十分钟没跑完"
    return name, code, out, time.time() - start


def main(names):
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    names, start, count, bad = pick(names), time.time(), 0, []
    with ThreadPoolExecutor(max(2, min(8, (os.cpu_count() or 4) // 2))) as pool:
        names.sort(key=lambda n: SLOW.index(n[5:]) if n[5:] in SLOW else len(SLOW))
        for name, code, out, spent in pool.map(run, names):
            n = int((re.findall(r"Ran (\d+) test", out) or [0])[-1])
            count += n
            skipped = re.search(r"OK \(skipped=(\d+)\)", out)
            if skipped:
                print(f"{name} 跳过 {skipped.group(1)} 项", flush=True)
            if code or not n:  # 一项都没跑到也算失败
                why = re.findall(r"^(?:FAIL|ERROR): (\w+)", out, re.M)
                bad.append(name + "（" + ("、".join(why) or out.strip().splitlines()[-1] if out.strip() else "没有输出") + "）")
                print(f"\n---- {name} ----\n{out.strip()[-6000:]}\n")
            print(f"{'失败' if code or not n else '通过'}  {name:<20}{n:>4} 项 {spent:5.1f} 秒", flush=True)
    print(f"共 {count} 项，{time.time() - start:.1f} 秒")
    print("失败：" + "；".join(bad) if bad else "全部通过")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
