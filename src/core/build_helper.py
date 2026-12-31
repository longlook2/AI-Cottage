"""Build the optional read-only Windows UI Automation helper locally, with the compiler that ships with Windows."""
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def tools():
    """The compiler and the assemblies it needs, or None."""
    base = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "Microsoft.NET"
    for arch in ("Framework64", "Framework"):
        sdk = base / arch / "v4.0.30319"
        refs = [sdk / "WPF" / (name + ".dll") for name in ("UIAutomationClient", "UIAutomationTypes", "WindowsBase")]
        if (sdk / "csc.exe").is_file() and all(f.is_file() for f in refs):
            return sdk / "csc.exe", refs


def build(root=ROOT):
    """Compile beside the old file, then swap it in, so a failed build leaves nothing half done."""
    found, new = tools(), Path(root) / "ApprovalWatch.new.exe"
    if not found:
        return False
    try:
        subprocess.run([str(found[0]), "/nologo", "/codepage:65001", "/optimize+", "/out:" + str(new),
                        *("/reference:" + str(f) for f in found[1]), str(ROOT / "windows/ApprovalWatch.cs")],
                       cwd=root, check=True, capture_output=True, timeout=60, creationflags=subprocess.CREATE_NO_WINDOW)
        os.replace(new, Path(root) / "ApprovalWatch.exe")
        return True
    except (OSError, subprocess.SubprocessError):
        new.unlink(missing_ok=True)
        return False


if __name__ == "__main__":
    if not build():
        raise SystemExit("Requires .NET Framework 4.x with WPF and csc.exe on Windows.")
    print("ApprovalWatch.exe is ready.")
