"""Test a locally built, trusted installer using its own interpreter and synthetic profiles."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import hashlib
import importlib.util
import marshal
import os
import re
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import check_release
from windows import build
from src.core.child_env import child_environment
from tests.__main__ import SLOW

RESOURCE = """
$ErrorActionPreference='Stop'
$a=[Reflection.Assembly]::Load([IO.File]::ReadAllBytes($env:COTTAGE_TEST_EXE))
$inStream=$a.GetManifestResourceStream('cottage.zip')
$out=[IO.File]::Create($env:COTTAGE_TEST_ZIP)
try {$inStream.CopyTo($out)} finally {$out.Dispose();$inStream.Dispose()}
"""

RUN = """
import os,sys,unittest
from pathlib import Path
d=Path(os.environ['COTTAGE_TEST_ROOT']).resolve(strict=True)
with open(os.environ['COTTAGE_TEST_REPORT'],'w',encoding='utf-8',buffering=1) as report:
    sys.stderr=sys.stdout=report
    sys.path.insert(0,os.getcwd())
    sys.path.append(str(d/'qa'))
    assert sys.flags.isolated and all(Path(p).resolve().is_relative_to(d) for p in sys.path)
    from src.core import app
    assert Path(app.__file__).resolve(strict=True).parent==d/'app/src/core'
    assert app.cottage.VERSION==os.environ['COTTAGE_VERSION'] and not app.cottage.PROFILE.resolve().is_relative_to(d/'app')
    tests=unittest.defaultTestLoader.loadTestsFromNames(os.environ['COTTAGE_TEST_NAMES'].split())
    result=unittest.TextTestRunner(stream=report).run(tests)
    for test,reason in result.skipped:print("SKIP",test,reason)
    print('COUNT',tests.countTestCases())
    if not result.wasSuccessful():sys.exit(1)
"""



def version_info(path):
    """The details Windows shows in a program's Properties."""
    import ctypes
    api, handle = ctypes.WinDLL("version"), ctypes.c_ulong()
    size = api.GetFileVersionInfoSizeW(str(path), ctypes.byref(handle))
    data = ctypes.create_string_buffer(size or 1)
    if not size or not api.GetFileVersionInfoW(str(path), 0, size, data):
        return {}
    at, length = ctypes.c_void_p(), ctypes.c_uint()

    def read(key):
        found = api.VerQueryValueW(data, ctypes.c_wchar_p(key), ctypes.byref(at), ctypes.byref(length))
        return at.value if found and length.value else None
    if not read("\\VarFileInfo\\Translation"):
        return {}
    page = "%04x%04x" % tuple((ctypes.c_ushort*2).from_address(at.value))
    names = ("ProductName", "ProductVersion", "FileVersion", "CompanyName", "FileDescription")
    return {n: ctypes.wstring_at(p).strip() if (p := read(f"\\StringFileInfo\\{page}\\{n}")) else "" for n in names}


def verify_program(path, version):
    """Code signing needs the same product name and version on every program we compile."""
    info, number = version_info(path), version.split("-")[0]+".0"
    want = dict(ProductName="AI Cottage", ProductVersion=number, FileVersion=number, CompanyName="AI Cottage Contributors")
    wrong = [k for k, v in want.items() if info.get(k) != v]+([] if info.get("FileDescription") else ["FileDescription"])
    if wrong:
        raise ValueError("Missing or wrong program details: "+Path(path).name+" "+", ".join(wrong))


def run(folder, env, name):
    """One test file in its own process with the bundled interpreter."""
    report = folder/(name+".txt")
    done = subprocess.run([folder/"runtime/pythonw.exe","-I","-B","-X","utf8","-c",RUN], cwd=folder/"app",
                          env=dict(env,COTTAGE_TEST_NAMES=name,COTTAGE_TEST_REPORT=str(report)),
                          timeout=600, creationflags=subprocess.CREATE_NO_WINDOW)
    text = report.read_text(encoding="utf-8") if report.exists() else ""
    return int((re.findall(r"^COUNT (\d+)", text, re.M) or [0])[-1]), done.returncode == 0, text


