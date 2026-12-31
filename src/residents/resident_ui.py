"""点主人打开的小窗。和客厅、导览共用相同的控件与缩放。"""
import time
import tkinter as tk
from fractions import Fraction

from src.art import art
from src.art import owner_art
from src.residents.banter import NAMES
from src.residents.owner_life import ROUTINES, DATES
from src.art.gift_art import keepsake, toy
from src.residents.owner_friends import CAT_ACTIONS, LEVELS, PRESENTS
from src.ui.nook_ui import Sheet, CARD, MINT, GOLD, SOFT


class Panel(Sheet):
    title, H = "小屋主人", 562

    tab = "home"

    def page(self, tab):
        g = self.a.house.resident
        if tab == "room" and not g:
            return
        if self.tab == "room":
            self.part.day.action = None
            self.save_memo()  # 失败也保留输入框，客厅可照常入座，存档按原机制重试
        if g:
            g.inside = tab == "room"
            if g.inside:
                self.part.cancel()
        self.tab, self.message = tab, ""
        self.cv.configure(cursor="")
        self.draw()

    def save_memo(self):
        seat = self.a.nook["seat"]
        if "memo" not in self.fields:
            return True
        text = self.value("memo")
        if text == seat.desk and not seat.store.failed:
            return True
        seat.desk = text
        if not seat.save():
            self.say("暂时没存上，内容还在，请稍后重试")
            return False
        return True

    def close(self):
        if not self.save_memo():
            return
        self.part.day.action = None
        if self.a.house.resident:
            self.a.house.resident.inside = False
        super().close()

    def lamp(self):
        self.a.settings["owner_lamp"] = not self.a.settings.get("owner_lamp", True)
        self.a.save_settings()
        self.draw()

    def sit(self, activity):
        if self.part.day.action:
            self.part.day.action = None
            self.message = ""
        self.activity = activity
        self.draw()
        if activity == "desk":
            self.fields["memo"].focus_set()

    def daily(self, kind):
        day = self.part.day
        if day.action == kind:
            day.action = None
            self.message = "已停下，这次不计入今天的记录。"
        else:
            day.start(kind)
            self.message = ""
        self.activity = "desk"
        self.draw()

    def invites(self):
        day, h = self.part.day, self.a.house
        who = h.outing[0] if h.outing else day.offer
        self.head("伙伴邀约", "只在你同意后出发")
        self.rect(17, 54, 494, 148, CARD)
        if who:
            d = DATES[who]
            self.image(28, 67, art.person(who, "wave", "down", 1), 3)
            self.text(128, 83, NAMES[who] + "  ·  " + d.title, 16, GOLD, True)
            self.text(128, 114, d.line, 13)
            left = max(0, int(day.until - time.time()))
            if h.outing:
                caption = "正在赴约" if not day.joined else f"还剩 {left} 秒"
                self.text(128, 162, caption, 13, MINT)
                self.button(337, 148, 155, "提前结束", self.end_outing)
            else:
                self.text(128, 162, f"{left} 秒内回应", 12, SOFT)
                self.button(266, 148, 106, "婉拒", day.decline)
                self.button(382, 148, 110, "一起去", day.accept, on=True)
        else:
            look = owner_art.look(self.a.settings.get("owner_look"))
            self.image(30, 67, owner_art.person(look, "wave"), 3)
            self.text(126, 91, day.note or "还没有新邀请", 15, GOLD, True)
            self.text(126, 126, "伙伴空闲时，会在小屋横幅上邀请你。", 12, SOFT)
            self.text(126, 154, "不用马上答复，过两分钟会自动收起。", 12, SOFT)
        for i, (w, d) in enumerate(DATES.items()):
            y = 217 + i*47
            self.rect(17, y, 494, 42, CARD)
            self.image(26, y+1, art.person(w, "stand", "down", 0), 1)
            self.text(66, y+21, NAMES[w], 13, art.LOOK[w]["light"], True)
            self.text(191, y+21, d.title, 13)
            self.text(492, y+21, "客厅" if d.room == "lounge" else "临水露台", 12, SOFT, anchor="e")
        self.text(17, 433, "每次相聚 20 秒，邀请至少间隔半小时。工作和已有约定优先。", 12, SOFT)
        self.text(17, 461, "关闭「自动聚会」或「主动准备」时也会暂停邀约。", 12, SOFT)
        self.button(17, 504, 241, "主动邀约 · 开" if day.enabled else "主动邀约 · 关", day.toggle, on=day.enabled)
        self.button(270, 504, 241, "返回主人", lambda: self.page("home"))

    def end_outing(self):
        self.part.day.stop("已提前结束，伙伴可以去忙自己的事了。")
        self.draw()

    def paint(self):
        if self.tab == "invites":
            return self.invites()
        if self.tab == "room":
            return self.room()
        if self.tab == "cat":
            return self.cat()
        if self.tab == "gifts":
            return self.gifts()
        if self.tab == "friends":
            return self.friends()
        self.home()

    def room(self):
        from src.art.room_art import room
        from src.residents.house import sky
        from src.ui import wharf
        from src.ui.wharf import london
        a, h = self.a, self.a.house
        now = london(time.time())
        self.head("我的房间", a.ui_word(wharf.CITY) + "   ·   " + now.strftime("%H:%M"))
        lamp = a.settings.get("owner_lamp", True)
        day = self.part.day
        activity = "read" if h.quiet else day.action or getattr(self, "activity", "desk")
        frame = int(time.time()) % 2 if day.action and not h.still else 0
        artboard = room(h.resident.look, h.layout[0], h.sky or sky(now), h.weather, lamp, activity,
                        a.nook["seat"].friends.display, frame)
        # 先按整数放大再采样，125% 缩放下家具和点击位置仍然对齐。
        z = Fraction(2 * a.scale).limit_denominator(4)
        photo = tk.PhotoImage(data=artboard.png(), format="png").zoom(z.numerator).subsample(z.denominator)
        self.pictures.append(photo)
        self.cv.create_image(a.px(264), a.px(161), image=photo, tags="page")
        if not h.quiet and not day.action:
            self.click(28, 146, 116, 86, lambda: self.daily("sleep"))
            self.click(168, 70, 190, 68, lambda: self.sit("window"))
            self.click(198, 139, 46, 46, self.lamp)
            self.click(179, 186, 177, 55, lambda: self.sit("desk"))
            self.click(404, 72, 95, 150, lambda: a.nook_open(a.nook["shelf"]))
        for j, (key, label) in enumerate((("desk", "坐到书桌前"), ("read", "看书"), ("window", "窗边看河"))):
            self.button(18 + 124*j, 282, 116, label, lambda k=key: self.sit(k), on=activity == key, off=h.quiet)
        self.button(390, 282, 120, "关台灯" if lamp else "开台灯", self.lamp, off=activity in ("sleep", "bath"))
        today = day.today(time.time())
        for j, (kind, (name, secs, _)) in enumerate(ROUTINES.items()):
            active = day.action == kind
            label = ("起床" if kind == "sleep" else "结束" + name) if active else f"{name}  ·  {secs} 秒"
            self.button(18 + j*167, 320, 158, label, lambda k=kind: self.daily(k), on=active, off=h.quiet)
        hint = "今天已完成  ·  " + ("  ·  ".join(a.ui_word(ROUTINES[k][0]) for k in ROUTINES if k in today) or "还没有，点上面的按钮开始")
        if day.action:
            name, seconds, _ = ROUTINES[day.action]
            left = min(seconds, max(0, day.until - time.time()))
            hint = f"正在{name}  ·  还剩 {int(left+.99)} 秒     离开房间会取消这次活动"
            self.rect(18, 378, 492, 4, CARD)
            self.rect(18, 378, int(492*(1-left/seconds)), 4, MINT)
        self.text(18, 363, "陪读中，结束后可以继续。" if h.quiet else hint, 12, MINT)
        self.text(18, 405, "书桌便签", 14, GOLD, True)
        self.text(510, 405, "仅存本机  ·  关窗自动保存  ·  最多 80 字", 12, SOFT, anchor="e")
        self.entry("memo", 18, 424, 400, h=34, first=a.nook["seat"].desk,
                   enter=lambda: self.say("便签已保存") if self.save_memo() else None)
        self.button(426, 424, 84, "保存", lambda: self.say("便签已保存") if self.save_memo() else None, h=34)
        self.text(18, 479, "存档暂未写入，稍后自动重试。" if a.nook["seat"].store.failed else self.message or "点床可以睡觉，点窗户、台灯、书桌或书柜也能互动。", 12, MINT)
        self.button(18, 506, 115, "打开书架", lambda: a.nook_open(a.nook["shelf"]))
        self.button(141, 506, 115, "陪读计时", lambda: self.part.act("focus"))
        self.button(264, 506, 115, "好感度", lambda: self.page("friends"))
        self.button(387, 506, 123, "回到小屋", lambda: self.page("home"), on=True)

    selected = "claude"

    def pick(self, who):
        self.selected = who
        self.say("")

    def unwrap(self, level):
        if self.part.collect(self.selected, level):
            self.say({3: PRESENTS[self.selected][3], 15: "已摆进房间，逗猫时也会用这件玩具。",
                      40: "合照已摆进房间，换装后照片也会更新。"}[level])

    def put_away(self):
        seat = self.a.nook["seat"]
        seat.friends.display = None
        seat.save()
        self.say("已收进礼物盒，随时可以再摆出来。")

    def gifts(self):
        a, home, who = self.a, self.part, self.selected
        s, h = a.nook["seat"], a.house
        f, look = s.friends, owner_art.look(a.settings.get("owner_look"))
        self.head("伙伴礼物", f"礼物盒  ·  {f.pending()} 份待拆")
        for i, w in enumerate(("claude", "gpt", "muse", "gemini")):
            fresh = any(n <= f.score(w) and n not in f.rows[w]["opened"] for n in LEVELS)
            self.button(17 + i*125, 53, 119, NAMES[w] + ("  •" if fresh else ""), lambda w=w: self.pick(w), on=w == who)
        self.rect(17, 96, 494, 82, CARD)
        self.image(22, 97, owner_art.person(look, "gift", "right"), 2)
        self.image(73, 97, art.person(who, "wave", "left", 0), 2)
        self.text(137, 120, NAMES[who] + "  ·  " + f.stage(who) + "  " + str(f.score(who)), 14, MINT, True, width=190)
        self.text(137, 151, "每人每天一次  ·  好感 +2", 12, SOFT, width=190)
        ready = home.available(who) and bool(h.resident)
        label = ("今天已送" if not f.can_give(who, time.time()) else "正在送礼" if home.request and home.request[:2] == ("gift", who)
                 else "先回到屋里" if not h.resident else "伙伴正忙" if not ready else "")
        self.button(338, 119, 155, label or "送" + PRESENTS[who][0], lambda: home.act("gift", who),
                    on=not label, off=bool(label), h=34)
        self.text(17, 202, "来自 " + NAMES[who] + " 的回礼", 14, GOLD, True)
        self.text(510, 202, "房间里可以摆一件", 12, SOFT, anchor="e")
        for i, (level, name) in enumerate(zip(LEVELS, ("手写卡", PRESENTS[who][1] + "  ·  猫玩具", "双人合照"))):
            y = 221 + i*72
            opened = level in f.rows[who]["opened"]
            placed = f.display == (who, level)
            locked = f.score(who) < level
            self.rect(17, y, 494, 66, CARD)
            self.image(30, y+9, keepsake(look, who, level), 2)
            self.text(110, y+22, name, 13, SOFT if locked else GOLD, True, width=213)
            self.text(110, y+45, f"{level} 分解锁" if locked else "已收藏" if opened else "有一份新礼物", 12, SOFT, width=213)
            action = "收起来" if placed else "摆进房间" if opened else "拆开" if not locked else f"还差 {level-f.score(who)} 分"
            self.button(364, y+18, 128, action, self.put_away if placed else lambda n=level: self.unwrap(n),
                        on=not locked and not opened, off=locked)
        note = self.message or (PRESENTS[who][3] if 3 in f.rows[who]["opened"] else "达到对应好感度后，伙伴会把回礼放进这里。")
        self.text(17, 462, "存档暂未写入，稍后自动重试。" if s.store.failed else note, 12, MINT)
        self.button(17, 503, 158, "我的房间", lambda: self.page("room"), off=not h.resident)
        self.button(185, 503, 158, "好感度", lambda: self.page("friends"))
        self.button(353, 503, 158, "返回主人", lambda: self.page("home"))

    def use_toy(self, who):
        s = self.a.nook["seat"]
        if who is None or 15 in s.friends.rows[who]["opened"]:
            s.friends.toy = who
            s.save()
            self.draw()

    def cat(self):
        h, home, s = self.a.house, self.part, self.a.nook["seat"]
        kitty, f = s.kitty, s.friends
        self.head("陪猫咪玩", "亲近度  ·  " + str(kitty.score) + " / 100")
        self.rect(17, 54, 494, 120, CARD)
        self.image(40, 78, owner_art.person(owner_art.look(self.a.settings.get("owner_look")), "wand", "right"), 2)
        self.image(109, 113, art.cat("wand", "left", 1), 2)
        self.image(84, 100, toy(f.toy), 2)
        self.text(185, 88, "一起散步中" if home.follow_until else "贴心跟班" if kitty.score >= 3 else "慢慢熟悉", 16, GOLD, True)
        self.text(185, 121, "摸猫、逗猫、喂零食，每天各加 1 分。", 12, SOFT)
        self.text(185, 146, "满 3 分就能叫猫咪跟着你走。", 12, SOFT)
        busy = not h.resident or home.cat_busy()
        fed = not kitty.can_treat(time.time())
        for i, (kind, name) in enumerate((("pet", "摸摸头"), ("wand", "逗猫"), ("treat", "今天已喂" if fed else "喂零食"))):
            self.button(17+i*167, 188, 160, name, lambda k=kind: home.act(k), off=busy or (kind == "treat" and fed), h=34)
        self.text(17, 257, "猫咪的玩具", 14, GOLD, True)
        self.text(510, 257, "与伙伴达到 15 分后去礼物盒拆开", 12, SOFT, anchor="e")
        for i, w in enumerate((None, "claude", "gpt", "muse", "gemini")):
            x = 17 + 100*i
            self.image(x+33, 282, toy(w), 2)
            locked = w and 15 not in f.rows[w]["opened"]
            self.button(x, 322, 94, "羽毛" if not w else PRESENTS[w][1], lambda w=w: self.use_toy(w),
                        on=f.toy == w, off=bool(locked))
            self.text(x+47, 368, NAMES[w] if w else "自带", 11, SOFT, anchor="center")
        wait = h.cat.path or any(p.routine == "pet" for p in h.people.values())
        self.button(17, 398, 195, "停止跟随" if home.follow_until else "跟我走  ·  60 秒", home.follow,
                    off=not home.follow_until and bool(busy or wait or kitty.score < 3), on=bool(home.follow_until), h=34)
        self.text(229, 415, "点小屋空地，猫咪会跟到你身边。", 12, SOFT)
        note = ("先回到屋里，站起来再陪猫咪玩。" if not h.resident else "现在不方便，稍后再来吧。" if busy
                else "主人正在去找猫咪。" if home.request and home.request[0] in CAT_ACTIONS
                else "猫咪正忙，稍后就能散步。" if wait and not home.follow_until else "零食每天只能喂一次，按小屋日期更新。")
        self.text(17, 462, "存档暂未写入，稍后自动重试。" if s.store.failed else note, 12, MINT)
        self.button(17, 503, 241, "伙伴礼物", lambda: self.page("gifts"))
        self.button(270, 503, 241, "返回主人", lambda: self.page("home"))

    def friends(self):
        home, seat = self.part, self.a.nook["seat"]
        self.head("伙伴好感度", "每位伙伴单独计算  ·  满分 100")
        for i, who in enumerate(("claude", "gpt", "muse", "gemini")):
            y = 54 + i*66
            f = seat.friends
            score = f.score(who)
            self.rect(17, y, 494, 60, CARD)
            self.image(24, y-9, art.person(who, "wave", "down", 0), 2)
            self.text(87, y+21, NAMES[who], 14, b=True)
            self.text(224, y+21, f.stage(who), 13, MINT)
            self.text(491, y+21, str(score) + " / 100", 12, GOLD, True, anchor="e")
            self.rect(87, y+39, 404, 6, "#282235")
            if score:
                self.rect(87, y+39, 4.04*score, 6, art.LOOK[who]["shirt"])
        self.text(18, 345, "招呼 +1    击掌 +2    聊天 +3    咖啡或拼图 +2    送礼 +2", 13, GOLD, True)
        self.text(18, 375, "每人每类每天记一次，按小屋日期算。3 分熟悉，15 分朋友，40 分知己。", 12, SOFT)
        self.text(18, 405, "暂时没存上，稍后会重试。" if seat.store.failed else "熟悉后，空闲的伙伴偶尔会走过来打招呼。在自己房间里不会被打扰。", 12, SOFT)
        self.button(17, 458, 240, "主动打招呼 · 开" if home.visits else "主动打招呼 · 关", home.toggle_visits, on=home.visits)
        self.button(268, 458, 117, "伙伴礼物", lambda: self.page("gifts"))
        self.button(394, 458, 117, "返回主人", lambda: self.page("home"))

    def home(self):
        home, h = self.part, self.a.house
        seat = self.a.nook["seat"]
        hint = "点空地走过去  ·  按住 Shift 点选物件附近" if h.resident else (
            "先从客厅起身，就能回自己的房间" if h.guest else "先点回家，就能进自己的房间")
        self.head("小屋主人", hint)
        self.rect(17, 52, 494, 87, CARD)
        look = owner_art.look(self.a.settings.get("owner_look"))
        self.image(26, 56, owner_art.person(look, "wave"), 2)
        self.text(87, 80, home.status(), 15, MINT, True, width=152)
        self.text(87, 111, "自动散步" if home.auto else "手动走动", 12, SOFT)
        self.button(246, 65, 124, "暂停散步" if home.auto else "自动散步", home.toggle_walk)
        self.button(378, 65, 118, "出门" if home.at_home else "回家", home.toggle_home, on=not home.at_home, off=bool(h.guest))
        self.button(246, 99, 124, "换装", lambda: home.act("dress"))
        self.button(378, 99, 118, "回到客厅" if seat.seated else "坐进客厅", lambda: home.act("seat"), on=True)
        pending = seat.friends.pending()
        invite = "收到邀请" if home.day.offer else "正在赴约" if h.outing else "伙伴邀约"
        for i, (tab, name) in enumerate((("room", "我的房间"), ("cat", "陪猫咪玩"),
                                        ("gifts", f"礼物 · {pending} 待拆" if pending else "伙伴礼物"),
                                        ("friends", "好感度"), ("invites", invite))):
            lit = (tab == "gifts" and bool(pending)) or (tab == "invites" and bool(home.day.offer or h.outing))
            self.button(17+i*100, 511, 94, name, lambda t=tab: self.page(t), h=32,
                        on=lit, off=tab == "room" and not h.resident)
        self.text(17, 164, "找伙伴", 14, GOLD, True)
        tip = "存档暂未写入，会自动重试" if seat.store.failed else "单聊只请一位，记录保存在客厅"
        self.text(510, 164, tip, 12, SOFT, anchor="e")
        for i, w in enumerate(("claude", "gpt", "muse", "gemini")):
            y = 184 + i * 42
            can, solo, state = home.availability(w)
            self.rect(17, y, 494, 39, CARD)
            self.rect(17, y+4, 3, 31, art.LOOK[w]["shirt"])
            self.image(24, y, art.person(w, "stand", "down", 0), 1)
            self.text(57, y + 13, NAMES[w], 13, art.LOOK[w]["light"], True)
            self.text(57, y + 30, f"{seat.friends.stage(w)}  ·  {seat.friends.score(w)}", 10, SOFT)
            label = {"waiting": "待确认", "offline": "休息", "busy": "忙碌"}.get(state, "空闲" if can else "有事")
            self.text(154, y + 20, label, 12, SOFT, width=70)
            for j, (kind, label) in enumerate(home.greetings):
                disabled = (not solo or seat.seated or bool(seat.pending)) if kind == "solo" else not (can and h.resident)
                self.button(229 + j * 93, y + 6, 86, label, lambda k=kind, who=w: home.act(k, who), off=disabled)
        self.text(17, 376, "在家走走", 14, GOLD, True)
        if not h.care("feed") or not h.care("water"):
            self.text(510, 376, "可到「布置小屋」添置鱼缸或盆栽", 12, SOFT, anchor="e")
        for j, (kind, label) in enumerate((("pet", "摸猫"), ("water", "浇花"), ("feed", "喂鱼"), ("watch", "看河景"))):
            self.button(17 + 125 * j, 395, 119, label, lambda k=kind: home.act(k), off=not h.resident)
        self.text(17, 448, "一起做", 14, GOLD, True)
        for j, (kind, label) in enumerate((("coffee", "喝咖啡"), ("puzzle", "拼图"), ("focus", "陪读"))):
            self.button(17 + 167 * j, 467, 160, label, lambda k=kind: home.act(k),
                        off=kind != "focus" and bool(h.scene or h.quiet or seat.solo))
