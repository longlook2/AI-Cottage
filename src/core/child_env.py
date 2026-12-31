"""Construct explicit environments for each type of helper without copying tokens."""
import os

_BASE = set("SYSTEMROOT WINDIR SYSTEMDRIVE TEMP TMP".split())
_USER = set("USERPROFILE HOME HOMEDRIVE HOMEPATH LOCALAPPDATA APPDATA PROGRAMDATA".split())
_TOOLS = set("PATH PATHEXT PROGRAMFILES PROGRAMFILES(X86) PROGRAMW6432 COMSPEC".split())
_EXTRA = {
    "cli": _USER | _TOOLS | {"LANG", "LC_ALL", "USERNAME", "NUMBER_OF_PROCESSORS"},
    "system": {"PSMODULEPATH", "USERPROFILE", "LOCALAPPDATA", "PROGRAMFILES"},
    "approval": {"USERPROFILE", "LOCALAPPDATA"},
    "pdf": _USER,
    "model": _USER | {"PATH", "CUDA_PATH", "CUDA_VISIBLE_DEVICES", "NUMBER_OF_PROCESSORS"},
    "launcher": _USER | _TOOLS | {"PSMODULEPATH", "USERNAME", "LANG", "LC_ALL",
                                 "CUDA_PATH", "CUDA_VISIBLE_DEVICES", "NUMBER_OF_PROCESSORS",
                                 "CODEX_HOME", "CLAUDE_CONFIG_DIR"},
}


def child_environment(role):
    if role not in _EXTRA:
        raise ValueError("unknown helper")
    allow = _BASE | _EXTRA[role]
    # Query only known names. Avoid enumerating unrelated credentials.
    return {name: os.environ[name] for name in allow if name in os.environ}
