"""陪读的窗口：没开始时选时长和科目，开始后看沙漏，下面是最近一周。"""
import time

from src.art import owner_art
from src.ui.chat_ui import CARD, GOLD, MINT, SOFT, TEXT
from src.activities.focus import LENGTHS, REST, TINT
from src.ui.nook_ui import WARN, Sheet
from src.ui.wharf import london


class Timer(Sheet):
    title, W, H = "陪读", 528, 560

    def __init__(self, part):
        self.length, self.subject, self.sure = part.length, None, False
        super().__init__(part)

    def begin(self, minutes=None, subject=None):
        own = self.value("subject")
        self.part.start(minutes or self.length, subject or own or self.subject or "")
        self.sure = False
        self.say("")

    def stop(self):
        """看到一半误点了可惜，要点两下。"""
        if not self.sure:
            self.sure = True
            return self.draw()
        self.sure = False
        self.part.stop()
        last = self.part.last
        self.say(f"看了 {last['secs'] // 60} 分钟，也算数。" if last else "还不到一分钟，这次没记。")

    def choose(self, length=None, subject=None):
        self.length = length or self.length
        if subject:
            self.subject = None if self.subject == subject else subject
            self.clear("subject")
        self.draw()

    def paint(self):
        now, part = time.time(), self.part
        self.head("陪读", "到点会响一次" if self.a.settings["sound"] else "到点任务栏会闪一下")
        self.running(now) if part.now else self.setup()
        today, week = part.totals(now)
        self.rect(17, 372, self.W - 34, 171, CARD)
        self.text(32, 394, "今天", 13, SOFT)
        self.text(max(70, 40 + self.wide("今天", 13)), 394, f"{today} 分钟", 15, TINT, True)
        self.text(190, 394, "本周", 13, SOFT)
        self.text(max(228, 198 + self.wide("本周", 13)), 394, f"{week} 分钟", 15, TINT, True)
        if part.store.failed:
            self.text(self.W - 32, 394, "刚才没存上，正在重试", 12, WARN, anchor="e")
        self.bars(now)

    def bars(self, now):
        rows = self.part.week(now)
        most = max(60, *(n for _, n in rows))
        for i, (day, n) in enumerate(rows):
            x, last = 38 + i * 66, i == 6
            h = round(74 * n / most)
            self.rect(x, 508, 42, 2, "#4a3c50")
            if n:
                self.rect(x, 508 - max(2, h), 42, max(2, h), TINT if last else "#a88452")
                self.text(x + 21, 499 - max(2, h), str(n), 11, TEXT, anchor="center")
            self.text(x + 21, 524, "今天" if last else "周" + "一二三四五六日"[day.weekday()], 11, TEXT if last else SOFT, anchor="center")

    def setup(self):
        last = self.part.last
        if last and last["done"] and time.time() - last["start"] - last["secs"] < 1800:
            self.text(17, 66, f"看完了 {last['plan']} 分钟，歇 {REST} 分钟再来。", 15, MINT, True)
            self.button(self.W - 137, 52, 120, "再来一段", lambda: self.begin(last["plan"], last["subject"]))
        else:
            self.text(17, 66, self.message or "开始以后，小人各自回书房看书，不聚会也不打扰你。", 13, WARN if self.message else SOFT, width=self.W - 34)
        self.text(17, 106, "看多久", 13, GOLD, True)
        for i, n in enumerate(LENGTHS):
            self.button(80 + i * 98, 92, 90, f"{n} 分钟", lambda n=n: self.choose(n), on=n == self.length)
        self.text(17, 146, "看什么", 13, GOLD, True)
        private = self.a.settings.get("private")
        names = [] if private else self.part.subjects()
        for i, s in enumerate(names):
            x, y, w = 17 + i % 2 * 250, 164 + i // 2 * 36, 244
            self.button(x, y, w, self.a.fit(s, self.a.font(12, True), self.a.px(w - 16)), lambda s=s: self.choose(subject=s), on=s == self.subject, own=True)
        y = 164 + (len(names) + 1) // 2 * 36
        if not names:
            self.text(80, 146, "标题藏起来了，自己写就行" if private else "日程里暂时没有课和任务，自己写就行", 12, SOFT)
        self.text(17, y + 20, "自己写" if names else "这次看", 12, SOFT, width=47)
        self.entry("subject", 66, y + 4, self.W - 83, limit=24, enter=self.begin)
        self.button(17, 306, self.W - 34, f"开始 {self.length} 分钟", self.begin, on=True, h=40)

    def running(self, now):
        one, left = self.part.now, min(self.part.now["plan"] * 60, int(self.part.left(now) + .999))
        level = min(4, int(left / (one["plan"] * 60) * 4) + 1)
        self.rect(17, 56, self.W - 34, 292, CARD)
        self.image(56, 92, owner_art.glass(level, int(now) % 2), 11)
        name = "已隐藏标题" if self.a.settings.get("private") else one["subject"]
        self.text(200, 112, name, 17, GOLD, True, width=self.W - 236, own=name not in ("已隐藏标题", "看书"))
        f = self.a.font(52, True, True)
        self.cv.create_text(self.a.px(198), self.a.px(172), text=f"{left // 60:02d}:{left % 60:02d}", font=f, fill=TEXT, anchor="w", tags="page")
        self.text(200, 226, f"共 {one['plan']} 分钟，{london(one['end']).strftime('%H:%M')} 结束", 13, SOFT)
        self.text(200, 250, "大家都回书房看书了。关掉这个窗口也照样计时。", 12, SOFT, width=self.W - 232)
        self.button(200, 288, 130, "确定结束" if self.sure else "提前结束", self.stop)
        if self.sure:
            self.button(340, 288, 100, "接着看", lambda: (setattr(self, "sure", False), self.draw()))