def verify_checksums(path, outputs):
    pending = {p.name: p for p in outputs}
    for line in path.read_text(encoding="ascii").splitlines():
        digest, name = line.split(maxsplit=1)
        item = pending.pop(name, None)
        if item is None or hashlib.sha256(item.read_bytes()).hexdigest() != digest:
            raise ValueError("Unexpected release file or checksum mismatch: "+name)
    if pending:
        raise ValueError("Missing checksums")


def verify_portable(installed, portable):
    expected = {"Start.cmd": build.START, "portable.txt": build.MARK}
    for name in installed.namelist():
        if name != "AI Cottage.exe":
            key = name.removeprefix("app/")
            if key in expected:
                raise ValueError("Repeated target: "+key)
            expected[key] = installed.read(name)
    if len(portable.namelist()) != len(expected) or set(portable.namelist()) != set(expected):
        raise ValueError("Portable file list mismatch")
    for key, data in expected.items():
        if portable.read(key) != data:
            raise ValueError("Unexpected portable contents: "+key)


def smoke_portable(folder, archive, env):
    # Exercise the runner's short TEMP spelling on desktops that support 8.3 names.
    import ctypes
    buf = ctypes.create_unicode_buffer(2048)
    size = ctypes.WinDLL("kernel32").GetShortPathNameW(str(folder), buf, len(buf))
    if 0 < size < len(buf) and Path(buf.value).samefile(folder):
        folder = Path(buf.value)
    home = folder/"Portable 小屋"
    home.mkdir()
    sentinel = b'{"monitor":false,"language":"en"}'
    settings = home/"settings.json"
    settings.write_bytes(sentinel)
    with zipfile.ZipFile(archive) as z:
        z.extractall(home)
    # A portable upgrade can leave the previous flat modules on disk.
    (home/"app.py").write_text("raise RuntimeError('stale module')", encoding="utf-8")
    code = """
import os, sys
from pathlib import Path
sys.path.insert(0,os.getcwd())
from src.core import app
from src.art import art, lens
# A Windows runner can spell the same directory with its 8.3 alias.
assert app.cottage.ROOT == app.cottage.PROFILE == Path.cwd().resolve(strict=True)
assert app.cottage.VERSION == os.environ['COTTAGE_VERSION']
assert not any(app.cottage.preferences({})[k] for k in ('monitor','weather','approval'))
for who in art.LOOK:
    assert lens.panel(who, 'read', 3).png()
"""
    # pythonw normally discards tracebacks. Capture only this synthetic smoke test.
    report = folder/"portable-test.txt"
    probe = "import sys\nsys.stderr = open(sys.argv[1], 'w', encoding='utf-8')\n" + code
    done = subprocess.run([home/"runtime/pythonw.exe", "-I", "-B", "-X", "utf8", "-c", probe, str(report)],
                          cwd=home, env=env, timeout=60, creationflags=subprocess.CREATE_NO_WINDOW)
    if done.returncode:
        detail = report.read_text(encoding="utf-8")[-1500:] if report.exists() else "No traceback"
        raise RuntimeError(f"Portable test failed ({done.returncode})\n{detail}")
    if settings.read_bytes() != sentinel:
        raise ValueError("Portable upgrade changed settings")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("setup", type=Path)
    args = parser.parse_args()
    target = args.setup.resolve(strict=True)
    root = target if target.is_dir() else target.parent
    exe, portable, source = [root/(build.NAME+suffix) for suffix in ("-setup.exe","-win-x64.zip","-source.zip")]
    if target not in (root, exe):
        raise ValueError("Expected the release directory or its installer")
    verify_checksums(root/"SHA256SUMS.txt", [exe, portable, source])
    files = dict(check_release.index())
    check_release.check(files.items())
    archived = list(check_release.archive(source))
    check_release.check(archived)
    # Git applies the two CRLF attributes to command files during archive.
    expected = {name: body.replace(b"\n", b"\r\n") if name in ("Configure.cmd","Start.cmd") else body
                for name, body in files.items()}
    if dict(archived) != expected:
        raise ValueError("Source ZIP does not match the reviewed index")
    with tempfile.TemporaryDirectory(prefix="AI 小屋 QA ") as name:
        folder = Path(name).resolve(strict=True)
        payload = folder/"payload.zip"
        env = child_environment("system")
        shell = Path(os.environ["SystemRoot"])/"System32/WindowsPowerShell/v1.0/powershell.exe"
        subprocess.run([shell, "-NoProfile", "-NonInteractive", "-Command", RESOURCE],
                       env=dict(env,COTTAGE_TEST_EXE=str(exe),COTTAGE_TEST_ZIP=str(payload)),
                       creationflags=subprocess.CREATE_NO_WINDOW, check=True, timeout=60)
        with zipfile.ZipFile(payload) as z:
            for path in z.namelist():
                if ":" in path or "\\" in path or ".." in path.split("/") or not (
                        path.startswith(("app/", "runtime/")) or path=="AI Cottage.exe"):
                    raise ValueError("Unexpected installer entry")
                if path.endswith(".pyc") and path.startswith("app/"):
                    name, blob = importlib.util.source_from_cache(path[4:]).replace(chr(92), "/"), z.read(path)
                    if blob[8:16]!=importlib.util.source_hash(files[name]) or marshal.loads(blob[16:])!=compile(files[name],name,"exec",dont_inherit=True):
                        raise ValueError("Compiled file does not match its source: "+path)
                elif path.startswith("app/") and path!="app/ApprovalWatch.exe":
                    if z.read(path)!=files[path[4:]]:
                        raise ValueError("Source mismatch: "+path)
            with zipfile.ZipFile(portable) as archive:
                verify_portable(z, archive)
            z.extractall(folder)
        for program in (exe, folder/"AI Cottage.exe", folder/"app/ApprovalWatch.exe"):
            verify_program(program, build.NAME.removeprefix("AI-Cottage-v"))
        for path,body in files.items():
            if path.startswith("tests/") or path in ("scripts/check_release.py", ".github/workflows/test.yml",
                                                    "windows/test_bundle.py", "windows/build.py", "windows/Setup.cs"):
                target = folder/"qa"/path
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(body)
        env = child_environment("launcher")
        for key in ("USERPROFILE","LOCALAPPDATA","APPDATA","HOME","CODEX_HOME","CLAUDE_CONFIG_DIR","TEMP","TMP"):
            (folder/key).mkdir()
            env[key]=str(folder/key)
        env["PATH"]=str(Path(os.environ["SystemRoot"])/"System32")
        env["COTTAGE_TEST_ROOT"]=str(folder)
        env["COTTAGE_VERSION"]=build.NAME.removeprefix("AI-Cottage-v")
        smoke_portable(folder, portable, env)
        print("Checksums, source, portable files and isolated portable upgrade OK", flush=True)
        # Force paths that cannot be represented by legacy Windows ANSI code pages.
        install_temp = folder/"TEMP"/"安装 🏡"
        install_temp.mkdir()
        verify = subprocess.run([exe,"--verify"], env=dict(env, TEMP=str(install_temp), TMP=str(install_temp)),
                                cwd=folder, timeout=120, creationflags=subprocess.CREATE_NO_WINDOW)
        if verify.returncode:
            failure = next(install_temp.glob("Cottage QA */test-error.txt"), None)
            detail = failure.read_text(encoding="utf-8")[:1200].replace(str(folder), "<QA>") if failure else ""
            raise RuntimeError(f"Installer verification failed ({verify.returncode}) {detail}")
        print("Unicode install, launch, uninstall and save retention OK", flush=True)
        slow = ["tests.test_"+n for n in SLOW]  # start these first so nothing waits for them at the end
        names = sorted(("tests."+Path(n).stem for n in files if n.startswith("tests/test_")), key=lambda n: (n not in slow, n))
        jobs = max(2, min(8, (os.cpu_count() or 4)//2))
        with ThreadPoolExecutor(jobs) as pool:
            results = list(pool.map(lambda name: run(folder, env, name), names))
        total = sum(n for n, _, _ in results)
        for (count, ok, text), name in zip(results, names):
            for line in text.splitlines():
                if line.startswith("SKIP "):print(line)
            if not ok or not count:
                print(name, text[-3000:])
        print(f"{total} tests from the installed files")
        if total < 700 or not all(count and ok for count, ok, _ in results):
            raise SystemExit("Bundle test failed")


if __name__ == "__main__":
    main()
