"""OS 상태 기록 — 셋업이 키트 밖을 바꾸지 않았는지 보는 감사(표준 라이브러리만).

    python osstate.py save <json>          지금 상태를 적는다(설치 전)
    python osstate.py compare <json>       적은 상태와 지금을 비교한다(설치 뒤) — 같으면 종료 코드 0

본다: Windows 레지스트리 HKCU\\Software\\Python(하위 전부) · 사용자 PATH, 그리고 Python · uv · pip · Playwright ·
npm이 기본으로 쓰는 사용자 폴더(있나 · 맨 위 항목과 그 수정 시각 · 두 단계 안의 가장 늦은 수정 시각 · 개수).
참여자가 원래 쓰던 것은 그대로 두고, 셋업이 새로 더하거나 바꾼 것이 없는지만 본다.

Claude Code는 켜질 때 스스로 업데이트한다(npm 전역 설치 · ~/.local/bin/claude). 그 흔적은 셋업이 바꾼 것이 아니므로
따로 가려 「Claude Code 자기 업데이트」로 돌려준다 — npm 로그(_logs)의 명령이 모두 claude-code 업데이트일 때만.
"""
import json
import os
import re
import sys
from pathlib import Path

WINDOWS = os.name == "nt"
MAC = sys.platform == "darwin"
CLAUDE_NAMES = {"claude", "claude.exe", "claude.cmd", "claude.ps1", "claude.old"}
NPM_CACHE_PARTS = {"_logs", "_cacache", "_update-notifier-last-checked"}
CLAUDE_NPM = re.compile(r"title npm (?:view @anthropic-ai/claude-code\b|install @anthropic-ai/claude-code\b|config get prefix\b|"
                        r"ls -g @anthropic-ai/claude-code\b|uninstall @anthropic-ai/claude-code\b)")


def _home_dirs():
    home = Path.home()
    if WINDOWS:
        appdata = Path(os.environ.get("APPDATA", home / "AppData" / "Roaming"))
        local = Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local"))
        return home, appdata, local
    return home, None, None


def npm_cache_dir():
    home, _appdata, local = _home_dirs()
    return (local / "npm-cache") if WINDOWS else (home / ".npm")


def _watch_dirs():
    home, appdata, local = _home_dirs()
    if WINDOWS:
        return [
            appdata / "uv", local / "uv", home / ".local" / "bin", home / ".local" / "share" / "uv",
            local / "ms-playwright", local / "pip" / "cache", local / "npm-cache", appdata / "npm",
            appdata / "Python", home / ".cache" / "uv",
        ]
    dirs = [
        home / ".local" / "bin", home / ".local" / "share" / "uv", home / ".cache" / "uv", home / ".config" / "uv",
        home / ".cache" / "ms-playwright", home / ".cache" / "pip", home / ".npm", home / ".local" / "lib",
    ]
    if MAC:
        dirs += [home / "Library" / "Caches" / "ms-playwright", home / "Library" / "Caches" / "pip",
                 home / "Library" / "Application Support" / "uv"]
    return dirs


def _watch_files():
    if WINDOWS:
        return []
    home = Path.home()
    return [home / n for n in (".bashrc", ".bash_profile", ".profile", ".zshrc", ".zprofile", ".zshenv", ".config/fish/config.fish")]


def _mtime(path):
    try:
        # Windows의 폴더 목록(scandir) 시각은 늦게 갱신된다 — 파일의 실제 시각을 읽는다
        return round(os.stat(path, follow_symlinks=False).st_mtime, 3)
    except OSError:
        return None


def _dir_state(d, depth=2, limit=20000):
    if not d.is_dir():
        return {"exists": False}
    entries, newest, count = {}, 0.0, 0
    try:
        for p in d.iterdir():
            entries[p.name] = _mtime(p)
    except OSError:
        pass
    stack = [(d, 0)]
    while stack and count < limit:
        cur, lvl = stack.pop()
        try:
            with os.scandir(cur) as it:
                for e in it:
                    count += 1
                    m = _mtime(e.path)
                    if m is None:
                        continue
                    newest = max(newest, m)
                    if lvl + 1 < depth and e.is_dir(follow_symlinks=False):
                        stack.append((Path(e.path), lvl + 1))
        except OSError:
            continue
    newest = max(newest, _mtime(d) or 0.0)
    return {"exists": True, "names": sorted(entries), "entries": entries, "newest": round(newest, 3), "count": count}


def _reg_tree(root, path):
    import winreg

    out = {}
    try:
        key = winreg.OpenKey(root, path)
    except OSError:
        return None
    with key:
        i = 0
        while True:
            try:
                name, value, _ = winreg.EnumValue(key, i)
            except OSError:
                break
            out["=" + name] = str(value)
            i += 1
        i = 0
        while True:
            try:
                sub = winreg.EnumKey(key, i)
            except OSError:
                break
            out[sub] = _reg_tree(root, path + "\\" + sub)
            i += 1
    return out


def _npm_logs():
    d = npm_cache_dir() / "_logs"
    try:
        return sorted(p.name for p in d.iterdir())
    except OSError:
        return []


