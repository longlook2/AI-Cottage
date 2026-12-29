"""小屋所在城市的时间、天气和只读的 Notion 日程。"""
import cottage
import skyline
from datetime import datetime, timedelta, timezone
import math
import os
import re
from queue import SimpleQueue
from threading import Thread
import time

from records import load_json, save_json

URL = "https://api.open-meteo.com/v1/forecast?latitude=51.51&longitude=-0.13&current=temperature_2m,weather_code,is_day,wind_speed_10m&daily=sunrise,sunset&timezone=Europe%2FLondon&forecast_days=1&timeformat=unixtime"


def notion_page(value):
    """只接受规范的 Notion 页面链接。"""
    if isinstance(value, str) and re.fullmatch(r'https://app\.notion\.com/p/[a-f0-9]{32}', value):
        return value
    return ""

CITY = cottage.DEFAULT
DEFAULT_URL = URL


def set_city(city):
    global CITY, URL
    CITY = skyline.CITY = city
    place = cottage.CITIES[city]
    if place.lat is None:
        URL = ""  # 不知道在哪，就不查天气
        return
    params = f"latitude={place.lat}&longitude={place.lon}&timezone={place.zone.replace('/', '%2F')}"
    URL = DEFAULT_URL.split('?')[0]+'?'+params+'&current=temperature_2m,weather_code,is_day,wind_speed_10m&daily=sunrise,sunset&forecast_days=1&timeformat=unixtime'


def london(stamp):
    """小屋时钟，按所选城市。名字是从前只有伦敦时留下的。预算另按英国自然月。"""
    place = cottage.CITIES[CITY]
    if place.land == "GB":
        return uk_time(stamp)
    if place.hours is None:
        return datetime.fromtimestamp(stamp, timezone.utc).astimezone()  # 电脑自己的时间
    return datetime.fromtimestamp(stamp, timezone(timedelta(hours=place.hours + summer(stamp, place))))


def sunday(year, month, n):
    """某月第 n 个周日的零点。n 是 0 时要最后一个。只用在有 31 天的月份。"""
    if not n:
        last = datetime(year, month, 31)
        return last - timedelta(days=(last.weekday() + 1) % 7)
    first = datetime(year, month, 1)
    return first + timedelta(days=(6 - first.weekday()) % 7 + 7 * (n - 1))


def summer(stamp, place):
    """这一刻是不是夏令时。标准 Python 在 Windows 上没有时区库，各地规则自己算。"""
    utc = datetime.fromtimestamp(stamp, timezone.utc).replace(tzinfo=None)
    local, hour = utc + timedelta(hours=place.hours), timedelta(hours=1)  # 一律按标准时间比
    if place.summer == "eu":
        return sunday(utc.year, 3, 0) + hour <= utc < sunday(utc.year, 10, 0) + hour
    if place.summer == "us":
        return sunday(local.year, 3, 2) + 2 * hour <= local < sunday(local.year, 11, 1) + hour
    if place.summer == "au":
        return not sunday(local.year, 4, 1) + 2 * hour <= local < sunday(local.year, 10, 1) + 2 * hour
    return False


def sun(day):
    """这一天大约几点日出日落。没开天气时用来定天色。"""
    place = cottage.CITIES[CITY]
    if place.lat is None:
        return 6, 18
    tilt = -math.radians(23.44) * math.cos(2 * math.pi * (day.timetuple().tm_yday + 10) / 365)
    half = math.degrees(math.acos(max(-1, min(1, -math.tan(math.radians(place.lat)) * math.tan(tilt))))) / 15
    noon = 12 - place.lon / 15 + day.utcoffset().total_seconds() / 3600
    return int(noon - half), int(noon + half)


def uk_time(stamp):
    # Windows 的标准 Python 没有 IANA 时区库。英国在三、十月最后一个周日的 UTC 01:00 换时。
    utc = datetime.fromtimestamp(stamp, timezone.utc)
    def boundary(month):
        last = datetime(utc.year, month, 31, 1, tzinfo=timezone.utc)
        return last - timedelta(days=(last.weekday() + 1) % 7)
    bst = boundary(3) <= utc < boundary(10)
    return utc.astimezone(timezone(timedelta(hours=int(bst)), "BST" if bst else "GMT"))


