"""Gemini 状态与额度：两项都默认关着，主人点了才开。"""
import webbrowser

from src.usage import gemini_act
from src.usage import gemini_quota
from src.ui.chat_ui import CARD, GOLD, MINT, SOFT
from src.ui.nook_ui import WARN, Sheet

GUIDE = "https://antigravity.google/docs/getting-started?tab=cli"


class Options(Sheet):
    title, W, H = "Gemini 状态与额度", 528, 396

    def __init__(self, part):
        self.good, self.seen = False, None
        super().__init__(part)
        self.follow()

    def follow(self):
        """额度在后台查，查到了就换字。"""
        if self.alive():
            if self.seen != self.a.gemini_quota.note:
                self.draw()
            self.top.after(700, self.follow)

    def tell(self, message, good=False):
        self.good = good
        self.say(message)

    def turn_act(self):
        on = gemini_act.installed()
        try:
            gemini_act.remove() if on else gemini_act.install()
        except (OSError, ValueError):
            return self.tell("没改成。反重力版的 hooks.json 读不懂或写不了，原文件没动。")
        self.tell("关掉了，那一项已经拆干净。" if on else "打开了。在反重力版里开个新对话试试，没反应就重开反重力版。", True)

    def turn_quota(self):
        a = self.a
        a.settings["gemini_quota"] = on = not a.settings["gemini_quota"]
        a.save_settings()
        a.gemini_quota.switch(on)
        a.refresh_gemini()
        self.tell("")

    def paint(self):
        self.seen = self.a.gemini_quota.note
        self.head("Gemini 状态与额度", "两项都默认关着")
        y = self.wrap(17, 62, "反重力版（Antigravity）或 Gemini 桌面版开着，Gemini 就在线。想看得更细，再打开下面两项。", self.W - 34, 13, limit=2)
        y = max(y, 98)
        on = gemini_act.installed()
        self.option(y, "显示正在做什么", on, self.turn_act,
                    "在反重力版的设置里加一项官方钩子，每一步只记动作种类和时间。不记对话、文件名和命令，关掉就拆。")
        quota, y = self.a.settings["gemini_quota"], y + 106
        self.option(y, "显示剩余额度", quota, self.turn_quota,
                    "定时问 Google 的官方命令行工具 agy，要先装好并登录。不发提示词，也不读登录凭据。", self.seen if quota else "")
        y += 118
        if not self.a.monitor:
            self.wrap(17, y + 4, "先在设置里打开「本机状态与用量」，这两项才有效。", self.W - 34 - 126, 12, WARN, limit=3, gap=5)
            self.button(self.W - 127, y, 110, "去设置", self.a.open_setup, on=True, h=32)
            return
        if quota and self.seen in (gemini_quota.MISSING, gemini_quota.SIGNED_OUT):
            self.button(self.W - 127, y, 110, "安装说明 ↗", lambda: webbrowser.open(GUIDE), on=True, h=32)
        if self.message:
            self.wrap(17, y + 4, self.message, self.W - 34 - 126, 12, MINT if self.good else WARN, limit=3, gap=5)

    def option(self, y, name, on, turn, about, note=""):
        self.rect(17, y, self.W - 34, 96, CARD)
        self.text(32, y + 22, name, 15, GOLD, True, width=190 if note else 330)
        if note:
            self.text(self.W - 130, y + 22, note, 12, SOFT, anchor="e", width=150)
        self.button(self.W - 121, y + 8, 90, "已开启" if on else "未开启", turn, on=on)
        self.wrap(32, y + 50, about, self.W - 64, 12, SOFT, limit=3, gap=4)
