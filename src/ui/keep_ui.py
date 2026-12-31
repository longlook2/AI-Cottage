"""存档备份的窗口。"""
import os
import threading
import zipfile
import time

from src.core import keep
from src.ui.nook_ui import CARD, GOLD, MINT, SOFT, WARN, Sheet


def size(n):
    return f"{n / 1048576:.1f} MB" if n >= 1048576 else f"{max(1, round(n / 1024))} KB"


class Safe(Sheet):
    title, W, H = "存档备份", 528, 412

    def paint(self):
        self.head("存档备份", self.message or "每天第一次打开小屋时自动留一份")
        to, state = keep.shelf(self.a.home), keep.STATE
        found = keep.copies(to)
        self.rect(17, 52, 494, 92, CARD)
        if state.get("busy"):
            first = "正在备份…"
        elif found:
            t = time.localtime(found[0][0].stat().st_mtime)
            first = "最近一份：" + time.strftime("%m/%d %H:%M", t) + "，" + size(found[0][0].stat().st_size)
        else:
            first = "还没有备份。"
        self.text(33, 78, first, 15, MINT if found else GOLD, True)
        self.text(33, 102, f"共 {len(found)} 份，占 {size(sum(p.stat().st_size for p, _, _ in found))}。自动的留最近两周和每月第一份。" if found
                  else "关掉再打开小屋，或点下面的「立即备份」。", 12, SOFT)
        self.text(33, 125, "包含记忆、日程和书架。新备份排除密钥、用量历史和任务交接。", 12, SOFT)
        self.button(17, 160, 110, "立即备份", self.part.by_hand, on=True, off=not to or bool(state.get("busy")))
        self.button(135, 160, 110, "打开文件夹", lambda: self.browse(to), off=not found)
        self.button(17, 194, 170, "打开存档文件夹", lambda: self.browse(self.a.home))
        self.button(195, 194, 116, "清理旧交接", lambda: self.clean(to),
                    off=not found or bool(state.get("busy") or state.get("cleaning")))
        older = self.part.older()
        if older:
            self.button(253, 160, 130, "退回旧版本…", lambda: self.back(older[0]))
        y = self.wrap(17, 246, "要恢复时：先关掉小屋，把某一份里的文件解压到存档文件夹，覆盖同名的就行。", 494, 13)
        y = self.wrap(17, y + 6, "备份里大多是明文，请勿公开。书架加了密，只有这台电脑上你的账户能打开。旧版备份可能还留着加密的任务交接。", 494, 12, SOFT)
        if older:
            y = self.wrap(17, y + 6, "对新版不满意，可以点「退回旧版本」，会再问你一次，现在这版也会先留好。", 494, 12, SOFT)
        if state.get("error"):
            self.wrap(17, 378, ("没备份成功，隔十分钟会自动再试：" if self.part.retrying() else "没备份成功：") + state["error"], 494, 12, WARN, limit=2, gap=4)

    def clean(self, folder):
        if not folder or keep.STATE.get("cleaning"):
            return
        if not self.ask("从所有旧版小屋备份中移除协作交接副本？",
                        "这会永久移除各份备份中的 last.bin，可能涉及不同任务。当前任务、书架和其他备份内容不变。"):
            return
        keep.STATE["cleaning"] = True
        self.say("正在清理旧交接…")
        result = []

        def work():
            try:
                count = keep.remove_old_tasks(folder)
                result.append(f"已清理 {count} 份备份中的旧交接。")
            except (OSError, RuntimeError, ValueError, zipfile.BadZipFile):
                result.append("清理中断，请检查备份。已完成的清理不会撤销。")
            finally:
                keep.STATE["cleaning"] = False

        def finish():
            if self.alive():
                if result:
                    self.say(result[0])
                elif keep.STATE.get("cleaning"):
                    self.top.after(120, finish)
                else:
                    self.say("清理未完成，请核对备份。")

        threading.Thread(target=work, name="CottageBackupCleanup", daemon=True).start()
        self.top.after(120, finish)

    def browse(self, to):
        try:
            os.startfile(to)
        except OSError:
            self.say("打不开文件夹。")

    def back(self, tool):
        if self.ask("打开退回工具？", "会弹出一个小窗口，让你选全部退回，还是只退程序、保留新的记忆。选了才会动。"):
            try:
                os.startfile(tool)
            except OSError:
                self.say("打不开退回工具。")