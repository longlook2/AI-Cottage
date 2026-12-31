# Windows guide · Windows 指南

## Install · 安装

Windows 10 or 11 x64 with .NET Framework 4.8. The installer is unsigned. Compare the file with SHA256SUMS.txt before opening it. If Windows then says it does not recognise the app, see [what to do](../docs/guide.md#if-windows-stops-it). Stop if it reports a virus or a threat. Keep protection on.

需要 Windows 10/11 x64 和 .NET Framework 4.8。安装包未签名，打开前请核对来源和 SHA256SUMS.txt。Windows 说不认识这个程序时，看[怎么办](../docs/guide.zh-CN.md#windows-拦住了怎么办)。来源不明、校验不符、提示有病毒或威胁时请停止安装，保留系统保护。

- Installs to `%LOCALAPPDATA%\Programs\AI-Cottage-0.5.4-beta`, with desktop and Start menu shortcuts. 装在这个目录，并添加桌面和开始菜单快捷方式。
- Older versions stay installed until you remove them. Open only one at a time. 旧版不会被删除，一次只开一个。
- Uninstall from Windows Settings, Installed apps. Saves and backups in `%LOCALAPPDATA%\AI-Cottage` stay, and so do files you added yourself. 从系统的「已安装的应用」卸载。存档、备份和你自己加的文件会保留。
- Beta 0.1.0 to 0.2.0 had no uninstaller. Beta 0.1.0 kept saves inside its program folder. Open the new version once and check your saves first, then delete the old folder and shortcut. 旧 Beta 没有卸载程序，0.1.0 的存档还在程序文件夹里。先打开新版确认存档都在，再自己删除旧文件夹和快捷方式。
- PDF reading needs optional packages and a separate Python 3.14. Install them into the `app` folder as described in the [manual](../docs/说明.md). 读 PDF 需要另备 Python 3.14，按[说明](../docs/说明.md)装进 `app` 文件夹。

## Portable · 便携版

Extract the ZIP and open Start.cmd. `portable.txt` keeps saves in that folder. To upgrade, extract the new ZIP over it.

解压后双击 Start.cmd。有 `portable.txt` 时存档就在这个文件夹里。升级时把新压缩包解压到原处。

## Build

Use a clean, reviewed Git checkout and an unmodified 64-bit CPython 3.14.11 with Tk 9.0. The builder accepts only the runtime files and hashes in windows/runtime.sha256. For a new Python, review it first and update that list. You also need the .NET Framework 4.x x64 C# compiler and WPF references. Python and Tcl/Tk license notices are bundled under `runtime`.

```powershell
python scripts/check_release.py
python -m tests
python windows/build.py ../release
$test = Start-Process -FilePath ../release/AI-Cottage-v0.5.4-beta-setup.exe -ArgumentList --verify -WindowStyle Hidden -Wait -PassThru
if ($test.ExitCode -ne 0) { throw "Installer verification failed" }
python windows/test_bundle.py ../release
```

`--verify` installs into a temporary folder, opens the introduction and the setup window in every language and the main window, refuses a second install, then uninstalls and checks that saves are left alone. It does not touch Windows Settings. `test_bundle.py` runs the test suite with the bundled Python and temporary user folders. Before a public release, also install and uninstall by hand in a new Windows account.

Nothing is uploaded or signed. When you add images, look at every frame for personal data and update the hashes in `scripts/check_release.py`.
