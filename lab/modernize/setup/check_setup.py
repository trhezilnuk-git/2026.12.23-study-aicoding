#!/usr/bin/env python3
"""현대화 실습 키트 점검 — setup.md가 부른다. 표준 라이브러리만 쓴다(시스템 Python 3.8 이상이면 돈다).

    python setup/check_setup.py --before     설치 전: OS · 경로 · 동기화 폴더 · 디스크 · Python 3.12+ · git · Claude Code · 인터넷 — OS 상태 기록
    python setup/check_setup.py              설치 뒤: uv · 키트 Python · 원본 앱 · 데이터 · 원본 서버 · git · Claude Code · OS 무변경

줄마다 [통과] · [실패] · [주의] 중 하나이고, [실패] 줄의 「→」 뒤가 고치는 법이다. 마지막 줄 「결과: 통과 N · 실패 0 · 주의 M」.
"""
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
SETUP = Path(__file__).resolve().parent
KIT = SETUP.parent
TOOLS = KIT / ".tools"
REPO = KIT / "bakerydemo"
WINDOWS = os.name == "nt"
OS_NAME = "Windows" if WINDOWS else ("macOS" if sys.platform == "darwin" else "Linux")
CFG = json.loads((SETUP / "kit.json").read_text(encoding="utf-8"))
SYNC_WORDS = ("OneDrive", "iCloud", "Mobile Documents", "Dropbox", "Google Drive", "GoogleDrive", "Box Sync")
LONGEST_UNDER_KIT = 175  # 셋업 뒤 가장 긴 파일(가상환경 안 Wagtail 파일, 키트 루트 기준 — 실측 + 여유)
MAX_PATH = 259
APP_SETTINGS = "bakerydemo.settings.dev"  # 원본 설정 그대로(manage.py의 기본값과 같다)
sys.path.insert(0, str(SETUP))
import osstate  # noqa: E402

results = []


def add(state, text, fix=None):
    results.append((state, text, fix))
    line = f"[{state}] {text}"
    if fix and state != "통과":
        line += f" → {fix}"
    print(line, flush=True)


def run(cmd, cwd=None, timeout=300, env=None):
    try:
        r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout, env=env or dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1"))
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return -1, str(exc)


def bindir(v):
    return Path(v) / ("Scripts" if WINDOWS else "bin")


def vpy(v):
    return bindir(v) / ("python.exe" if WINDOWS else "python")


def app_env():
    return dict(os.environ, DJANGO_SETTINGS_MODULE=APP_SETTINGS, PYTHONUTF8="1", PYTHONIOENCODING="utf-8",
                PYTHONDONTWRITEBYTECODE="1")


def long_paths_enabled():
    if not WINDOWS:
        return True
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\FileSystem") as key:
            return winreg.QueryValueEx(key, "LongPathsEnabled")[0] == 1
    except OSError:
        return False


def version_tuple(text):
    """「1.2.3」을 (1, 2, 3)으로. 못 찾으면 () — 비교하면 어떤 버전보다 작다."""
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", text or "")
    return tuple(int(x) for x in m.groups()) if m else ()


def vtext(v):
    return ".".join(map(str, v)) or "?"


def find_python():
    cands = [["py", "-3.13"], ["py", "-3.12"], ["python"], ["python3"]] if WINDOWS else [["python3.13"], ["python3.12"], ["python3"]]
    for cmd in [[sys.executable]] + cands:
        if shutil.which(cmd[0]) is None and not Path(cmd[0]).exists():
            continue
        code, out = run(cmd + ["-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])"], timeout=30)
        v = version_tuple(out)
        if code == 0 and v and v[:2] >= (3, 12):
            return cmd, v
    return None, None


def claude_line():
    exe = shutil.which("claude")
    if not exe:
        add("주의", "claude가 PATH에 없다", "claude --version이 되는 터미널(예: Claude Code를 설치할 때 쓴 PowerShell)에서 실습 폴더를 연다")
        return
    code, out = run([exe, "--version"], timeout=60)
    v = version_tuple(out)
    need = version_tuple(CFG["claude_min"])
    if v and v >= need:
        add("통과", f"Claude Code {vtext(v)} ({CFG['claude_min']} 이상)")
    else:
        add("실패", f"Claude Code {out.strip()[:40] or '?'} — 이 과정은 {CFG['claude_min']} 이상에서 확인했다",
            "claude update로 올린다(사람에게 묻는다)")