def moment(s):
    dt = datetime.fromisoformat(s)
    if dt.tzinfo:
        return dt.timestamp()
    wall = int(dt.replace(microsecond=0, tzinfo=timezone.utc).timestamp())
    near = wall - london(wall).utcoffset().total_seconds()
    return wall - london(near).utcoffset().total_seconds()  # 时差大的城市，换夏令时那天要再对一次


def condition(code):
    if code in (0, 1):
        return "clear", "晴" if not code else "少云"
    if code in (2, 3):
        return "cloud", "多云" if code == 2 else "阴"
    if code in (45, 48):
        return "fog", "有雾"
    if code in (71, 73, 75, 77, 85, 86):
        return "snow", "有雪"
    if code >= 95:
        return "storm", "雷雨"
    if 51 <= code <= 67 or 80 <= code <= 82:
        return "rain", "毛毛雨" if code < 60 else "阵雨" if code >= 80 else "有雨"
    return "unknown", "天气未知"


def forecast():
    # 这是唯一的网络请求。请求参数固定，无需密钥。
    import json
    from urllib.request import urlopen
    with urlopen(URL, timeout=8) as res:
        data = json.loads(res.read(65536))
    c, day = data['current'], data["daily"]
    return dict(at=c['time'], temp=c['temperature_2m'], wind=c['wind_speed_10m'],
                code=c['weather_code'], rise=day['sunrise'][0], down=day['sunset'][0])


def valid(r):
    return (isinstance(r, dict) and all(isinstance(r.get(k), (int,float)) and math.isfinite(r[k])
                                       for k in ('at','temp','wind','code','rise','down'))
            and 0 < r['rise'] < r['down'] < 1e10 and 0 < r['at'] < 1e10
            and -80 < r['temp'] < 70 and 0 <= r['wind'] < 500)


class Weather:
    def __init__(self, home):
        self.file = os.path.join(home, f'wharf-weather-{CITY}.json')
        self.queue = SimpleQueue()
        r = load_json(self.file)
        self.sample = r if valid(r) else None
        self.next = 0
        self.busy = self.error = False

    def refresh(self, now, force=False):
        if not URL or self.busy or (not force and now < self.next):
            return
        self.busy = True
        def fetch():
            try:
                r = forecast()
                self.queue.put(r if valid(r) else None)
            except Exception:
                self.queue.put(None)
        Thread(target=fetch, daemon=True, name="Weather").start()

    def tick(self, now):
        if not self.queue.empty():
            r = self.queue.get()
            self.busy = False
            self.error = not r or not -900 <= now - r['at'] <= 5400
            if not self.error:
                self.sample = r
                try:
                    save_json(self.file, r)
                except OSError:
                    pass
            self.next = now + (300 if self.error else 900)
        self.refresh(now)

    def current(self, now):
        r = self.sample
        return r if r and -900 <= now - r['at'] <= 5400 else None

    def sky(self, now):
        r = self.sample
        if r and london(r['rise']).date() == london(now).date():
            if min(abs(now-r['rise']),abs(now-r['down'])) < 1600:
                return 'dusk'
            return 'day' if r['rise'] < now < r['down'] else 'night'

    def label(self, now, details=False):
        r = self.current(now)
        if not URL:
            return "这里没有天气"
        if not r:
            return "天气更新中" if self.busy else "天气暂不可用"
        _, desc = condition(r["code"])
        label = f"{desc}  {r['temp']:.1f}°C"
        if details:
            label += f"   风速 {r['wind']:.0f} km/h"
        if self.error or now-r['at'] > 2100:
            label += " · 缓存"
        return label


