"""Build the optional read-only Windows UI Automation helper locally."""
import os
from pathlib import Path
import subprocess


def main():
    root = Path(__file__).resolve().parent
    base = Path(os.environ["SystemRoot"]) / "Microsoft.NET"
    for arch in ("Framework64", "Framework"):
        sdk = base / arch / "v4.0.30319"
        compiler = sdk / "csc.exe"
        refs = [sdk / "WPF" / (name + ".dll") for name in
                ("UIAutomationClient", "UIAutomationTypes", "WindowsBase")]
        if compiler.is_file() and all(f.is_file() for f in refs):
            subprocess.run([str(compiler), "/nologo", "/codepage:65001", "/optimize+",
                            "/out:ApprovalWatch.exe", *("/reference:" + str(f) for f in refs),
                            "ApprovalWatch.cs"], cwd=root, check=True)
            return
    raise SystemExit("Requires .NET Framework 4.x with WPF and csc.exe on Windows.")


if __name__ == "__main__":
    main()
