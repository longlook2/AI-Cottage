"""Build setup.exe, a portable ZIP, a source ZIP and checksums into a new folder. Use a clean, trusted CPython install."""
import argparse
import hashlib
import importlib.util
import io
import marshal
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
NAME = "AI-Cottage-v0.5.4-beta"
START = b'@echo off\r\ncd /d "%~dp0"\r\nstart "" "%~dp0runtime\\pythonw.exe" -I -B -X utf8 "%~dp0open.pyw" %*\r\n'
MARK = "This copy keeps saves in this folder. Keep this file.\r\n便携版的存档就在这个文件夹里。请保留此文件。\r\n".encode()
PY = Path(sys.base_prefix)
CSC = Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
RUNTIME = """pythonw.exe python314.dll python3.dll vcruntime140.dll vcruntime140_1.dll LICENSE.txt""".split()
DLLS = """_asyncio _bz2 _ctypes _decimal _elementtree _hashlib _lzma _multiprocessing
_overlapped _queue _socket _sqlite3 _ssl _tkinter _uuid _wmi _zoneinfo _zstd
pyexpat select unicodedata winsound""".split()
DOCS = """icon.ico LICENSE CONTRIBUTING.md README.md README.zh-CN.md PRIVACY.md SECURITY.md CODE_SIGNING.md CHANGELOG.md
requirements-pdf.txt examples/agenda.example.json windows/README.md assets/logo.png windows/ApprovalWatch.cs""".split()
LIBS = """libcrypto-3 libffi-8 libssl-3 libtommath sqlite3 tcl90 tcl9tk90 zlib1""".split()


def reviewed_sources(folder):
    sys.path.insert(0, str(ROOT))
    from scripts import check_release
    if subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=normal"], cwd=ROOT):
        raise SystemExit("Build from a reviewed, clean checkout")
    files = dict(check_release.index())
    check_release.check(files.items())
    for name, body in files.items():
        path = folder/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    return sorted(files)


def locked_runtime(source):
    files = {}
    for line in (source/"windows/runtime.sha256").read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ", 1)
        path = (PY/name).resolve()
        if not path.is_relative_to(PY.resolve()) or name in files or path.is_symlink():
            raise ValueError("Unexpected runtime path")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("Runtime changed, review before building: " + name)
        files[name] = data
    return files


def shipped(name):
    """Only the runtime packages and desktop entry point ship in the Windows builds."""
    return name == "open.pyw" or (name.startswith("src/") and name.endswith(".py"))


def compiled(name, body):
    """The .pyc Python looks for. It checks the source hash before using it, so an edited .py still wins."""
    code = compile(body, name, "exec", dont_inherit=True)
    return importlib.util.MAGIC_NUMBER + (3).to_bytes(4, "little") + importlib.util.source_hash(body) + marshal.dumps(code)


def compile_exe(source, dest, define, files):
    subprocess.run([CSC, "/nologo", "/target:winexe", "/optimize+", "/platform:x64",
                    "/codepage:65001", "/define:"+define, "/out:"+str(dest),
                    "/win32icon:"+str(source/"icon.ico"), "/reference:System.IO.Compression.dll",
                    "/reference:System.IO.Compression.FileSystem.dll",
                    "/reference:System.Windows.Forms.dll", "/reference:System.Drawing.dll",
                    *["/resource:"+str(p)+","+p.name for p in files],
                    source/"windows/Setup.cs"], check=True)


