"""公开版：版本、存档放哪、城市和隐私选项。没有明确同意的，一律当作不同意。"""
from collections import namedtuple
import importlib
import os
from pathlib import Path


class Later:
    """很少用到的标准库模块，第一次用到时才加载，省内存。用起来和 import 进来的一样。"""

    def __init__(self, name):
        self.__dict__["name"] = name

    def __getattr__(self, key):
        return getattr(importlib.import_module(self.name), key)


shutil = Later("shutil")  # 搬旧存档时才用

try:
    from _sha2 import sha256  # Python 自带的那份。hashlib 会带进整个 OpenSSL
except ImportError:
    from hashlib import sha256

VERSION = "0.5.4-beta"
ROOT = Path(__file__).resolve().parents[2]


def asked(settings):
    """第一次打开时要选的那几项，选过没有。"""
    return isinstance(settings, dict) and bool(settings.get("setup_complete")) and "monitor" in settings


def places(root=ROOT):
    """（存档，备份）。安装版和源码共用用户目录，换版本也不丢；便携版有 portable.txt，存在程序旁边。"""
    if (root / "portable.txt").is_file():
        return root, root.parent / "AI Cottage 备份" / "自动"
    home = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local") / "AI-Cottage"
    return home / "profile", home / "backups"


PROFILE, BACKUPS = places()
City = namedtuple("City", "label zone lat lon hours summer land")  # 标准时差、夏令时规则、国家或地区
CITIES = {name: City(*row) for name, row in {
    "伦敦": ("LONDON", "Europe/London", 51.51, -0.13, 0, "eu", "GB"),
    "曼彻斯特": ("MANCHESTER", "Europe/London", 53.48, -2.24, 0, "eu", "GB"),
    "巴黎": ("PARIS", "Europe/Paris", 48.86, 2.35, 1, "eu", "FR"),
    "柏林": ("BERLIN", "Europe/Berlin", 52.52, 13.40, 1, "eu", "DE"),
    "马德里": ("MADRID", "Europe/Madrid", 40.42, -3.70, 1, "eu", "ES"),
    "北京": ("BEIJING", "Asia/Shanghai", 39.90, 116.41, 8, "", "CN"),
    "上海": ("SHANGHAI", "Asia/Shanghai", 31.23, 121.47, 8, "", "CN"),
    "广州": ("GUANGZHOU", "Asia/Shanghai", 23.13, 113.26, 8, "", "CN"),
    "香港": ("HONG KONG", "Asia/Hong_Kong", 22.32, 114.17, 8, "", "HK"),
    "台北": ("TAIPEI", "Asia/Taipei", 25.03, 121.57, 8, "", "TW"),
    "新加坡": ("SINGAPORE", "Asia/Singapore", 1.35, 103.82, 8, "", "SG"),
    "东京": ("TOKYO", "Asia/Tokyo", 35.68, 139.69, 9, "", "JP"),
    "首尔": ("SEOUL", "Asia/Seoul", 37.57, 126.98, 9, "", "KR"),
    "悉尼": ("SYDNEY", "Australia/Sydney", -33.87, 151.21, 10, "au", "AU"),
    "纽约": ("NEW YORK", "America/New_York", 40.71, -74.01, -5, "us", "US"),
    "多伦多": ("TORONTO", "America/Toronto", 43.65, -79.38, -5, "us", "CA"),
    "旧金山": ("SAN FRANCISCO", "America/Los_Angeles", 37.77, -122.42, -8, "us", "US"),
    "我的城市": ("MY CITY", "", None, None, None, "", ""),  # 不在上面的：时间跟着电脑走，没有天气
}.items()}
DEFAULT, HERE = "伦敦", "我的城市"
RENAMED = {"金丝雀码头": "伦敦"}  # 0.3.5 以前的存档里写的是旧名字
# Windows 时区 -> 住在这个时区最可能是哪里。同一个时区有几座城市时，再看系统里设的国家或地区。
ZONES = {"GMT Standard Time": "伦敦", "Romance Standard Time": "巴黎", "W. Europe Standard Time": "柏林", "China Standard Time": "上海",
         "Taipei Standard Time": "台北", "Singapore Standard Time": "新加坡", "Tokyo Standard Time": "东京", "Korea Standard Time": "首尔",
         "AUS Eastern Standard Time": "悉尼", "Eastern Standard Time": "纽约", "Pacific Standard Time": "旧金山"}
