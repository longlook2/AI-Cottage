"""连载剧场的窗口：左边大海报，右边简介和按钮，下面是六集的记录。没看过的只写「未放映」，不剧透。"""
import time

from src.art import theatre_art
from src.residents.banter import NAMES
from src.i18n.translations import quoted, tr
from src.ui.chat_ui import CARD, GOLD, MINT, SOFT, TEXT
from src.ui.nook_ui import WARN, Sheet
from src.activities.plays import EPISODES, ORDER, PLAYS
from src.activities.theatre import evening
from src.ui.wharf import london

DAYS = "一二三四五六日"


class Playbill(Sheet):
    title, W, H = "连载剧场", 640, 622

    def __init__(self, part):
        self.key, self.art = None, {}
        super().__init__(part)

    def lift(self):
        self.key, self.message = None, ""  # 再点海报，回到今晚这部
        super().lift()

    # ----- 按钮 -----

    def look(self, key):
        self.key, self.message = key, ""
        self.draw()

    def switch(self):
        self.part.switch(self.key)
        self.say("换好了。" + ("这部接着上次往下放。" if self.part.at[self.key] else "这部从第 1 集放起。"))

    def play(self, replay=None):
        why = self.part.start(replay)
        self.say(why or "开场啦，回客厅看。")

    # ----- 画 -----

    def poster(self, key):
        if key not in self.art:
            self.art[key] = theatre_art.poster(key)
        return self.art[key]

    def paint(self):
        part, now = self.part, time.time()
        show, row, scene = part.tonight(now), part.aired(now), part.a.house.scene
        self.key = key = self.key or show.play
        p, at = PLAYS[key], part.at[key]
        self.head("连载剧场", "每晚一集，傍晚五点以后开演")
        self.image(20, 50, self.poster(key), 3)
        x = 176
        far = f"{p.kind} · " + ("已演完" if at == EPISODES else f"看到第 {at} 集" if at else "还没开始")
        self.text(x, 64, p.name, 19, TEXT, True, width=self.W - x - 32 - self.wide(far, 12))
        self.text(self.W - 20, 65, far, 12, SOFT, anchor="e")
        self.wrap(x, 94, p.blurb, self.W - x - 20, 13, SOFT, limit=2)
        self.rect(x, 128, self.W - x - 20, 56, CARD)
        self.text(x + 14, 145, self.state(now, show, row, scene), 13, GOLD, True, width=self.W - x - 48)
        self.text(x + 14, 168, self.message or self.next(now, show, row, scene), 12, MINT if self.message else SOFT, width=self.W - x - 48)
        busy = bool(scene)
        self.button(x, 196, 170, f"{'重温' if show.replay else '现在放'}第 {show.ep} 集" if key == show.play else f"回到《{PLAYS[show.play].name}》",
                    self.play if key == show.play else lambda: self.look(show.play), on=key == show.play, off=busy and key == show.play)
        if key != part.play and at < EPISODES:
            self.button(x + 180, 196, 120, "换成这部", self.switch)
        self.strip(x, 238, key)
        for n in range(1, EPISODES + 1):
            self.episode(n, 304 + (n - 1) * 50, key, at, busy)
        if part.store.failed:
            self.text(20, 612, "这次没存下来，请检查文件夹权限。", 11, WARN)

    def state(self, now, show, row, scene):
        if scene and scene.show:
            return f"正在放{scene.show.title}" + ("（重温）" if scene.show.replay else "")
        name = f"《{PLAYS[show.play].name}》第 {show.ep} 集"
        if row:
            return "今天放过了：" + name
        return ("今晚重温" if show.replay else "今晚放") + name

    def next(self, now, show, row, scene):
        part = self.part
        if scene:
            return "演完才算这一集，中途停了下次重来。" if scene.show else "客厅里正聚着，等这一场结束再放。"
        if row:
            key = part.coming()
            return f"下一个晚上放《{PLAYS[key].name}》第 {part.at[key] + 1} 集。" if key else "五部都演完了，下一个晚上接着重温。"
        if show.replay:
            return "五部都演完了，每晚挑一集很久没看的。"
        return "他们有空就会自己开演，也可以现在就放。" if evening(now) else "傍晚五点以后他们会自己开演，也可以现在就放。"

    def strip(self, x, y, key):
        """五部的小海报，点哪张看哪部。"""
        for i, k in enumerate(ORDER):
            u = x + i * 90
            self.rect(u, y, 84, 56, "#4b3a59" if k == key else CARD)
            self.image(u + 5, y + 3, theatre_art.wall(k, k == self.part.play), 3)
            at = self.part.at[k]
            self.text(u + 60, y + 20, f"{at}/{EPISODES}", 13, TEXT if at else SOFT, True, anchor="center")
            self.text(u + 60, y + 39, "在演" if k == self.part.play else "演完" if at == EPISODES else "停着" if at else "没看", 11,
                      GOLD if k == self.part.play else SOFT, anchor="center")
            self.click(u, y, 84, 56, lambda k=k: self.look(k))

    def episode(self, n, y, key, at, busy):
        self.rect(20, y, self.W - 40, 46, CARD if n % 2 else "#2a2132")
        e, row = PLAYS[key].eps[n - 1], self.part.first(key, n)
        self.text(34, y + (15 if n <= at else 23), f"第 {n} 集", 13, TEXT if n <= at else SOFT, True)
        if n > at:
            return self.text(94, y + 23, "未放映", 13, SOFT)
        self.text(94, y + 15, e.name, 13, GOLD, True)
        if row:
            t = london(row["at"])
            self.text(self.W - 124, y + 15, f"{t.month}/{t.day} 周{DAYS[t.weekday()]} · " + "、".join(NAMES[k] for k in row["cast"]), 12, SOFT, anchor="e")
            self.text(34, y + 34, quoted(self.a, row["quote"]), 12, TEXT, width=self.W - 170, own=True)
        else:
            self.text(34, y + 34, "看过，那天的记录没留下来。", 12, SOFT)
        self.button(self.W - 104, y + 9, 72, "重温", lambda: self.play((key, n)), off=busy)
