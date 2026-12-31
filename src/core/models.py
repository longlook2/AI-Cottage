"""Explicit, offline-capable installation of pinned Qwen weights. Never execute downloads."""
import hashlib
from pathlib import Path
import shutil
import tempfile
import urllib.request

# Hugging Face LFS size, content SHA-256 and immutable revision.
SPECS = {
    "1.7B": ("Q8_0", 1834426016, "061b54daade076b5d3362dac252678d17da8c68f07560be70818cace6590cb1a",
             "90862c4b9d2787eaed51d12237eafdfe7c5f6077"),
    "4B": ("Q4_K_M", 2497280256, "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5",
           "bc640142c66e1fdd12af0bd68f40445458f3869b"),
}


def copy_verified(source, target, size, expected, cancel, progress=lambda n: None):
    if target.exists():
        raise FileExistsError(target.name)
    digest = hashlib.sha256()
    count = 0
    with tempfile.TemporaryDirectory(dir=target.parent, prefix="install-") as scratch:
        temp = Path(scratch, "weights.part")
        with temp.open("xb") as output:
            while True:
                if cancel.is_set():
                    raise InterruptedError()
                block = source.read(1024 * 1024)
                if not block:
                    break
                count += len(block)
                if count > size:
                    raise ValueError()
                output.write(block)
                digest.update(block)
                progress(count * 100 // size)
        if count != size or digest.hexdigest() != expected:
            raise ValueError()
        if cancel.is_set():
            raise InterruptedError()
        temp.rename(target)  # On Windows rename fails if another install won.


def install(folder, key, filename, cancel, progress):
    from src.core import hearth
    quant, size, sha, rev = SPECS[key]
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / hearth.FILES[key][0]
    if target.exists():
        raise FileExistsError(target.name)
    if shutil.disk_usage(folder).free < size + 16 * 1024**2:
        raise OSError("disk")
    repo = "Qwen3-" + key
    url = f"https://huggingface.co/Qwen/{repo}-GGUF/resolve/{rev}/{repo}-{quant}.gguf"
    with (open(filename, "rb") if filename else urllib.request.urlopen(url, timeout=30)) as src:
        copy_verified(src, target, size, sha, cancel, progress)


def probe(folder, lang="zh"):
    from src.core import hearth
    from src.i18n.translations import phrase
    say = lambda zh, en: zh if lang == "zh" else phrase(lang, en)
    reason, free = hearth.gpu_guard()
    power = hearth.power_guard()
    names = hearth.available(folder)
    choice = hearth.choose("智能", names, free) if not reason and not power else ""
    gpu = f"{free} MiB" if free else say(reason, "busy or low VRAM" if reason == "显卡正忙" else "unavailable")
    runtime = (folder / "cuda" / "llama-completion.exe").is_file()
    engine = say("已找到", "found") if runtime else say("未安装", "missing")
    status = choice or say("内置对白", "Built-in lines")
    if power:
        said = {"电池模式": "Battery", "全屏或演示中": "Full screen", "可用内存不足": "Low RAM"}.get(power)
        status += " · " + (say(power, said) if said else power)
    return f"GPU  {gpu}    /    llama.cpp  {engine}\n" + say("当前   ", "Now   ") + status