def pack(tmp, source, names):
    locked = locked_runtime(source)
    std = tmp/"python314.zip"
    with zipfile.ZipFile(std, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as lib:
        for name in sorted(locked):
            if name.startswith("Lib/") and name.endswith(".py"):
                lib.writestr(name[4:], locked.pop(name))
    payload = tmp/"cottage.zip"
    with zipfile.ZipFile(payload, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in RUNTIME:
            z.writestr("runtime/"+name, locked.pop(name))
        for name in [k+".pyd" for k in DLLS]+[k+".dll" for k in LIBS]:
            z.writestr("runtime/DLLs/"+name, locked.pop("DLLs/"+name))
        for stem in ("libtcl", "libtk"):
            name, = [n for n in locked if n.startswith("tcl/"+stem+"9.") and n.endswith(".zip")]
            data = locked.pop(name)
            z.writestr("runtime/"+name, data)
            with zipfile.ZipFile(io.BytesIO(data)) as src:
                doc, = [k for k in src.namelist() if k.endswith("/license.terms")]
                z.writestr("runtime/"+stem+"-license.txt", src.read(doc))
        if locked:
            raise ValueError("Unexpected runtime files")
        z.write(std, "runtime/python314.zip")
        z.writestr("runtime/python314._pth", b"python314.zip\r\nDLLs\r\n.\r\n")
        for name in names:
            if shipped(name):
                z.write(source/name, "app/"+name)
                if name.endswith(".py"):  # opens faster and needs about 3 MB less memory
                    z.writestr(Path(importlib.util.cache_from_source("app/"+name, optimization="")).as_posix(), compiled(name, (source/name).read_bytes()))
        for name in names:
            if name not in DOCS and not name.startswith("docs/"):
                continue
            z.write(source/name, "app/"+name)
        refs = ["/reference:"+str(CSC.parent/"WPF"/(name+".dll"))
                for name in ("UIAutomationClient", "UIAutomationTypes", "WindowsBase")]
        subprocess.run([CSC, "/nologo", "/target:exe", "/optimize+", "/codepage:65001",
                        "/out:"+str(tmp/"ApprovalWatch.exe"), *refs, source/"windows/ApprovalWatch.cs"], check=True)
        z.write(tmp/"ApprovalWatch.exe", "app/ApprovalWatch.exe")
        manifest = tmp/"files.txt"
        manifest.write_text("\n".join(z.namelist()+["AI Cottage.exe"]), encoding="utf8", newline="\n")
        launcher = tmp/"AI Cottage.exe"
        compile_exe(source, launcher, "LAUNCH", [manifest])
        z.write(launcher, launcher.name)
    return payload, manifest


def portable(payload, dest):
    """Same files as the installer, laid out flat so a new ZIP can be extracted over an older portable copy."""
    with zipfile.ZipFile(payload) as src, zipfile.ZipFile(dest, "x", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in src.namelist():
            if name != "AI Cottage.exe":
                z.writestr(name.removeprefix("app/"), src.read(name))
        z.writestr("Start.cmd", START)
        z.writestr("portable.txt", MARK)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path, help="a new folder outside the checkout")
    dest = parser.parse_args().output.resolve()
    if sys.version_info[:3] != (3,14,11) or sys.maxsize < 2**32:
        raise SystemExit("Build with 64-bit CPython 3.14.11")
    if dest.is_relative_to(ROOT):
        raise SystemExit("Choose a folder outside the checkout")
    dest.mkdir()
    made = [dest/(NAME+end) for end in ("-setup.exe", "-win-x64.zip", "-source.zip")]
    with tempfile.TemporaryDirectory(prefix="cottage-build-") as work:
        tmp = Path(work)
        source = tmp/"verified"
        files = reviewed_sources(source)
        resources = pack(tmp, source, files)
        compile_exe(source, made[0], "SETUP", resources)
        portable(resources[0], made[1])
    subprocess.run(["git", "archive", "--format=zip", "--prefix=AI-Cottage/", "-o", made[2], "HEAD"], cwd=ROOT, check=True)
    with (dest/"SHA256SUMS.txt").open("x", encoding="ascii", newline="\n") as sums:
        for path in made:
            sums.write(hashlib.sha256(path.read_bytes()).hexdigest()+"  "+path.name+"\n")
            print(path.name, path.stat().st_size)


if __name__ == "__main__":
    main()
