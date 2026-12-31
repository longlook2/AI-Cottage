"""Small console launcher. Keep a visible diagnostic when Python or Tk is missing."""
import argparse
from pathlib import Path
import subprocess
from src.core.child_env import child_environment
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--configure", action="store_true")
    args = parser.parse_args()
    if sys.platform != "win32" or sys.version_info[:2] != (3, 14):
        parser.error("AI Cottage requires Windows and Python 3.14")
    from src.core import app
    import tkinter
    exe = Path(sys.executable).with_name("pythonw.exe")
    entry = Path(__file__).with_name("open.pyw").resolve()
    if not exe.is_file() or not entry.is_file():
        parser.error("Missing pythonw.exe or open.pyw")
    if args.check:
        print(app.cottage.VERSION, "Tk", tkinter.TkVersion, "OK")
        return
    command = [str(exe), "-X", "utf8", "-B", str(entry)]
    if args.configure:
        command.append("--configure")
    subprocess.Popen(command, cwd=entry.parent, close_fds=True, env=child_environment('launcher'))


if __name__ == "__main__":
    main()