def internet(url, label):
    for _ in range(2):
        try:
            urllib.request.urlopen(url, timeout=10).close()
            return True
        except Exception:  # noqa: BLE001
            continue
    return False


def before():
    root = str(KIT)
    arch = platform.machine()
    add("통과", f"{OS_NAME} {platform.release()} · {arch} · 키트 폴더 {len(root)}자")
    if WINDOWS and arch.lower() in ("arm64", "aarch64"):
        add("주의", "Windows ARM64 — 키트는 x86_64 Python을 받아 에뮬레이션으로 돌린다(느릴 수 있다)")
    if WINDOWS and not long_paths_enabled():
        need = len(root) + LONGEST_UNDER_KIT
        if need > MAX_PATH:
            add("실패", f"경로가 길다 — 가장 긴 설치 파일이 {need}자(Windows 긴 경로 꺼짐, 한도 {MAX_PATH}자)",
                f"실습 폴더(lab — 키트 폴더 modernize가 든 폴더)를 짧은 경로(예: %USERPROFILE%\\lab)로 옮긴다(키트 폴더 {MAX_PATH - LONGEST_UNDER_KIT}자 이하)")
        else:
            add("통과", f"경로 길이 — 가장 긴 설치 파일 {need}자(한도 {MAX_PATH}자)")
    else:
        add("통과", "경로 길이 — 긴 경로 사용 가능" + (" (LongPathsEnabled=1)" if WINDOWS else ""))
    hits = [w for w in SYNC_WORDS if w.lower() in root.lower()]
    if hits:
        add("실패", f"동기화 폴더({hits[0]}) 안이다 — 셋업 뒤 가상환경 · DB가 동기화로 잠긴다",
            "실습 폴더(lab)를 동기화 밖(예: %USERPROFILE%\\lab · ~/lab)으로 옮긴다(사람에게 묻는다)")
    free = shutil.disk_usage(root).free / 1024 ** 3
    (add("통과", f"디스크 여유 {free:.0f}GB") if free >= 5 else add("실패", f"디스크 여유 {free:.1f}GB", "5GB 이상 비운다"))
    cmd, v = find_python()
    if cmd:
        add("통과", f"시스템 Python {vtext(v)} — {' '.join(cmd)}(셋업 명령을 돌린다. 원본 앱 가상환경은 키트 Python {CFG['python_legacy']}으로 만든다)")
        if not WINDOWS:
            code, _ = run(cmd + ["-c", "import ensurepip, venv"], timeout=30)
            if code != 0:
                add("실패", "Python의 venv 모듈이 없다", f"사람에게 묻고 설치한다(Ubuntu: sudo apt install python{v[0]}.{v[1]}-venv)")
    else:
        add("실패", "Python 3.12 이상이 없다", "사람에게 묻고 Python 3.12 이상을 설치한다(python.org 또는 OS 패키지). 설치 뒤 이 점검(--before)을 다시 한다")
    code, out = run(["git", "--version"], timeout=30)
    add("통과", out.strip()) if code == 0 else add("실패", "git이 없다", "사람에게 묻고 git을 설치한다")
    if WINDOWS:
        bash = shutil.which("bash")
        add("통과", "Git Bash 있음") if bash else add("주의", "Git Bash가 없다 — Claude Code는 PowerShell로 명령을 돌린다")
    claude_line()
    offline = (KIT / "offline").is_dir()
    if offline:
        add("통과", "오프라인 묶음 — 패키지는 offline/에서만 받는다(Python도 offline/에 있으면 그것을 쓴다)")
    for url, label in (("https://pypi.org/simple/uv/", "pypi.org(패키지)"),
                       ("https://github.com/astral-sh/python-build-standalone/releases", "github.com(Python 빌드 파일)")):
        if internet(url, label):
            add("통과", f"인터넷 — {label}에 연결된다")
        elif not offline:
            add("주의", f"인터넷 — {label}에 연결되지 않는다", "프록시가 필요한지 사람에게 묻는다. 망이 막혔으면(Windows x64) 사람에게 묻고, 오프라인 묶음 modernize-offline-win-x64.zip(강사가 lab.zip과 함께 나눠 주는 별도 zip)을 실습 폴더 lab(키트 폴더 modernize가 있는 폴더)에 푼다 — lab\\modernize\\offline\\이 생긴다")
    snap = TOOLS / "os-before.json"
    if snap.exists():
        add("통과", "설치 전 OS 상태 기록이 이미 있다(.tools/os-before.json — 처음 기록을 그대로 쓴다)")
    elif not cmd:  # Python을 사람이 설치하면 레지스트리 · 셸 설정 파일이 바뀐다 — 그 전에 적으면 마지막 점검이 그 설치를 「OS 변경」으로 잡는다
        add("주의", "설치 전 OS 상태를 아직 적지 않았다 — Python을 설치하면 레지스트리 · 셸 설정 파일이 바뀌므로, 설치한 뒤에 적는다",
            "사람이 Python 3.12 이상을 설치한 뒤 이 점검(--before)을 다시 한다")
    else:
        TOOLS.mkdir(parents=True, exist_ok=True)
        snap.write_text(json.dumps(osstate.snapshot(), ensure_ascii=False), encoding="utf-8")
        add("통과", "설치 전 OS 상태를 적었다(.tools/os-before.json — 마지막 점검이 비교한다)")


