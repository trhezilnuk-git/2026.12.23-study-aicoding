#!/usr/bin/env python3
"""실습 환경 점검 — setup.md가 부른다. 표준 라이브러리만 쓴다(Python 3.8 이상이면 돈다).

    python check_setup.py --before         설치 전: 경로 길이 · 동기화 폴더 · Python 3.12 이상 · git · 디스크 · 인터넷
    python check_setup.py                  설치 뒤: 두 실습 환경(module · modernize — modernize는 modernize/setup/check_setup.py를 불러 함께 센다)
    python check_setup.py --app module     하나만(module 또는 modernize)

줄마다 [통과] · [실패] · [주의] 중 하나이고, [실패] 줄의 「→」 뒤가 고치는 법이다. 실패가 0이면 종료 코드 0.
Windows는 python 대신 py, macOS · Linux는 python3으로 실행해도 된다.
"""

import argparse
import json
import os
import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WINDOWS = os.name == "nt"
OS_NAME = "Windows" if WINDOWS else ("macOS" if sys.platform == "darwin" else "Linux")
MIN_PY = (3, 12)
# Windows에서 긴 경로(LongPathsEnabled)가 꺼져 있으면 경로가 259자를 넘는 파일을 만들지 못한다(실측, 2026-12-01).
# 가장 긴 파일: 현대화 실습 셋업 뒤 가상환경 안 Wagtail 파일(키트 폴더 기준 175자 — modernize/setup/check_setup.py의 LONGEST_UNDER_KIT)
LONGEST_UNDER_ROOT = len("\\modernize\\") + 175
KIT = ROOT / "modernize"
MAX_PATH = 259
SYNC_WORDS = ("OneDrive", "iCloud", "Mobile Documents", "Dropbox", "Google Drive", "GoogleDrive", "Box Sync")
SETTINGS_KEYS = {"language": "korean", "model": "opusplan", "plansDirectory": ".claude/plans", "showClearContextOnPlanAccept": True}

APPS = {
    "module": {
        "dir": ROOT / "module" / "app", "show": "module/app", "tag": "start", "hash": "c9df21e765bd", "port": 8001,
        "url": "/products/?category=cake",
        "hash_code": "from catalog.seeding import data_fingerprint; print(data_fingerprint()['sha256'][:12])",
        "install": "setup.md 2단계(module)",
        "reseed": "manage.py seed --size large",
    },
}

results = []


def add(state, text, fix=None):
    results.append((state, text, fix))
    line = f"[{state}] {text}"
    if fix and state != "통과":
        line += f" → {fix}"
    print(line, flush=True)


def run(cmd, cwd=None, timeout=300):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1"))
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return -1, str(exc)


def venv_python(app_dir):
    return app_dir / ".venv" / ("Scripts/python.exe" if WINDOWS else "bin/python")


def py_cmd(app_dir):
    """사람에게 보여 줄 가상환경 Python 명령(이 OS 표기)."""
    return r".\.venv\Scripts\python.exe" if WINDOWS else ".venv/bin/python"


def long_paths_enabled():
    if not WINDOWS:
        return True
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\FileSystem") as key:
            return winreg.QueryValueEx(key, "LongPathsEnabled")[0] == 1
    except OSError:
        return False


def version_of(cmd):
    code, out = run(cmd + ["-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])"], timeout=30)
    if code != 0:
        return None
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", out)
    return tuple(int(x) for x in m.groups()) if m else None


def find_python():
    candidates = [["py", "-3.13"], ["py", "-3.12"], ["python"]] if WINDOWS else [["python3.13"], ["python3.12"], ["python3"]]
    for cmd in candidates:
        if shutil.which(cmd[0]) is None:
            continue
        v = version_of(cmd)
        if v and v[:2] >= MIN_PY:
            return cmd, v
    return None, None