def snapshot():
    st = {}
    if WINDOWS:
        import winreg

        st["HKCU\\Software\\Python"] = _reg_tree(winreg.HKEY_CURRENT_USER, r"Software\Python")
        env = _reg_tree(winreg.HKEY_CURRENT_USER, "Environment") or {}
        st["HKCU\\Environment"] = {k: v for k, v in env.items() if k.startswith("=")}
    for d in _watch_dirs():
        st["dir:" + str(d)] = _dir_state(d)
    for f in _watch_files():
        try:
            s = f.stat()
            st["file:" + str(f)] = {"size": s.st_size, "mtime": round(s.st_mtime, 3)}
        except OSError:
            st["file:" + str(f)] = None
    st["npm_logs"] = _npm_logs()
    return st


def _flat(prefix, value, out):
    if isinstance(value, dict):
        if not value:
            out[prefix] = "{}"
        for k, v in value.items():
            _flat(prefix + "\\" + k, v, out)
    else:
        out[prefix] = json.dumps(value, ensure_ascii=False)
    return out


def _claude_updated(before, after):
    """설치 사이에 생긴 npm 로그가 모두 Claude Code 자기 업데이트 명령인가(있으면 True)."""
    new = sorted(set(after.get("npm_logs", [])) - set(before.get("npm_logs", [])))
    if not new:
        return False
    for name in new:
        try:
            text = (npm_cache_dir() / "_logs" / name).read_text(encoding="utf-8", errors="replace")[:4000]
        except OSError:
            return False
        if not CLAUDE_NPM.search(text):
            return False
    return True


def _changed_names(a, b):
    ea, eb = (a or {}).get("entries") or {}, (b or {}).get("entries") or {}
    return sorted(n for n in set(ea) | set(eb) if ea.get(n) != eb.get(n))


def diff(before, after, split=False):
    """바뀐 곳 목록(사람이 읽는 한 줄씩). 비었으면 같다. split=True면 (셋업 쪽 변경, Claude Code 자기 업데이트) 둘로 나눈다."""
    changes, by_claude = [], []
    claude_npm = _claude_updated(before, after)
    for key in sorted(set(before) | set(after)):
        if key == "npm_logs":
            continue
        a, b = before.get(key), after.get(key)
        if a == b:
            continue
        if key.startswith("dir:"):
            path = key[4:]
            if not (a or {}).get("exists") and (b or {}).get("exists"):
                changes.append(f"새 폴더 {path}")
                continue
            if (a or {}).get("exists") and not (b or {}).get("exists"):
                changes.append(f"사라진 폴더 {path}")
                continue
            names = _changed_names(a, b)
            p = Path(path)
            is_npm_cache = p == npm_cache_dir()
            is_bin = p.name == "bin" and p.parent.name == ".local"
            is_npm_global = WINDOWS and p.name == "npm" and p.parent.name.lower() == "roaming"
            if names and is_bin and set(names) <= CLAUDE_NAMES:
                by_claude.append(f"{path}의 {', '.join(names)}")
                continue
            if claude_npm and ((is_npm_cache and set(names) <= NPM_CACHE_PARTS)
                               or (is_npm_global and set(names) <= CLAUDE_NAMES | {"node_modules"})):
                by_claude.append(f"{path}의 {', '.join(names) or '안'}")
                continue
            added = sorted(set(b.get("names", [])) - set(a.get("names", [])))
            removed = sorted(set(a.get("names", [])) - set(b.get("names", [])))
            if added:
                changes.append(f"{path}에 새 항목 {', '.join(added[:5])}")
            if removed:
                changes.append(f"{path}에서 사라진 항목 {', '.join(removed[:5])}")
            if not added and not removed:
                changes.append(f"{path} 안이 바뀌었다({', '.join(names[:5]) or '수정 시각 · 개수'})")
        elif key.startswith("file:"):
            changes.append(f"파일이 바뀌었다 {key[5:]}")
        else:
            fa, fb = _flat(key, a or {}, {}), _flat(key, b or {}, {})
            for k in sorted(set(fa) | set(fb)):
                if fa.get(k) != fb.get(k):
                    what = "새 값" if k not in fa else ("사라진 값" if k not in fb else "바뀐 값")
                    changes.append(f"레지스트리 {what} {k}")
    return (changes, by_claude) if split else changes + by_claude


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except AttributeError:
        pass
    if len(sys.argv) != 3 or sys.argv[1] not in ("save", "compare"):
        print(__doc__)
        return 2
    path = Path(sys.argv[2])
    if sys.argv[1] == "save":
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(snapshot(), ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"기록: {path}")
        return 0
    changes, by_claude = diff(json.loads(path.read_text(encoding="utf-8")), snapshot(), split=True)
    for c in changes:
        print("바뀜:", c)
    for c in by_claude:
        print("Claude Code 자기 업데이트:", c)
    print("OS 무변경 — 설치 전과 같다" if not changes else f"OS 변경 {len(changes)}곳")
    return 0 if not changes else 1


if __name__ == "__main__":
    sys.exit(main())