def lock_pins(path):
    pins = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        m = re.match(r"([A-Za-z0-9_.\-]+)==([^\s;]+)(\s*;\s*(.*))?", line)
        if not m:
            continue
        marker = m.group(4) or ""
        if "sys_platform == 'win32'" in marker and not WINDOWS:
            continue
        pins[re.sub(r"[-_.]+", "-", m.group(1)).lower()] = m.group(2)
    return pins


PKG_CODE = ("import json, re, importlib.metadata as md\n"
            "print(json.dumps({re.sub(r'[-_.]+', '-', d.metadata['Name']).lower(): d.version for d in md.distributions()}))")


def app_venv_matches():
    venv, lock = REPO / ".venv", SETUP / "lock-2022.txt"
    py = vpy(venv)
    if not py.exists():
        add("실패", "원본 앱 가상환경이 없다(bakerydemo/.venv)", "bootstrap.py app --force")
        return False
    code, out = run([py, "-c", PKG_CODE], timeout=120)
    try:
        have = json.loads(out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        have = {}
    pins = lock_pins(lock)
    wrong = [f"{n}=={w}(설치 {have.get(n, '없음')})" for n, w in pins.items() if have.get(n) != w]
    if wrong:
        add("실패", f"원본 앱 패키지 {len(wrong)}개가 고정 목록({lock.name})과 다르다: {wrong[0]}", "bootstrap.py app --force")
        return False
    code, out = run([py, "-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])"], timeout=30)
    add("통과", f"원본 앱 Python {out.strip()} · 패키지 {len(pins)}개 = {lock.name}")
    return True


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def server_status():
    """원본 앱 서버: 빈 포트에서 runserver를 잠깐 켜고 첫 화면 / 의 응답 코드를 본 뒤 끈다(프록시를 거치지 않는다)."""
    port = free_port()
    p = subprocess.Popen([str(vpy(REPO / ".venv")), "manage.py", "runserver", f"127.0.0.1:{port}", "--noreload"], cwd=REPO,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=app_env())
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    status = None
    try:
        deadline = time.time() + 120
        while time.time() < deadline and p.poll() is None and status is None:
            try:
                with opener.open(f"http://127.0.0.1:{port}/", timeout=30) as r:
                    status = r.status
            except urllib.error.HTTPError as exc:
                status = exc.code
            except OSError:
                time.sleep(1)
    finally:
        if p.poll() is None:
            p.terminate()
            try:
                p.wait(timeout=20)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait(timeout=20)
        out = p.stdout.read().decode("utf-8", "replace") if p.stdout else ""
    return status, out


def after():
    uv = bindir(TOOLS / "bootstrap") / ("uv.exe" if WINDOWS else "uv")
    code, out = run([uv, "--version"], timeout=30)
    add("통과", f"uv {out.split()[1]}") if code == 0 and CFG["uv"] in out else \
        add("실패", f"uv가 없거나 버전이 다르다({out.strip()[:40]})", "bootstrap.py tools --force")
    for v in (CFG["python_legacy"], CFG["python_new"]):
        hits = [d for d in (TOOLS / "python").glob(f"cpython-{v}-*") if d.is_dir()]
        add("통과", f"키트 Python {v}") if hits else add("실패", f"키트 Python {v}이 없다", "bootstrap.py python --force")
    app_ok = app_venv_matches()
    if app_ok:
        code, out = run([vpy(REPO / ".venv"), "manage.py", "check"], cwd=REPO, timeout=300, env=app_env())
        add("통과", "원본 앱 manage.py check") if code == 0 else \
            add("실패", f"manage.py check 실패: {out.strip().splitlines()[-1][:120] if out.strip() else ''}", "bootstrap.py app --force")
    state = TOOLS / "state" / "data.json"
    db = REPO / "bakerydemodb"
    if db.exists() and state.exists():
        info = json.loads(state.read_text(encoding="utf-8"))
        add("통과", f"작업본 DB bakerydemodb — 예제 데이터 페이지 {info.get('pages')} · 이미지 {info.get('images')}")
    else:
        add("실패", "작업본 DB가 없다(bakerydemo/bakerydemodb)", "bootstrap.py data --force")
    if app_ok and db.exists():
        status, out = server_status()
        if status == 200:
            add("통과", "원본 앱 서버 — 127.0.0.1에서 켜지고 첫 화면 / 응답 200(점검 뒤 껐다)")
        else:
            tail = " ".join(ln.strip() for ln in out.strip().splitlines()[-2:])[:160]
            add("실패", f"원본 앱 서버 — 첫 화면 응답 {status or '없음'}: {tail}", "bootstrap.py data --force 뒤 이 점검을 다시 한다. 같으면 출력을 사람에게 알린다")
    git_lines()
    claude_line()
    snap = TOOLS / "os-before.json"
    if snap.exists():
        changes, by_claude = osstate.diff(json.loads(snap.read_text(encoding="utf-8")), osstate.snapshot(), split=True)
        if changes:
            add("실패", f"OS 변경 {len(changes)}곳 — {changes[0]}", "무엇이 바꿨는지 보고하고 사람에게 묻는다")
        else:
            add("통과", "OS 무변경 — 설치 전과 같다(레지스트리 · 사용자 PATH · ~/.local/bin · uv · pip · Playwright · npm 사용자 폴더)")
        if by_claude:  # 셋업이 아니라 Claude Code가 켜지며 스스로 업데이트한 흔적(npm 로그로 확인)
            add("주의", f"Claude Code가 스스로 업데이트하며 바꾼 곳 {len(by_claude)} — {by_claude[0]} (셋업이 바꾼 것이 아니다)")
    else:
        add("주의", "설치 전 OS 상태 기록이 없다 — OS 무변경을 비교하지 못한다", "이번 설치는 비교할 수 없다. 지금 --before를 돌리지 않는다(설치 뒤 상태가 기준이 되어 비교가 틀린다). 다음에 새로 풀어 설치할 때 setup/check_setup.py --before부터 한다")


def git_lines():
    code, out = run(["git", "tag", "--list", CFG["start_tag"]], cwd=REPO, timeout=60)
    if out.strip() != CFG["start_tag"]:
        add("실패", f"git 태그 {CFG['start_tag']}가 없다", "lab.zip을 다시 푼다")
        return
    code, out = run(["git", "status", "--porcelain"], cwd=REPO, timeout=120)
    changed = [ln for ln in out.splitlines() if ln.strip()]
    if code != 0 or changed:
        add("실패", f"git status에 바뀐 파일 {len(changed)}개: {changed[0][3:] if changed else out.strip()[:80]}",
            "바뀐 파일 목록을 사람에게 보여 주고 되돌릴지 묻는다(셋업은 저장소의 파일을 바꾸면 안 된다)")
    else:
        add("통과", f"git 태그 {CFG['start_tag']} · 바뀐 파일 없음")
    name = run(["git", "config", "user.name"], cwd=REPO, timeout=30)[1].strip()
    mail = run(["git", "config", "user.email"], cwd=REPO, timeout=30)[1].strip()
    add("통과", "git 사용자 설정 있음") if name and mail else add("실패", "git 사용자가 없다", "bootstrap.py git")
    if WINDOWS:
        lp = run(["git", "config", "core.longpaths"], cwd=REPO, timeout=30)[1].strip().lower()
        add("통과", "git core.longpaths true") if lp == "true" else add("실패", "git core.longpaths가 꺼져 있다", "bootstrap.py git")


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except AttributeError:
            pass
    if "--before" in sys.argv:
        before()
    else:
        after()
    counts = {s: sum(1 for r in results if r[0] == s) for s in ("통과", "실패", "주의")}
    print(f"결과: 통과 {counts['통과']} · 실패 {counts['실패']} · 주의 {counts['주의']}")
    return 0 if counts["실패"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