def port_free(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def before():
    root = str(ROOT)
    add("통과", f"실습 폴더 {OS_NAME} · 경로 {len(root)}자")
    if WINDOWS and not long_paths_enabled():
        need = len(root) + LONGEST_UNDER_ROOT
        if need > MAX_PATH:
            add("실패", f"경로가 길다 — 가장 긴 설치 파일이 {need}자(Windows 긴 경로 꺼짐, 한도 {MAX_PATH}자)",
                f"실습 폴더를 짧은 경로(예: %USERPROFILE%\\lab)로 옮긴다(실습 폴더 경로 {MAX_PATH - LONGEST_UNDER_ROOT}자 이하)")
        else:
            add("통과", f"경로 길이 — 가장 긴 설치 파일 {need}자(한도 {MAX_PATH}자)")
    else:
        add("통과", "경로 길이 — 긴 경로 사용 가능" + (" (LongPathsEnabled=1)" if WINDOWS else ""))
    deep = KIT / "bakerydemo" / "bakerydemo" / "static" / "fonts"
    if not (KIT / "README.md").exists() or not deep.exists() or not any(deep.iterdir()):  # r12: 교안은 실습 묶음에 없다
        add("실패", "압축이 덜 풀렸다 — modernize의 파일(안내 · 글꼴)이 없다", "사람에게 묻고 짧은 경로(예: %USERPROFILE%\\lab)에 lab.zip을 다시 푼다")
    hits = [w for w in SYNC_WORDS if w.lower() in root.lower()]
    if hits:
        add("주의", f"동기화 폴더({hits[0]}) 안이다 — 가상환경 · DB 파일이 동기화로 잠길 수 있다",
            "동기화 밖(예: %USERPROFILE%\\lab · ~/lab)으로 옮기기를 권한다")
    cmd, v = find_python()
    if cmd:
        add("통과", f"Python {'.'.join(map(str, v))} — {' '.join(cmd)}")
        if not WINDOWS:
            code, _ = run(cmd + ["-c", "import ensurepip, venv"], timeout=30)
            if code != 0:
                add("실패", "Python의 venv 모듈이 없다",
                    f"사람에게 묻고 설치한다(Ubuntu: sudo apt install python{v[0]}.{v[1]}-venv)")
    else:
        add("실패", "Python 3.12 이상이 없다", "사람에게 묻고 Python 3.12 이상을 설치한다(python.org 또는 OS 패키지)")
    code, out = run(["git", "--version"], timeout=30)
    add("통과", out.strip()) if code == 0 else add("실패", "git이 없다", "사람에게 묻고 git을 설치한다")
    free = shutil.disk_usage(root).free / 1024 ** 3
    if free < 5:
        add("주의", f"디스크 여유 {free:.1f}GB", "5GB 이상 비운다(module 약 0.2GB · 현대화 실습 셋업 뒤 약 3GB — 현대화 실습 점검은 5GB 미만이면 실패로 본다)")
    import urllib.request

    for attempt in (1, 2):  # 첫 연결이 늦는 일이 있어(실측: 한 번 실패 뒤 pip는 바로 됨) 두 번 시도한다
        try:
            urllib.request.urlopen("https://pypi.org/simple/wagtail/", timeout=10).close()
            add("통과", "인터넷 — pypi.org에 연결된다")
            break
        except Exception:  # noqa: BLE001 - 어떤 이유든 닿지 않으면 주의만
            if attempt == 2:
                add("주의", "인터넷 — pypi.org에 연결되지 않는다",
                    "module은 module/wheels 폴더의 설치 파일로 설치한다(--no-index --find-links ../wheels). 현대화 실습(modernize)은 인터넷이 필요하다 — 프록시가 필요한지 사람에게 묻고, 망이 막혔으면(Windows x64) 오프라인 묶음 modernize-offline-win-x64.zip을 이 실습 폴더에 풀지 사람에게 묻는다")
    claude_line()


def claude_line():
    exe = shutil.which("claude")
    if not exe:
        add("주의", "claude가 PATH에 없다", "claude --version이 되는 터미널(예: Claude Code를 설치할 때 쓴 PowerShell)에서 실습 폴더를 연다")
        return
    code, out = run([exe, "--version"], timeout=60)
    add("통과", f"Claude Code {out.strip().split()[0] if code == 0 and out.strip() else '?'}")


def requirement_pins(app_dir):
    pins = {}
    for line in (app_dir / "requirements.txt").read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        m = re.match(r"([A-Za-z0-9_.\-]+)\s*==\s*([^\s;]+)", line)
        if m:
            pins[re.sub(r"[-_.]+", "-", m.group(1)).lower()] = m.group(2)
    return pins


PKG_CODE = (
    "import json, re, importlib.metadata as md\n"
    "print(json.dumps({re.sub(r'[-_.]+', '-', d.metadata['Name']).lower(): d.version for d in md.distributions()}))"
)


def check_app(key):
    a = APPS[key]
    d, show = a["dir"], a["show"]
    if not d.exists():
        add("실패", f"{key} · 폴더 {show}가 없다", "lab.zip을 다시 푼다")
        return
    py = venv_python(d)
    if not py.exists():
        add("실패", f"{key} · 가상환경 없음({show}/.venv)", a["install"])
        return
    v = version_of([str(py)])
    if not v or v[:2] < MIN_PY:
        add("실패", f"{key} · 가상환경 Python {'.'.join(map(str, v)) if v else '?'}", "Python 3.12 이상으로 .venv를 다시 만든다")
        return
    add("통과", f"{key} · Python {'.'.join(map(str, v))} ({show}/.venv)")
    code, out = run([str(py), "-c", PKG_CODE], cwd=d, timeout=120)
    try:
        installed = json.loads(out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        installed = {}
    pins = requirement_pins(d)
    wrong = [f"{n}=={want}(설치 {installed.get(n, '없음')})" for n, want in pins.items() if installed.get(n) != want]
    if wrong:
        add("실패", f"{key} · 패키지 {len(wrong)}개가 requirements.txt와 다르다: {wrong[0]}",
            f"{show}에서 {py_cmd(d)} -m pip install -r requirements.txt")
        return
    add("통과", f"{key} · 패키지 {len(pins)}개 = requirements.txt")
    for src, dst in a.get("copies", []):
        if not (d / dst).exists():
            add("실패", f"{key} · {dst}가 없다", f"{src}를 {dst}로 복사한다")
            return
    code, out = run([str(py), "manage.py", "check"], cwd=d, timeout=300)
    if code != 0:
        add("실패", f"{key} · manage.py check 실패: {out.strip().splitlines()[-1][:120] if out.strip() else ''}",
            f"출력을 보고 {a['install']}를 다시 확인한다")
        return
    add("통과", f"{key} · manage.py check")
    code, out = run([str(py), "manage.py", "shell", "-c", a["hash_code"]], cwd=d, timeout=300)
    got = out.strip().splitlines()[-1] if out.strip() else ""
    if got != a["hash"]:
        add("실패", f"{key} · 데이터 해시 {got[:40] or '없음'}(기대 {a['hash']})", f"서버를 끄고 {py_cmd(d)} {a['reseed']}")
        return
    add("통과", f"{key} · 데이터 해시 {got}")
    screen = ("from django.test.utils import setup_test_environment; setup_test_environment(); "
              f"from django.test import Client; print(Client().get('{a['url']}').status_code)")
    code, out = run([str(py), "manage.py", "shell", "-c", screen], cwd=d, timeout=300)
    status = out.strip().splitlines()[-1] if out.strip() else "?"
    if status != "200":
        add("실패", f"{key} · 화면 {a['url']} 응답 {status[:60]}", "출력 끝부분을 보고 설치(패키지 · 파일 복사 · seed)를 다시 확인한다. 앱 코드는 고치지 않는다. 안 되면 멈추고 보고한다")
    else:
        add("통과", f"{key} · 화면 {a['url']} 200")
    longest = max((len(os.path.join(dp, f)) for dp, _, fs in os.walk(d) for f in fs), default=0)
    if WINDOWS and longest > MAX_PATH and not long_paths_enabled():
        add("실패", f"{key} · 가장 긴 파일 경로 {longest}자(한도 {MAX_PATH}자)", "사람에게 묻고 실습 폴더를 짧은 경로(예: %USERPROFILE%\\lab)로 옮긴다(VS Code · Claude를 닫고 옮긴다)")
    git_lines(key, d, show)
    claude_settings(key, d, show)
    if not port_free(a["port"]):
        add("주의", f"{key} · 포트 {a['port']} 사용 중", f"사람에게 알린다: 수업 전에 포트 {a['port']}을 쓰는 프로그램을 끈다(찾기: Windows netstat -ano | findstr :{a['port']}, macOS · Linux lsof -i :{a['port']}). 앞서 켠 실습 서버면 그 서버 창에서 Ctrl+C")


def git_lines(key, d, show):
    code, out = run(["git", "tag", "--list", APPS[key]["tag"]], cwd=d, timeout=60)
    if out.strip() != APPS[key]["tag"]:
        add("실패", f"{key} · git 태그 {APPS[key]['tag']}가 없다", "lab.zip을 다시 푼다")
        return
    code, out = run(["git", "status", "--porcelain"], cwd=d, timeout=120)
    changed = [ln for ln in out.splitlines() if ln.strip()]
    if code != 0 or changed:
        add("실패", f"{key} · git status에 바뀐 파일 {len(changed)}개: {changed[0][3:] if changed else out.strip()[:80]}",
            "바뀐 파일 목록을 사람에게 보여 주고 되돌릴지 묻는다(설치는 저장소의 파일을 바꾸면 안 된다)")
    else:
        add("통과", f"{key} · git 태그 {APPS[key]['tag']} · 바뀐 파일 없음")
    name = run(["git", "config", "user.name"], cwd=d, timeout=30)[1].strip()
    mail = run(["git", "config", "user.email"], cwd=d, timeout=30)[1].strip()
    if not name or not mail:
        add("실패", f"{key} · git 사용자(이름 · 메일)가 없다", f"{show}에서 명령 둘을 차례로: 1) git config user.name 참여자 2) git config user.email participant@example.invalid")
    else:
        add("통과", f"{key} · git 사용자 설정 있음")
    if WINDOWS:
        longpaths = run(["git", "config", "core.longpaths"], cwd=d, timeout=30)[1].strip().lower()
        if longpaths != "true":
            add("실패", f"{key} · git core.longpaths가 꺼져 있다", f"{show}에서 git config core.longpaths true")
        else:
            add("통과", f"{key} · git core.longpaths true")


def claude_settings(key, d, show):
    path = d / ".claude" / "settings.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        add("실패", f"{key} · {show}/.claude/settings.json을 읽지 못한다", "lab.zip을 다시 푼다")
        return
    missing = [k for k, v in SETTINGS_KEYS.items() if data.get(k) != v]
    if missing:
        add("실패", f"{key} · settings.json에 {', '.join(missing)}가 없다", "lab.zip을 다시 푼다")
    elif not (d / ".claude" / "plans").is_dir():
        add("실패", f"{key} · .claude/plans 폴더가 없다(plansDirectory)", f"{show}/.claude/plans 폴더를 만든다")
    else:
        add("통과", f"{key} · Claude Code 설정(언어 · 모델 · 계획 폴더)")


KIT_LINE = re.compile(r"^\[(통과|실패|주의)\] (.*?)(?: → (.*))?$")


def check_kit():
    """현대화 실습: modernize/setup/check_setup.py(키트 점검 — 원본 앱 · 작업본 DB · 원본 앱 서버 · OS 무변경 …)를 불러 줄마다 함께 센다."""
    script = KIT / "setup" / "check_setup.py"
    if not script.exists():
        add("실패", "modernize · modernize/setup/check_setup.py가 없다", "lab.zip을 다시 푼다")
        return
    code, out = run([sys.executable, str(script)], cwd=KIT, timeout=1800)
    seen = 0
    for line in out.splitlines():
        m = KIT_LINE.match(line.strip())
        if m:
            seen += 1
            add(m.group(1), "modernize · " + m.group(2), m.group(3))
        elif line.strip() and not line.startswith("결과:"):
            print("  " + line, flush=True)
    if not seen:
        add("실패", f"modernize · 키트 점검이 돌지 않았다(종료 코드 {code}): {out.strip()[-160:]}",
            "modernize 폴더에서 <python> setup/check_setup.py를 실행해 출력을 본다")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    p = argparse.ArgumentParser(description="실습 환경 점검")
    p.add_argument("--before", action="store_true", help="설치 전 점검")
    p.add_argument("--app", choices=["module", "modernize"], help="하나만 점검")
    a = p.parse_args()
    if a.before:
        before()
    else:
        if a.app in (None, "module"):
            check_app("module")
        if a.app in (None, "modernize"):
            check_kit()  # 키트 점검에 Claude Code 줄이 있다(버전 하한까지 본다)
        else:
            claude_line()
    counts = {s: sum(1 for r in results if r[0] == s) for s in ("통과", "실패", "주의")}
    print(f"결과: 통과 {counts['통과']} · 실패 {counts['실패']} · 주의 {counts['주의']}")
    return 0 if counts["실패"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