class Agenda:
    def __init__(self, home):
        self.file = os.path.join(home, 'agenda.json')
        self.overview = ''
        self.main = None
        self.items, self.updated, self.coverage = [], None, None
        self.mtime, self.check_at, self.minute = None, 0, None
        self.error = False
        self.active, self.lesson, self.tasks, self.events, self.other = [], [], [], [], []

    def read(self):
        try:
            st = os.stat(self.file)
            stamp = (st.st_mtime_ns, st.st_size, st.st_ino)
            if stamp == self.mtime:
                self.error = False
                return
            a = load_json(self.file)
            rows = []
            for r in a["items"]:
                kind = r["kind"]
                title = ' '.join(r['title'].split())[:180]
                if not title or r.get('status') in ('Done','Submitted','Graded','已完成','Cancelled','已取消'):
                    continue
                row = dict(r, title=title)
                if "link" in row:
                    row["link"] = notion_page(row["link"])
                start = r.get("start")
                row['timed'] = bool(start and len(start) > 10)
                row['at'] = moment(start) if start else None
                row['until'] = moment(r['end']) if r.get('end') else row['at']
                if start and not row['timed'] and not r.get('end'):
                    row['until'] = moment((datetime.fromisoformat(start) + timedelta(days=1)).date().isoformat())
                elif row['timed'] and not r.get('end') and kind in ('课程','日程'):
                    row['until'] = row['at']+3600  # 没写什么时候下课，先当一小时
                rows.append(row)
            updated = moment(a['updated'])
            coverage = moment(a['coverage'])
            self.overview = notion_page(a.get("overview"))
            self.items, self.updated, self.coverage = rows, updated, coverage
            self.mtime, self.minute, self.error = stamp, None, False
        except FileNotFoundError:
            self.error = self.mtime is not None
        except (KeyError, ValueError, TypeError, AttributeError, OSError, OverflowError):
            self.error = True

    def tick(self, now):
        if now >= self.check_at:
            self.read()
            self.check_at = now+10
        minute = int(now // 60)
        if self.minute == minute:
            return
        self.minute = minute
        rows = sorted(self.items, key=lambda r: r['at'] if r["at"] is not None else float("inf"))
        self.events = [r for r in rows if r['kind'] in ('课程','日程') and r['at'] is not None and r['until'] > now]
        self.tasks = [r for r in rows if r["kind"] not in ('课程','日程') and r['at'] is not None and r['until'] >= now]
        self.other = [r for r in rows if r["kind"] not in ('课程','日程') and (r['at'] is None or r['until'] < now)]
        self.active = [r for r in self.events if r["at"] <= now]
        # 全天的和一连几天的只是背景：不算在上课，也不挡住更要紧的事。
        self.lesson = [r for r in self.active if r['timed'] and r['until']-r['at'] <= 43200]
        ahead = [r for r in self.events if r['at'] > now]
        self.next_event = next((r for r in ahead if r['timed']), None)
        self.near = bool(self.next_event and self.next_event['at'] - now <= 3600)
        self.focus = bool(self.tasks and london(self.tasks[0]["at"]).date() == london(now).date())
        today = [r for r in self.active if not r['timed'] and r['until']-r['at'] <= 90000]
        self.main = (self.lesson or ([self.next_event] if self.near else []) or today or
                     sorted(ahead[:1]+self.tasks[:1], key=lambda r:r['at']) or self.active or self.other or [None])[0]

    def when(self, r, now):
        if r["at"] is None:
            return "未定日期"
        at = london(r['at'])
        days = (at.date() - london(now).date()).days
        label = {0:"今天",1:"明天",2:"后天"}.get(days, f"{at.month}月{at.day}日")
        if r['timed']:
            label += at.strftime(" %H:%M")
            if r.get('end'):
                label += london(r['until']).strftime("–%H:%M")
        return label

    def headline(self, now, private=False):
        if self.error and not self.items:
            return 'Notion', '尚未读取日程'
        if not self.updated:
            return "Notion", "尚未导入日程"
        r = self.main
        if not r:
            return "Notion", "快照内暂无后续安排"
        if r in self.active:
            if r['timed'] and r['until']-r['at'] <= 43200:
                hint = "进行中 · " + (london(r["until"]).strftime("%H:%M 结束") if r.get('end') else london(r['at']).strftime("%H:%M 开始"))
            elif r['until']-r['at'] <= 90000:
                hint = "今天 · " + r['kind']
            else:
                last = london(r['until']-1)
                hint = f"进行中 · 到{last.month}月{last.day}日"
        elif r is self.next_event and self.near:
            hint = f"{math.ceil((r['at']-now)/60)} 分钟后 · {r['kind']}"
        else:
            hint = ("待核对" if r in self.other and r['at'] else r['kind']) + " · " + self.when(r, now)
        title = r["title"]
        return hint, ("已隐藏标题" if private else title)

    def cue(self, now, weather):
        r = weather.current(now)
        if self.lesson:
            return 'class'
        if self.near:
            return 'soon'
        if self.focus:
            return 'study'
        if r and (condition(r["code"])[0] in ('rain','snow','storm') or r['temp'] < 8):
            return 'cold'
        if r and r['temp'] > 24:
            return 'warm'
        return 'night' if london(now).hour >= 21 or london(now).hour < 6 else 'day'