NEAR = {("Romance Standard Time", "ES"): "马德里", ("China Standard Time", "HK"): "香港", ("Eastern Standard Time", "CA"): "多伦多"}


def this_pc():
    """这台电脑的时区和国家或地区设置。只读 Windows 设置，不定位，不联网。"""
    import ctypes
    import winreg
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\TimeZoneInformation") as key:
        zone = winreg.QueryValueEx(key, "TimeZoneKeyName")[0].split("\0")[0]
    land = ctypes.create_unicode_buffer(16)
    ctypes.WinDLL("kernel32").GetUserDefaultGeoName(land, 16)
    return zone, land.value


def guess_city():
    """第一次打开时先替人选好城市。猜不到就用电脑自己的时间。"""
    try:
        zone, land = this_pc()
    except (OSError, AttributeError):
        return HERE
    return NEAR.get((zone, land)) or ZONES.get(zone, HERE)


SPOKEN = {0x04: "zh", 0x07: "de", 0x0a: "es", 0x0c: "fr", 0x11: "ja", 0x12: "ko"}


def guess_language():
    """第一次打开时用 Windows 的显示语言。小屋没有的语言用英文。"""
    import ctypes
    try:
        return SPOKEN.get(ctypes.WinDLL("kernel32").GetUserDefaultUILanguage() & 0x3ff, "en")
    except (OSError, AttributeError):
        return "en"


def city_of(settings):
    """存档里选好的城市，旧名字换成新的。没选过或者认不出来是 None。"""
    city = settings.get("city")
    city = RENAMED.get(city, city) if isinstance(city, str) else None
    return city if city in CITIES else None


def preferences(settings):
    """Malformed values must never opt a user into an integration."""
    s = settings if isinstance(settings, dict) else {}
    opts = {k: s.get(k) is True for k in ("monitor", "weather", "approval")}
    cap = s.get("monthly_gbp")
    opts["city"] = city_of(s) or DEFAULT
    opts["monthly_gbp"] = cap if type(cap) is int and 1 <= cap <= 99 else 3
    return opts


def settings_entry():
    return "「更多 → 语言 / Language · Setup」"


# ---------- 旧版存档 ----------

MARKS = "settings.json", "social.json", "memories.json"  # 有其中一个，才算住过人的小屋
PRIVATE = "last.bin", "notion.bin", "muse.bin", "gemini.bin"


def lived_in(folder):
    return folder.is_dir() and any((folder / name).is_file() for name in MARKS)


def old_homes():
    """0.3.0 以前的公开版把存档放在哪。新的在前。"""
    base = PROFILE.parents[1]
    return base / "AI Cottage Data", ROOT, base / "AI-Cottage-0.1.0-beta"


def clone(source, target):
    """模型有好几 GB。能共用磁盘上的同一份就共用，不能才复制。"""
    try:
        os.link(source, target)
    except OSError:
        shutil.copy2(source, target)


def bring_saves(profile=None, homes=None):
    """新存档还空着时，从旧版复制一份过来。旧的一个字不动。半路失败就当没搬过，下次再试。"""
    profile = Path(profile or PROFILE)
    if lived_in(profile) or homes is None and profile == ROOT:  # 便携版的存档就在程序旁边，不用搬
        return None
    source = next((p for p in (old_homes() if homes is None else homes) if Path(p) != profile and lived_in(Path(p))), None)
    if source is None:
        return None
    from src.core import keep
    source, fresh = Path(source), profile.with_name(profile.name + ".new")
    shutil.rmtree(fresh, ignore_errors=True)
    fresh.mkdir(parents=True)
    saves = keep.collect(source)
    for name in ("history.json", "limits.json", *("team_private/" + n for n in PRIVATE)):
        path = source / name
        if keep.safe_path(source, path) and path.is_file():
            saves[name] = path.read_bytes()
    for name, body in saves.items():
        (fresh / name).parent.mkdir(parents=True, exist_ok=True)
        (fresh / name).write_bytes(body)
    if keep.safe_path(source, source / "engine") and (source / "engine").is_dir():
        shutil.copytree(source / "engine", fresh / "engine", copy_function=clone)
    if profile.is_dir():
        for name in ("settings.json", *MARKS):
            if (profile / name).exists():
                raise OSError("新存档里已经有东西")
        for path in sorted(fresh.iterdir()):
            if not (profile / path.name).exists():
                os.replace(path, profile / path.name)
        shutil.rmtree(fresh, ignore_errors=True)
    else:
        os.replace(fresh, profile)
    return source
