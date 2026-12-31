"""设置窗口：语言、城市、三个开关、本地模型和 Muse 预算。第一次打开时先看 intro.py 的介绍。

这里不会派团队任务，也不碰任何密钥。"""
import gc
import os
from pathlib import Path
import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from src.core import cottage
from src.ui import dock
from src.core.cottage import asked
from src.usage.records import save_json
from src.i18n.translations import LANGUAGES, pack, phrase

BG, CARD, FG, MINT, GOLD = "#151624", "#282b43", "#fff1db", "#91ead1", "#ffd088"


class Setup:
    TALL = 690  # 100% 缩放时最高的那一页

    def __init__(self, root, home, settings, changed=None):
        w = self.win = tk.Toplevel(root, bg=BG)
        self.settings, self.home, self.changed = settings, Path(home), changed
        self.engine = self.home / "engine"
        self.first = changed is None and not asked(settings)
        self.new = not settings  # 从没住过，进屋后 Muse 带一次路
        code = settings.get("language")
        if code not in LANGUAGES:  # 用过的小屋没存语言，看到的一直是中文
            code = "zh" if changed or settings.get("setup_complete") else cottage.guess_language()
        self.lang = tk.StringVar(w, code)
        opts = cottage.preferences(settings)
        self.helper = (cottage.ROOT / "ApprovalWatch.exe").is_file()
        self.making = self.unmade = False
        self.weather, self.monitor, self.approval = (tk.BooleanVar(w, opts[k]) for k in ("weather", "monitor", "approval"))
        self.approval.set(opts["approval"] and self.helper)
        self.city, self.cap = opts["city"], opts["monthly_gbp"]
        if not cottage.city_of(settings):
            self.city = cottage.guess_city()  # 新用户：按电脑的时区先选好，不对再改
        self.local = tk.BooleanVar(w, settings["local_chat"] != "关闭" if "local_chat" in settings else self.stocked())  # 没选过的，模型放好了就开着
        self.model = tk.StringVar(w, "4B")
        self.status = tk.StringVar(w)
        self.step, self.busy = 0, False
        self.events = queue.Queue()
        self.cancel = threading.Event()
        self.saved = False
        # 字和间距跟着系统缩放走，矮屏幕上收小一点，整个窗口都看得见
        self.scale = min(max(1, w.winfo_fpixels("1i") / 96), max(.8, (w.winfo_screenheight() - 100) / self.TALL))
        dock.combos(w, self.px)
        w.title("AI Cottage   /   设置 · Setup")
        w.resizable(False, False)
        w.protocol("WM_DELETE_WINDOW", self.close)
        w.bind("<Escape>", lambda e: self.close())
        self.draw()
        w.update_idletasks()
        w.geometry("+%d+%d" % (max(0,(w.winfo_screenwidth()-w.winfo_reqwidth())//2),
                                max(0,(w.winfo_screenheight()-w.winfo_reqheight())//2)))
        dock.titlebar(w)
        w.grab_set()

    def px(self, n):
        return round(n * self.scale)

    def family(self):
        return "Microsoft YaHei UI" if self.lang.get()=="zh" else pack(self.lang.get()).font

    def switches(self):
        """三个开关：[(说明, 变量, 能不能点)…]。"""
        tr = self.tr
        return ((tr("本机状态与用量：读取 Claude、Codex、Muse 在本机的记录，也看 Gemini 开没开。团队派单需要此项","Activity and usage: reads Claude, Codex and Muse records on this PC and checks if Gemini is open. Team tasks need it"),self.monitor,True),
                (tr("待审批提醒：只读检查桌面审批窗口","Approval alerts: reads desktop approval windows, never clicks") if self.helper else
                 tr("没生成成功，请用安装版或便携版","Build failed. Use the installer or the portable version.") if self.unmade else
                 tr("待审批提醒：这份源码版缺少检查程序","Approval alerts: this source copy lacks the checker"),self.approval,self.helper),
                (tr("实时天气：向 Open-Meteo 发送所选城市的固定坐标","Live weather: sends the fixed coordinates of your city to Open-Meteo"),self.weather,True))

    def make(self):
        """源码版没带审批检查程序，用 Windows 自带的工具在本机生成。"""
        from src.core import build_helper
        self.making, done = True, []
        self.draw()
        threading.Thread(target=lambda: done.append(build_helper.build(cottage.ROOT)), daemon=True).start()

        def wait():
            if not self.win.winfo_exists():
                return
            if not done:
                self.win.after(100, wait)
                return
            self.making, self.helper = False, done[0]
            self.unmade = not self.helper
            self.draw()
        self.win.after(100, wait)

    def check(self, page, s, var, on=True, width=490, pad=4):
        lacking = var is self.approval and not on and not self.unmade
        if lacking:
            row = tk.Frame(page, bg=BG)
            row.pack(anchor="w", fill="x")
            page, width = row, width - 110
        checkbox = tk.Checkbutton(page, text=s, variable=var, bg=BG, fg=FG, selectcolor=CARD, wraplength=self.px(width), justify="left",
                       state="normal" if on else "disabled", disabledforeground="#9297b5",
                       activebackground=BG, activeforeground=MINT, bd=0, highlightthickness=0,
                       font=(self.family(),-self.px(14)))
        checkbox.pack(anchor="w",pady=self.px(pad),side="left" if lacking else "top")
        if lacking:
            tk.Button(page, text=self.tr("正在生成…","Building…") if self.making else self.tr("一键生成","Build it"), command=self.make,
                      state="disabled" if self.making else "normal", relief="flat", cursor="hand2", bd=0, bg=MINT, fg=BG, disabledforeground=BG,
                      activebackground=GOLD, activeforeground=BG, font=(self.family(),-self.px(12),"bold"),
                      padx=self.px(10), pady=self.px(1)).pack(side="left", padx=(self.px(12),0))
        if var is self.weather:
            self.weather_box = checkbox
            self.weather_city()

    def weather_city(self):
        if self.city == cottage.HERE:
            self.weather.set(False)
            self.weather_box.configure(state="disabled")
        else:
            self.weather_box.configure(state="normal")

    def tr(self, zh, en, **slots):
        code=self.lang.get()
        return zh.format(**slots) if code=="zh" else phrase(code,en,**slots)

    def draw(self):
        for child in self.win.winfo_children():
            child.destroy()
        tr, px = self.tr, self.px
        face = self.family()
        page = tk.Frame(self.win, bg=BG, padx=px(28), pady=px(20))
        page.pack()
        def line(s, size=15, color=FG, **kw):
            tk.Label(page, text=s, bg=BG, fg=color, justify="left", wraplength=px(520),
                     font=(face, -px(size)), **kw).pack(anchor="w", pady=px(5))
        def bar():
            frame = tk.Frame(page, bg=BG)
            frame.pack(fill="x", pady=px(6))
            return frame
        def btn(row, s, fn, on=False):
            tk.Button(row, text=s, command=fn, relief="flat", cursor="hand2",
                      font=(face,-px(14),"bold"), bd=0, padx=px(13), pady=px(6), activebackground=GOLD, activeforeground=BG,
                      bg=MINT if on else CARD, fg=BG if on else FG).pack(side="left", padx=(0,px(8)))
        top = bar()
        for s, side in (("AI COTTAGE   /   "+cottage.VERSION.upper().replace("-"," "),"left"),("0%d  /  02" % (self.step+1),"right")):
            tk.Label(top, text=s, bg=BG, fg=MINT, font=(face,-px(13))).pack(side=side)
        if not self.step:
            line(tr("设置","Settings"),26)
            for i, (code, title) in enumerate(LANGUAGES.items()):
                if i%4==0:row=bar()
                btn(row,title,lambda c=code:self.switch(c),self.lang.get()==code)
            line(tr("四位伙伴使用内置对白，无需账号。故事和对白跟着界面语言换。",
                    "Start with built-in dialogue, no account required. Stories and dialogue follow your language."),15,GOLD)
            line(tr("下面三项默认关闭，想用再勾。存档保存在此设备。团队协作每单确认后才会发送所选内容。",
                    "These three start off. Tick what you want. Saves stay on this device. Team tasks send selected content only after you confirm each job."))
            for s, var, on in self.switches():
                self.check(page,s,var,on)
            line(tr("城市决定窗景、时间、天气和节日，随时能改。选「我的城市」就用电脑的时间，没有天气。",
                    "Your city sets the view, time, weather and holidays. It is guessed from this PC's time zone and you can change it any time. My city uses this PC's time and has no weather."),14,GOLD)
            row=bar()
            self.pick_from(row,tr("城市与时区","City and time zone"),self.city,{self.name(c):c for c in cottage.CITIES},16)
            self.pick_from(row,tr("Muse 月预算 £","Muse monthly budget £"),self.cap,{str(n):n for n in range(1,100)},4)
            row=bar()
            btn(row,tr("保存","Save"),self.finish,True)  # 改完就存，关窗等于没改
            btn(row,tr("本地对白 →","Local dialogue →"),self.next)
            btn(row,tr("取消","Cancel"),self.close)
        else:
            from src.core import models  # 只有这一页用得到，会带进网络库
            line(tr("本地对白 · 可选","Local dialogue · optional"),24)
            line(tr("内置对白随时可用。模型另需 NVIDIA CUDA 和兼容的 llama.cpp。将可信的 llama-completion.exe 和所需 DLL 放进运行库目录。",
                    "Built-in lines always work. For Qwen, place a trusted CUDA build of llama-completion.exe and its DLLs in the runtime folder. Requires NVIDIA CUDA."),14)
            line("",14,GOLD,textvariable=self.status)
            if self.busy:
                btn(bar(),tr("取消","Cancel"),self.cancel.set)
                return
            row=bar()
            btn(row,tr("检测硬件","Check GPU"),lambda:self.run("probe"))
            btn(row,tr("运行库目录","Runtime folder"),self.folder)
            btn(row,tr("获取 llama.cpp ↗","llama.cpp ↗"),lambda:os.startfile("https://github.com/ggml-org/llama.cpp/releases"))
            row=bar()
            for k, (q, size, _, _) in models.SPECS.items():
                btn(row,f"{k}  {q}  ·  {size/1e9:.2f} GB",lambda key=k:self.pick(key),self.model.get()==k)
            row=bar()
            btn(row,tr("从 Hugging Face 下载","Download from Hugging Face"),self.download)
            btn(row,tr("导入 GGUF","Import GGUF"),self.choose)
            self.check(page,tr("资源允许时启用本地 Qwen3","Use local Qwen3 when resources allow"),self.local)
            row=bar()
            btn(row,tr("返回","Back"),self.back)
            btn(row,tr("保存","Save") if self.changed else tr("保存并进入","Save & enter"),self.finish,True)

    def name(self, city):
        """城市名跟着界面语言走，存的始终是中文那个。"""
        return city if self.lang.get()=="zh" else pack(self.lang.get()).translate(city)

    def pick_from(self, row, title, value, choices, width):
        """下拉框。choices 是 显示的字 -> 存的值。"""
        px, font = self.px, (self.family(),-self.px(14))
        tk.Label(row, text=title, bg=BG, fg=GOLD, font=font, padx=0, bd=0).pack(side="left", padx=(0,px(6)))
        box = ttk.Combobox(row, state="readonly", values=tuple(choices), width=width, font=font)
        box.set(next(k for k, v in choices.items() if v==value))
        box.pack(side="left", padx=(0,px(18)))
        attr = "cap" if isinstance(value, int) else "city"
        box.bind("<<ComboboxSelected>>", lambda e: setattr(self, attr, choices[box.get()]))
        if attr == "city":
            box.bind("<<ComboboxSelected>>", lambda e: self.weather_city(), add="+")
        setattr(self, attr+"_box", box)

    def switch(self, code):
        self.lang.set(code)
        self.draw()

    def stocked(self):
        """运行库和模型是不是已经放好了。"""
        if not self.engine.is_dir():
            return False
        from src.core import hearth
        return bool(hearth.available(self.engine))

    def back(self):
        self.step=0
        self.draw()

    def next(self):
        self.step=1
        self.run("probe")

    def pick(self, key):
        self.model.set(key)
        self.status.set("")
        self.draw()

    def folder(self):
        folder=self.engine/"cuda"
        try:
            folder.mkdir(parents=True,exist_ok=True)
            os.startfile(folder)
        except OSError:
            self.status.set(self.tr("无法打开目录","Cannot open folder"))

    def download(self):
        from src.core import models
        size=models.SPECS[self.model.get()][1]/1e9
        if messagebox.askyesno("Qwen3",self.tr("从 Hugging Face 下载 {size} GB 模型到本机？",
                                      "Download {size} GB from Hugging Face?",size=f"{size:.2f}"),parent=self.win):
            self.run("install")

    def choose(self):
        name=filedialog.askopenfilename(parent=self.win,filetypes=[("GGUF","*.gguf")])
        if name:
            self.run("install",name)

    def run(self, action, filename=None):
        if self.busy:
            return
        self.busy=True
        self.cancel.clear()
        key,tr=self.model.get(),self.tr
        said={k:tr(*v) for k,v in dict(ok=("模型已校验 · ","Verified · "),exists=("已有同名模型，未覆盖。","File exists. No changes."),stop=("已取消","Cancelled"),
            wrong=("模型规格或校验值不符","Wrong model or failed checksum"),fail=("请检查磁盘空间、文件与网络","Check disk space, file and network")).items()}
        lang=self.lang.get()
        self.status.set(self.tr("正在检查…","Checking…"))
        self.draw()
        def work():
            from src.core import models
            try:
                if action=="install":
                    models.install(self.engine,key,filename,self.cancel,
                                   lambda n:self.events.put(("progress",f"{n}%")))
                status=models.probe(self.engine,lang)
                if action=="install":
                    status=said["ok"]+status
            except FileExistsError:
                status=said["exists"]
            except InterruptedError:
                status=said["stop"]
            except ValueError:
                status=said["wrong"]
            except Exception:
                status=said["fail"]
            self.events.put(("done",status))
        threading.Thread(target=work,daemon=True).start()
        self.win.after(100,self.poll)

    def poll(self):
        while not self.events.empty():
            kind,msg=self.events.get_nowait()
            self.status.set(msg)
            if kind=="done":
                self.busy=False
                self.draw()
                return
        self.win.after(100,self.poll)

    def close(self):
        if self.busy:
            self.cancel.set()
        else:
            self.win.destroy()

    def finish(self):
        if self.busy:
            return
        mode=self.settings.get("local_chat","关闭")
        updated=dict(self.settings, language=self.lang.get(), setup_complete=True,
                     weather=self.weather.get() and self.city != cottage.HERE, monitor=self.monitor.get(), approval=self.approval.get(),
                     city=self.city, monthly_gbp=self.cap, local_chat=(mode if mode!="关闭" else "智能") if self.local.get() else "关闭")
        if self.first and self.new:
            updated["tour"]=True
        try:
            save_json(self.home/"settings.json",updated)
        except OSError:
            messagebox.showerror("AI Cottage",self.tr("设置未保存，请检查目录权限。","Cannot write settings."),parent=self.win)
            return
        self.settings.update(updated)
        self.saved=True
        self.win.destroy()
        if self.changed:
            self.changed()


def welcome(home, force=False):
    """第一次打开时问一遍。从旧版升上来的也会问：隐私选项是新加的，不能替人勾。"""
    from src.usage.records import load_save
    settings=load_save(os.path.join(home,"settings.json")) or {}
    if not isinstance(settings, dict):
        settings = {}
    if not force and asked(settings):
        return True
    root=tk.Tk()
    root.withdraw()
    try:
        root.iconbitmap(default=str(cottage.ROOT/"icon.ico"))
    except tk.TclError:
        pass
    if asked(settings):
        dialog=Setup(root,home,settings)
    else:
        from src.ui.intro import Pages
        dialog=Pages(root,home,settings)
    root.wait_window(dialog.win)
    root.destroy()
    saved = dialog.saved
    del dialog
    gc.collect()  # 图片趁还在主线程就清掉。留给后台备份线程清，界面会停四十多秒
    return saved
