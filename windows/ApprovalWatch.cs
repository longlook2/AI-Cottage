// AI 小屋。只读本机 OpenAI 桌面客户端的审批控件，不进行交互。
// 每行只输出扫描窗口数、成功数、待批窗口编号。无按钮文字、窗口标题或聊天内容。
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text.RegularExpressions;
using System.Windows.Automation;
[assembly: AssemblyTitle("AI Cottage approval checker")]
[assembly: AssemblyProduct("AI Cottage")]
[assembly: AssemblyCompany("AI Cottage Contributors")]
[assembly: AssemblyVersion("0.5.4.0")]

public static class ApprovalWatch {
    delegate bool Visitor(IntPtr hwnd, IntPtr arg);
    [DllImport("user32.dll")] static extern bool EnumWindows(Visitor callback, IntPtr arg);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr hwnd);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr hwnd, out int pid);
    static readonly Regex AppPath = new Regex(
        @"\\WindowsApps\\OpenAI\.(?:Codex|ChatGPT)_[^\\]+__2p2nqsd0c76g0\\app\\(?:ChatGPT|Codex)\.exe$",
        RegexOptions.IgnoreCase);
    static readonly Regex Yes = new Regex(
        @"^(?:(?:yes[,，]?\s*)?(?:allow|approve|accept|grant permission|proceed|run command|run once)(?: (?:this time|once|for this (?:session|chat|thread)|and (?:don['’]t|do not) ask again.*))?|(?:是的?[，,、]?\s*)?(?:允许|批准|同意|授权|通过审批|运行命令|继续执行|执行命令|仅此一次|仅(?:本次|这次)允许|本次允许|始终允许|允许一次|允许本次|允许此次|允许执行|允许这次|允许此操作|允许并继续|在此(?:会话|对话)中允许|允许本次(?:会话|对话)|允许此(?:会话|对话)|允许并且?不再询问.*|是，继续))$",
        RegexOptions.IgnoreCase);
    static readonly Regex No = new Regex(
        @"^(?:deny|decline|reject|disallow|don['’]t allow|do not allow|no[,，]? (?:cancel|and tell codex what to do differently.*)|拒绝|不批准|不允许|不授权|不同意|拒绝本次|拒绝此次|不，告诉\s*Codex.*|拒绝并反馈.*)$",
        RegexOptions.IgnoreCase);
    static readonly Regex Once = new Regex(
        @"(?:approve|allow|permission|批准|允许|授权|审批|run command|运行命令|执行命令|proceed|是，继续)",
        RegexOptions.IgnoreCase);
    static readonly Regex Session = new Regex(
        @"(?:不再询问|始终允许|本次对话|此会话|此对话|本次会话|this session|this conversation|this thread|don't ask again|don’t ask again)",
        RegexOptions.IgnoreCase);
    static readonly Regex Shortcut = new Regex(@"^\s*(?:\d[.、) ]\s*)?|(?:\s*(?:\(?\d\)?|[↵⏎]|enter|esc|[（(](?:enter|esc|alt\+[a-z]|&[a-z])[）)]))+\s*$",RegexOptions.IgnoreCase);
    static readonly Condition Choices = new OrCondition(
        new PropertyCondition(AutomationElement.ControlTypeProperty,ControlType.Button),
        new PropertyCondition(AutomationElement.ControlTypeProperty,ControlType.RadioButton));
    static readonly Condition EnabledChoices = new AndCondition(Choices,
        new PropertyCondition(AutomationElement.IsEnabledProperty,true),
        new PropertyCondition(AutomationElement.IsOffscreenProperty,false));

    // 两项选择须在同一个局部控件组内，不拼接不同对话区的按钮。
    public static bool Match(AutomationElement window) {
        var request = new CacheRequest();
        request.Add(AutomationElement.NameProperty);
        request.Add(AutomationElement.BoundingRectangleProperty);
        request.Add(AutomationElement.ControlTypeProperty);
        var groups = new Dictionary<string,int>();
        using(request.Activate()) {
            var items = window.FindAll(TreeScope.Descendants, EnabledChoices);
            for (int i=items.Count-1; i>=0; i--) {
                var item = items[i];
                string s = item.Cached.Name;
                if(String.IsNullOrEmpty(s) || s.Length>150) continue;
                s=Shortcut.Replace(s.Trim(),"").Trim();
                int flag = Yes.IsMatch(s) ? 1 : No.IsMatch(s) ? 2 :
                    Regex.IsMatch(s,@"^(?:取消|Cancel|否|No|跳过|Skip)$",RegexOptions.IgnoreCase) ? 4 :
                    Regex.IsMatch(s,@"^(?:是|Yes|继续|Continue)$",RegexOptions.IgnoreCase) ? 8 : 0;
                if(Regex.IsMatch(s,@"^(?:否[，,、]?\s*(?:请)?告诉\s*Codex.*|暂不允许|阻止|拒绝授权|拒绝执行|不，取消)$",RegexOptions.IgnoreCase)) flag=2;
                if(Regex.IsMatch(s,@"^(?:批准一次|允许这一次|仅允许一次|允许本次操作|同意一次|仅本次|仅这一次|仅限本次|始终批准|允许继续|是[，,、]?\s*继续|allow just once|approve once|allow one time|allow this action|allow for this conversation)$",RegexOptions.IgnoreCase)) flag=1;
                if(Session.IsMatch(s) && Regex.IsMatch(s,@"^(?:是|同意|允许|批准|在此|此|本次|始终允许|yes|allow|approve|don't ask|don’t ask|do not ask|不再询问)",RegexOptions.IgnoreCase)) flag |= 16;
                if(s.Equals("Accept",StringComparison.OrdinalIgnoreCase) || s.Equals("Reject",StringComparison.OrdinalIgnoreCase))
                    flag=0; // 编辑建议的接受/拒绝按钮
                if(flag==0) continue;
                if(Once.IsMatch(s) && (flag&1)!=0) flag |= 32;
                var pos = item.Cached.BoundingRectangle;
                if(pos.IsEmpty || pos.Width<=0 || pos.Height<=0) continue;
                var node = item;
                for(int n=0;n<5;++n) {
                    node=TreeWalker.RawViewWalker.GetParent(node);
                    if(node==null) break;
                    var type=node.Current.ControlType;
                    if(type==ControlType.Document) break;
                    var rect=node.Current.BoundingRectangle;
                    if(rect.IsEmpty || rect.Height>1100 || rect.Width>2100) break;
                    if(type==ControlType.Window && n>0 && rect.Height>800) break;
                    var id=String.Join(".",node.GetRuntimeId());
                    int flags;
                    groups.TryGetValue(id,out flags);
                    groups[id]=flags|=flag;
                    // 明确的授权+否决，或带会话有效期的三选一。
                    if((flags&3)==3 || ((flags&16)!=0 && (flags&9)!=0 && (flags&6)!=0)) return true;
                    if((flags&36)==36 && (type==ControlType.Window || type==ControlType.Group)) return true;
                    if(type==ControlType.Window) break;
                }
            }
        }
        return false;
    }
    static string Scan() {
        var pids=new HashSet<int>();
        foreach(string name in new[]{"ChatGPT","Codex"}) {
            foreach(var p in Process.GetProcessesByName(name)) using(p) {
                try { if(p.MainWindowHandle!=IntPtr.Zero && AppPath.IsMatch(p.MainModule.FileName)) pids.Add(p.Id); }
                catch(Exception) { }
            }
        }
        int scanned=0, ok=0;
        var waiting=new List<string>();
        EnumWindows(delegate(IntPtr hwnd,IntPtr arg) {
            int id;
            GetWindowThreadProcessId(hwnd,out id);
            if(!pids.Contains(id) || !IsWindowVisible(hwnd)) return true;
            scanned++;
            try {
                if(Match(AutomationElement.FromHandle(hwnd))) waiting.Add(hwnd.ToInt64().ToString());
                ok++;
            } catch(Exception) { }
            return true;
        },IntPtr.Zero);
        return scanned+" "+ok+" "+String.Join(" ",waiting.ToArray());
    }
    public static void Main() {
        while(Console.ReadLine()=="scan") {
            try {Console.WriteLine(Scan());} catch(Exception) {Console.WriteLine("1 0");}
        }
    }
}
