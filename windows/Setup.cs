using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Runtime.InteropServices.ComTypes;
using System.Text;
using System.Windows.Forms;
using Microsoft.Win32;
[assembly: AssemblyTitle("AI Cottage")]
[assembly: AssemblyProduct("AI Cottage")]
[assembly: AssemblyCompany("AI Cottage Contributors")]
[assembly: AssemblyVersion("0.5.4.0")]

static class Cottage {
    const string App = "AI Cottage.exe";
    const string Label = "AI Cottage 0.5.4 Beta";
    const string Folder = "AI-Cottage-0.5.4-beta";
    const string Settings = "AI Cottage 设置 · Settings.lnk";
    const string Quit = "Close AI Cottage first.\n请先退出小屋。";
    const string Key = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\AI-Cottage-0.5.4-beta";
    static string Local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
    static string Home = Path.Combine(Local, "Programs", Folder);
    static string Desktop = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
    static string Menu = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), Label);
    static string Exe { get { return Path.Combine(Home,App); } }
    static string[] Files {
        get {
            using(var r = new StreamReader(Assembly.GetExecutingAssembly().GetManifestResourceStream("files.txt")))
                return r.ReadToEnd().Replace("\r", "").Split('\n');
        }
    }
    static string Target(string root, string file) {
        string path = Path.GetFullPath(Path.Combine(root,file));
        if (!path.StartsWith(root+Path.DirectorySeparatorChar,StringComparison.OrdinalIgnoreCase))
            throw new IOException("Invalid path.\n安装路径无效。");
        for (var p=Path.GetDirectoryName(path); p!=null && p.Length>=root.Length; p=Path.GetDirectoryName(p))
            if (Directory.Exists(p) && (File.GetAttributes(p)&FileAttributes.ReparsePoint)!=0)
                throw new IOException("A folder in the install path is a link.\n检测到链接目录，请检查安装位置。");
        return path;
    }
    static bool Open() {
        System.Threading.Mutex mutex;
        if (!System.Threading.Mutex.TryOpenExisting(@"Local\AI-Cottage-Public-Window",out mutex)) return false;
        mutex.Dispose();
        return true;
    }
    // WScript.Shell can reject a .lnk path outside the system ANSI code page.
    // Preserve the native IShellLinkW vtable order, including unused slots.
    [ComImport, Guid("00021401-0000-0000-C000-000000000046")]
    class ShellLink {}
    [ComImport, Guid("000214F9-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IShellLinkW {
        void GetPath([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder path, int count, IntPtr findData, uint flags);
        void GetIDList();
        void SetIDList();
        void GetDescription();
        void SetDescription();
        void GetWorkingDirectory();
        void SetWorkingDirectory([MarshalAs(UnmanagedType.LPWStr)] string folder);
        void GetArguments([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder args, int count);
        void SetArguments([MarshalAs(UnmanagedType.LPWStr)] string args);
        void GetHotkey();
        void SetHotkey();
        void GetShowCmd();
        void SetShowCmd();
        void GetIconLocation();
        void SetIconLocation([MarshalAs(UnmanagedType.LPWStr)] string file, int index);
        void SetRelativePath();
        void Resolve();
        void SetPath([MarshalAs(UnmanagedType.LPWStr)] string file);
    }
    static bool PointsHere(string name, string args = null) {
        var link = (IShellLinkW)new ShellLink();
        try {
            ((IPersistFile)link).Load(name, 0);
            var target = new StringBuilder(32768);
            link.GetPath(target, target.Capacity, IntPtr.Zero, 4); // SLGP_RAWPATH
            if (!String.Equals(target.ToString(),Exe,StringComparison.OrdinalIgnoreCase)) return false;
            if (args == null) return true;
            var actual = new StringBuilder(1024);
            link.GetArguments(actual, actual.Capacity);
            return actual.ToString() == args;
        } catch (COMException) {
            return false; // Never remove a shortcut we cannot identify.
        } finally { Marshal.FinalReleaseComObject(link); }
    }
    static string[] Links() {
        return new[]{Path.Combine(Desktop,Label+".lnk"),Path.Combine(Menu,Label+".lnk"),
                     Path.Combine(Menu,Settings)};
    }
    static void Unhook() {  // Take back the optional Antigravity hook, only if this copy added it.
        string python=Path.Combine(Home,@"runtime\pythonw.exe"), work=Path.Combine(Home,"app");
        if (!File.Exists(python) || !File.Exists(Path.Combine(work,"src/usage/gemini_act.py"))) return;
        try {
            using(var proc=Process.Start(new ProcessStartInfo(python,"-I -B -X utf8 src/usage/gemini_act.py remove") {
                WorkingDirectory=work, UseShellExecute=false, CreateNoWindow=true })) proc.WaitForExit(10000);
        } catch(System.ComponentModel.Win32Exception) {}
    }
    static void Remove(bool test) {
        if (!test && Open()) throw new IOException(Quit);
        if (!test) Unhook();
        var targets = Files.Select(f=>Target(Home,f)).ToArray();
        foreach(var path in targets) if (File.Exists(path)) File.Delete(path);
        foreach(var folder in targets.Select(Path.GetDirectoryName).Distinct().OrderByDescending(s=>s.Length)) {
            if (Directory.Exists(folder) && !Directory.EnumerateFileSystemEntries(folder).Any()) Directory.Delete(folder);
        }
        foreach(var link in Links()) {
            if (!File.Exists(link)) continue;
            if (PointsHere(link)) File.Delete(link);
        }
        if(Directory.Exists(Menu) && !Directory.EnumerateFileSystemEntries(Menu).Any()) Directory.Delete(Menu);
        if (!test) Registry.CurrentUser.DeleteSubKey(Key,false);
    }
#if SETUP
    static void Install(bool test) {
        if (!test && Open()) throw new IOException(Quit);
        if (Directory.Exists(Home) || Links().Any(File.Exists))
            throw new IOException("This version is already installed. Uninstall it first. Your saves stay.\n这一版已经装过。要重装请先卸载，存档会保留。\n\n"+Home);
        if (!test && Registry.CurrentUser.OpenSubKey(Key)!=null)
            throw new IOException("Remove this version in Windows Settings > Installed apps first.\n请先在系统的“已安装的应用”中卸载这一版。");
        Directory.CreateDirectory(Home);
        try {
            using(var z=new ZipArchive(Assembly.GetExecutingAssembly().GetManifestResourceStream("cottage.zip"))) {
                if(!z.Entries.Select(x=>x.FullName).SequenceEqual(Files)) throw new IOException("The setup file is incomplete.\n安装包不完整。");
                foreach(var entry in z.Entries) {
                    string path=Target(Home,entry.FullName);
                    Directory.CreateDirectory(Path.GetDirectoryName(path));
                    entry.ExtractToFile(path);
                }
            }
            Directory.CreateDirectory(Menu);
            var names=Links();
            for(int i=0;i<names.Length;i++) {
                var link = (IShellLinkW)new ShellLink();
                string args = i==2 ? "--configure" : "";
                try {
                    link.SetPath(Exe);
                    link.SetArguments(args);
                    link.SetWorkingDirectory(Home);
                    link.SetIconLocation(Exe,0);
                    ((IPersistFile)link).Save(names[i],true);
                } finally { Marshal.FinalReleaseComObject(link); }
                if (!PointsHere(names[i],args)) throw new IOException("Shortcut verification failed.");
            }
            if (!test) using(var key=Registry.CurrentUser.CreateSubKey(Key)) {
                key.SetValue("DisplayName",Label);
                key.SetValue("Publisher","AI Cottage Contributors");
                key.SetValue("DisplayVersion","0.5.4-beta");
                key.SetValue("InstallLocation",Home);
                key.SetValue("DisplayIcon",Exe);
                key.SetValue("UninstallString","\""+Exe+"\" --uninstall");
                key.SetValue("NoModify",1);
                key.SetValue("NoRepair",1);
            }
        } catch { Remove(test); throw; }
    }
    static void ShowSetup() {
        var f=new Form { Text="AI Cottage   /   Setup", BackColor=Color.FromArgb(22,24,40), ForeColor=Color.White,
            ClientSize=new Size(496,334), FormBorderStyle=FormBorderStyle.FixedDialog, AutoScaleMode=AutoScaleMode.Dpi,
            MaximizeBox=false, StartPosition=FormStartPosition.CenterScreen, Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath),
            Font=new Font("Microsoft YaHei UI",10) };
        var mint=Color.FromArgb(140,230,200);
        Action<string,int,int,Color> line=(s,y,size,col)=> f.Controls.Add(new Label {
            Text=s,AutoSize=true,Location=new Point(28,y),Font=new Font(f.Font.FontFamily,size),ForeColor=col});
        line("AI  COTTAGE     /     0.5.4  BETA",25,10,mint);
        line("欢迎入住 AI 小屋  ·  Welcome",58,20,Color.FromArgb(255,225,174));
        line("为当前用户安装，自带 Python。旧版不受影响，存档会接上。",108,10,Color.White);
        line("添加桌面和开始菜单快捷方式。卸载时保留存档。",132,10,Color.White);
        line("Installs for this user, Python included. Your saves carry over.",162,10,Color.LightSteelBlue);
        var note=new Label { Location=new Point(28,218), Size=new Size(440,34), AutoEllipsis=true,
            Text=Home, ForeColor=Color.LightSteelBlue };
        var run=new Button { Text="安装并打开  ·  Install   →",Location=new Point(232,262),Size=new Size(234,46),
            BackColor=mint, ForeColor=Color.FromArgb(21,24,40), FlatStyle=FlatStyle.Flat };
        run.Click+=delegate {
            run.Enabled=false; note.Text="正在安装…  Installing…"; f.Refresh();
            try {
                Install(false);
                Process.Start(Exe);
                f.Close();
            } catch(Exception ex) {
                note.Text=Home; run.Enabled=true;
                MessageBox.Show(f,ex.Message,"Setup did not finish · 安装未完成",MessageBoxButtons.OK,MessageBoxIcon.Error);
            }
        };
        f.Controls.AddRange(new Control[]{note,run});
        f.AcceptButton=run;
        Application.Run(f);
    }
    static int Verify() {
        string temp=Path.Combine(Path.GetTempPath(),"Cottage QA "+Guid.NewGuid().ToString("N"));
        Desktop=Path.Combine(temp,"Desktop");
        Menu=Path.Combine(temp,"Menu");
        Home=Path.Combine(temp,"Programs",Folder);
        Directory.CreateDirectory(Desktop);
        try {
            Install(true);
            if (!Links().All(File.Exists) || !Files.All(f=>File.Exists(Target(Home,f)))) return 11;
            try { Install(true); return 16; } catch(IOException) {}
            var info=new ProcessStartInfo(Exe,"--self-test") {UseShellExecute=false, WorkingDirectory=Home};
            info.EnvironmentVariables["LOCALAPPDATA"]=temp;
            info.EnvironmentVariables["COTTAGE_QA_SENTINEL"]="test-only";
            using (var proc=Process.Start(info)) { proc.WaitForExit(); if (proc.ExitCode!=0) return 12; }
            var keep=Path.Combine(temp,"AI-Cottage","profile","settings.json");
            Directory.CreateDirectory(Path.GetDirectoryName(keep));
            File.WriteAllText(keep,"{}");
            Remove(true);
            if (!File.Exists(keep) || Directory.Exists(Home) || Links().Any(File.Exists)) return 14;
            Directory.Delete(temp,true);
            return 0;
        } catch(Exception ex) {
            File.WriteAllText(Path.Combine(temp,"test-error.txt"),ex.ToString());
            return 15;
        }
    }
#else
    static int Launch(string arg) {
        if (arg=="--remove") {
            using(var installed=Registry.CurrentUser.OpenSubKey(Key)) {
                if(installed==null || !String.Equals(installed.GetValue("InstallLocation") as string,Home,StringComparison.OrdinalIgnoreCase))
                    throw new IOException("This version is not installed for this user.\n当前用户没有安装这一版。");
            }
            if(MessageBox.Show("Uninstall? Your saves and backups stay.\n要卸载吗？个人存档和备份会保留。",Label,
                MessageBoxButtons.YesNo,MessageBoxIcon.Question,MessageBoxDefaultButton.Button2)==DialogResult.Yes) {
                Remove(false);
                MessageBox.Show("Uninstalled.\n卸载完成。",Label);
            }
            return 0;
        }
        if (arg=="--uninstall") {
            var helper=Path.Combine(Path.GetTempPath(),"AI-Cottage-Uninstall-"+Guid.NewGuid().ToString("N")+".exe");
            File.Copy(Application.ExecutablePath,helper);
            Process.Start(helper,"--remove");
            return 0;
        }
        string folder=Path.GetDirectoryName(Application.ExecutablePath);
        string work=Path.Combine(folder,"app");
        string options="-I -B -X utf8 open.pyw"+(arg=="--configure" ? " --configure" : "");
        bool test=arg=="--self-test";
        if(test) options=@"-I -B -X utf8 -c ""import sys,os;assert 'COTTAGE_QA_SENTINEL' not in os.environ;sys.path.insert(0,os.getcwd());from src.core import app,cottage,models;from src.ui import onboarding,intro;import tkinter as tk,tempfile,ssl,sqlite3;assert cottage.PROFILE.name=='profile' and not cottage.PROFILE.is_relative_to(cottage.ROOT);d=tempfile.TemporaryDirectory();tk.Tk.deiconify=lambda w:None;r=tk.Tk();r.withdraw();[onboarding.Setup(r,d.name,dict(language=c)).win.destroy() for c in onboarding.LANGUAGES];[intro.Pages(r,d.name,dict(language=c)).win.destroy() for c in onboarding.LANGUAGES];w=intro.Pages(r,d.name,{});w.finish();assert w.saved;r.destroy();a=app.App(d.name);a.root.update_idletasks();assert not a.monitor and not a.watch and not a.team;a.close();d.cleanup()""";
        var info=new ProcessStartInfo(Path.Combine(folder,@"runtime\pythonw.exe"),options) {
            WorkingDirectory=work, UseShellExecute=false, CreateNoWindow=true };
        info.EnvironmentVariables.Clear();
        foreach(string name in ("SYSTEMROOT WINDIR SYSTEMDRIVE TEMP TMP USERPROFILE HOME HOMEDRIVE HOMEPATH " +
            "LOCALAPPDATA APPDATA PROGRAMDATA PATH PATHEXT PROGRAMFILES PROGRAMFILES(X86) PROGRAMW6432 " +
            "COMSPEC PSMODULEPATH USERNAME LANG LC_ALL CUDA_PATH CUDA_VISIBLE_DEVICES NUMBER_OF_PROCESSORS " +
            "CODEX_HOME CLAUDE_CONFIG_DIR").Split(' ')) {
            string value=Environment.GetEnvironmentVariable(name);
            if (value!=null) info.EnvironmentVariables[name]=value;
        }
        using(var proc=Process.Start(info)) {
            if (test) {proc.WaitForExit(); return proc.ExitCode;}
            if(proc.WaitForExit(1300) && proc.ExitCode!=0)throw new IOException("AI Cottage could not start. Some files may be missing.\n小屋启动失败，请检查程序文件是否齐全。");
        }
        return 0;
    }
#endif
    [STAThread]
    static int Main(string[] args) {
        string arg=args.FirstOrDefault();
        Application.EnableVisualStyles();
        try {
#if SETUP
            if(arg=="--verify") return Verify();
            ShowSetup(); return 0;
#else
            return Launch(arg);
#endif
        } catch(Exception ex) {
            if(arg!="--self-test") MessageBox.Show(ex.Message,Label,MessageBoxButtons.OK,MessageBoxIcon.Error);
            return 1;
        }
    }
}
