#!/usr/bin/env python3
"""키트 셋업 — setup.md가 단계마다 부른다. 표준 라이브러리만 쓴다(시스템 Python 3.12 이상).

    <시스템 Python> setup/bootstrap.py <단계> [--force]

단계(차례로): tools · python · app · data · git
- 단계마다 5분 안에 끝나고, 다시 돌려도 같다(끝난 단계는 .tools/state/<단계>.json을 보고 건너뛴다 — --force면 다시).
- 키트 밖에는 아무것도 쓰지 않는다: Python · uv · pip의 캐시와 설치 경로를 모두 .tools 안으로 돌린다.
  레지스트리 · 사용자 PATH · 전역 git 설정 · ~/.local/bin을 바꾸지 않는다.
- 원본 저장소 bakerydemo/의 파일은 바꾸지 않는다: 가상환경 .venv · DB bakerydemodb · 그림 bakerydemo/media만 만든다(모두 git이 무시한다).
- 마지막 줄: 「=> 완료 — …」 또는 「=> 실패 — … → 고치는 법」. 실패면 종료 코드 1.
"""
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
SETUP = Path(__file__).resolve().parent
KIT = SETUP.parent
TOOLS = KIT / ".tools"
STATE = TOOLS / "state"
REPO = KIT / "bakerydemo"
OFFLINE = KIT / "offline"
WINDOWS = os.name == "nt"
MAC = sys.platform == "darwin"
KITCFG = json.loads((SETUP / "kit.json").read_text(encoding="utf-8"))
PHASES = ["tools", "python", "app", "data", "git"]


class Fail(Exception):
    def __init__(self, what, fix):
        super().__init__(what)
        self.what, self.fix = what, fix


def say(msg):
    print(msg, flush=True)


def bindir(venv):
    return Path(venv) / ("Scripts" if WINDOWS else "bin")


def vpython(venv):
    return bindir(venv) / ("python.exe" if WINDOWS else "python")


def uv():
    return bindir(TOOLS / "bootstrap") / ("uv.exe" if WINDOWS else "uv")


def net_env():
    try:
        return json.loads((STATE / "net.json").read_text(encoding="utf-8")).get("env", {})
    except (OSError, ValueError):
        return {}


def kit_env():
    t = TOOLS
    env = {
        "UV_CACHE_DIR": t / "uv-cache",
        "UV_PYTHON_CACHE_DIR": t / "uv-cache" / "python-downloads",
        "UV_PYTHON_INSTALL_DIR": t / "python",
        "UV_PYTHON_INSTALL_REGISTRY": "0",
        "UV_PYTHON_INSTALL_BIN": "0",
        "UV_PYTHON_PREFERENCE": "only-managed",
        "UV_TOOL_DIR": t / "uv-tools",
        "UV_TOOL_BIN_DIR": t / "uv-tools" / "bin",
        "UV_EXCLUDE_NEWER": KITCFG["exclude_newer"],
        "PIP_CACHE_DIR": t / "pip-cache",
        "PIP_DISABLE_PIP_VERSION_CHECK": "1",
        "PYTHONUTF8": "1",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    env = {k: str(v) for k, v in env.items()}
    env.update(net_env())
    if OFFLINE.is_dir():
        env.update(offline_env())
    return env


def offline_env():
    env = {"UV_OFFLINE": "1", "UV_FIND_LINKS": str(OFFLINE / "wheels"), "UV_NO_INDEX": "1"}
    if (OFFLINE / "python").is_dir():
        env["UV_PYTHON_INSTALL_MIRROR"] = (OFFLINE / "python").as_uri()
    return env


def env_all(**extra):
    e = dict(os.environ)
    e.update(kit_env())
    e.update({k: str(v) for k, v in extra.items()})
    return e


def run(cmd, cwd=None, env=None, timeout=600, quiet=False):
    t0 = time.time()
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, env=env or env_all(), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    out = (r.stdout or "") + (r.stderr or "")
    if not quiet:
        tail = [ln for ln in out.strip().splitlines() if ln.strip()][-3:]
        for ln in tail:
            say("    " + ln[:200])
    return r.returncode, out, time.time() - t0


def done(phase, info):
    STATE.mkdir(parents=True, exist_ok=True)
    info = dict(info, kit=str(KIT), at=time.strftime("%Y-%m-%d %H:%M:%S"))
    (STATE / f"{phase}.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")


def is_done(phase):
    try:
        info = json.loads((STATE / f"{phase}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return info if info.get("kit") == str(KIT) else None  # 키트 폴더를 옮겼으면 다시 한다


# ---- 플랫폼 -------------------------------------------------------------------------------------------------

def machine():
    m = platform.machine().lower()
    if m in ("amd64", "x86_64", "x64"):
        return "x86_64"
    if m in ("arm64", "aarch64"):
        return "aarch64"
    return m


def python_keys():
    """키트가 받을 CPython 두 벌의 uv 키. Windows ARM64는 x86_64판을 쓴다(Pillow 9.5에 ARM64 wheel이 없다)."""
    arch = machine()
    if WINDOWS:
        plat, arch, libc = "windows", "x86_64", "none"
    elif MAC:
        plat, libc = "macos", "none"
    else:
        plat, libc = "linux", "gnu"
    if arch not in ("x86_64", "aarch64"):
        raise Fail(f"지원하지 않는 CPU {platform.machine()}", "x86_64 또는 ARM64 PC에서 한다")
    return [f"cpython-{v}-{plat}-{arch}-{libc}" for v in (KITCFG["python_legacy"], KITCFG["python_new"])]


def kit_python(version):
    for d in sorted((TOOLS / "python").glob(f"cpython-{version}-*")):
        exe = d / "python.exe" if WINDOWS else d / "bin" / "python3"
        if exe.exists():
            return exe
    return None


def find_system_python():
    cands = [["py", "-3.14"], ["py", "-3.13"], ["py", "-3.12"], ["python"], ["python3"]] if WINDOWS else \
        [["python3.14"], ["python3.13"], ["python3.12"], ["python3"]]
    cands.insert(0, [sys.executable])
    for cmd in cands:
        if shutil.which(cmd[0]) is None and not Path(cmd[0]).exists():
            continue
        try:
            r = subprocess.run(cmd + ["-c", "import sys; print('%d.%d' % sys.version_info[:2])"], capture_output=True,
                               text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            continue
        m = re.match(r"(\d+)\.(\d+)", r.stdout.strip())
        if r.returncode == 0 and m and (int(m.group(1)), int(m.group(2))) >= (3, 12):
            return cmd
    return None


# ---- 단계 ---------------------------------------------------------------------------------------------------

def pip_network_env():
    """pip 설정(pip.ini · pip.conf · 환경 변수)의 index · 인증서를 uv가 읽는 환경 변수로 옮긴다(uv는 pip 설정을 읽지 않는다)."""
    env = {}
    py = find_system_python()
    if not py:
        return env
    try:
        r = subprocess.run(py + ["-m", "pip", "config", "list"], capture_output=True, text=True, timeout=60,
                           env=dict(os.environ, PIP_DISABLE_PIP_VERSION_CHECK="1"))
    except (OSError, subprocess.TimeoutExpired):
        return env
    for line in r.stdout.splitlines():
        m = re.match(r"[\w.-]+\.(index-url|cert|extra-index-url|proxy)='?([^']*)'?", line.strip())
        if not m:
            continue
        key, val = m.groups()
        if key == "index-url":
            env["UV_DEFAULT_INDEX"] = val
        elif key == "extra-index-url":
            env["UV_INDEX"] = val
        elif key == "cert":
            env["SSL_CERT_FILE"] = val
        elif key == "proxy":
            env["HTTPS_PROXY"] = val
    for k in ("PIP_INDEX_URL", "PIP_CERT"):
        if os.environ.get(k):
            env["UV_DEFAULT_INDEX" if k == "PIP_INDEX_URL" else "SSL_CERT_FILE"] = os.environ[k]
    return env


def phase_tools(force):
    """1. 시스템 Python 3.12 이상으로 .tools/bootstrap 가상환경을 만들고 uv(고정 버전)를 넣는다 — 시스템 Python으로 가상환경을 만드는 것은 이 단계뿐이다."""
    want = KITCFG["uv"]
    if not force and is_done("tools") and uv().exists():
        r = subprocess.run([str(uv()), "--version"], capture_output=True, text=True)
        if want in r.stdout:
            return f"uv {want} 있음(건너뜀)"
    py = find_system_python()
    if not py:
        raise Fail("Python 3.12 이상이 없다", "사람에게 묻고 Python 3.12 이상을 설치한다(python.org 또는 OS 패키지). 설치 뒤 이 단계를 다시 한다")
    net = pip_network_env()
    STATE.mkdir(parents=True, exist_ok=True)
    (STATE / "net.json").write_text(json.dumps({"env": net}, ensure_ascii=False, indent=1), encoding="utf-8")
    boot = TOOLS / "bootstrap"
    if boot.exists():
        shutil.rmtree(boot)
    code, out, _ = run(py + ["-m", "venv", boot], env=env_all())
    if code != 0:
        fix = ("사람에게 묻고 venv 모듈을 설치한다(Ubuntu · Debian: sudo apt install python3-venv)" if not WINDOWS
               else "사람에게 묻는다: 이 Python으로는 가상환경을 만들 수 없다. python.org에서 받은 Python 3.12 이상이 있으면 그 Python으로 이 단계를 다시 한다(설치된 Python 목록: py -0p)")
        raise Fail(f"가상환경을 만들지 못했다: {out.strip().splitlines()[-1][:120] if out.strip() else ''}", fix)
    pip = [vpython(boot), "-m", "pip", "install", "-q", f"uv=={want}"]
    if OFFLINE.is_dir():
        pip += ["--no-index", "--find-links", OFFLINE / "wheels"]
    code, out, _ = run(pip, env=env_all())
    if code != 0:
        raise Fail("uv를 받지 못했다(pip)", "인터넷 · 프록시를 확인한다. 프록시가 필요하면 사람에게 주소를 묻는다. 사람이 pip 설정 파일(키트 밖)에 넣은 뒤 이 단계를 다시 한다. 망이 막혔으면 오프라인 묶음을 쓸지 사람에게 묻는다. 오프라인 묶음 modernize-offline-win-x64.zip(강사가 lab.zip과 함께 나눠 주는 별도 zip)을 실습 폴더 lab(키트 폴더 modernize가 있는 폴더)에 푼다 — lab\\modernize\\offline\\이 생긴다")
    done("tools", {"system_python": " ".join(py), "uv": want, "net": sorted(net)})
    return f"uv {want} — 시스템 Python {' '.join(py)}"


def phase_python(force):
    """2. CPython 두 벌(3.10은 원본 앱용, 3.12는 새 판으로 올릴 때 쓴다)을 .tools/python에 받는다(--no-bin --no-registry)."""
    keys = python_keys()
    have = [kit_python(KITCFG["python_legacy"]), kit_python(KITCFG["python_new"])]
    if not force and all(have) and is_done("python"):
        return "Python 두 벌 있음(건너뜀)"
    cmd = [uv(), "python", "install", *keys, "--install-dir", TOOLS / "python", "--no-bin", "--no-registry"]
    env = env_all()
    if OFFLINE.is_dir():  # 오프라인 묶음: UV_OFFLINE과 UV_PYTHON_CACHE_DIR가 함께 있으면 uv는 미러(file://)를 읽지 않고
        env.pop("UV_OFFLINE", None)  # 캐시 폴더에서만 찾는다 — Python 받기만 이 변수를 빼고 미러에서(망이 없어도 된다)
    code, out, secs = run(cmd, env=env)
    if code != 0 and ("certificate" in out.lower() or "tls" in out.lower() or "ssl" in out.lower()):
        say("    인증서 문제로 보여 시스템 인증서 저장소로 다시 받는다(UV_NATIVE_TLS=1)")
        code, out, secs = run(cmd, env=env_all(UV_NATIVE_TLS="1"))
        if code == 0:
            add_net_env({"UV_NATIVE_TLS": "1"})
    if code != 0:
        raise Fail("Python을 받지 못했다(github.com의 python-build-standalone)",
                   "github.com에 연결되는지 확인한다. 회사망이 막으면 오프라인 묶음(Windows x64)을 쓰거나 사람에게 미러 주소를 묻는다(UV_PYTHON_INSTALL_MIRROR)")
    got = [kit_python(KITCFG["python_legacy"]), kit_python(KITCFG["python_new"])]
    if not all(got):
        raise Fail("받은 Python 실행 파일을 찾지 못했다", ".tools/python을 지우고 이 단계를 다시 한다")
    done("python", {"keys": keys, "secs": round(secs)})
    return f"{' · '.join(keys)}"


def add_net_env(extra):
    p = STATE / "net.json"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {"env": {}}
    data["env"].update(extra)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def make_venv(venv, version, reqs, label):
    py = kit_python(version)
    if py is None:
        raise Fail(f"키트 Python {version}이 없다", "python 단계를 먼저 한다")
    venv = Path(venv)
    if venv.exists():
        shutil.rmtree(venv)
    code, out, _ = run([uv(), "venv", venv, "--python", py, "--no-project"])
    if code != 0:
        raise Fail(f"{label} 가상환경을 만들지 못했다", "출력 끝부분을 보고 사람에게 묻는다")
    code, out, secs = run([uv(), "pip", "install", "-p", vpython(venv), "-r", reqs], timeout=900)
    if code != 0:
        raise Fail(f"{label} 패키지를 설치하지 못했다", "인터넷(pypi.org) · 프록시를 확인하고 이 단계를 다시 한다. 망이 막혔으면 오프라인 묶음을 쓴다")
    (venv / ".lab-complete").write_text(reqs.read_text(encoding="utf-8"), encoding="utf-8")
    return secs


def venv_ok(venv, reqs):
    mark = Path(venv) / ".lab-complete"
    return vpython(venv).exists() and mark.exists() and mark.read_text(encoding="utf-8") == reqs.read_text(encoding="utf-8")


def phase_app(force):
    """3. 원본 앱 가상환경 bakerydemo/.venv(3.10) ← lock-2022.txt — 2022년 원본 그대로(setuptools==81.0.0 포함)."""
    reqs = SETUP / "lock-2022.txt"
    venv = REPO / ".venv"
    if not force and venv_ok(venv, reqs) and is_done("app"):
        return "원본 앱 가상환경 있음(건너뜀)"
    secs = make_venv(venv, KITCFG["python_legacy"], reqs, "원본 앱")
    n = sum(1 for ln in reqs.read_text(encoding="utf-8").splitlines() if "==" in ln and not ln.startswith("#"))
    done("app", {"packages": n, "secs": round(secs)})
    return f"원본 앱 패키지 {n}줄 — Wagtail 2.16.3 · Django 4.0.10 · Python {KITCFG['python_legacy']}"


COUNT_CODE = (
    "import json\n"
    "try:\n"
    "    from wagtail.models import Page\n"
    "except ImportError:\n"
    "    from wagtail.core.models import Page\n"
    "from wagtail.images import get_image_model\n"
    "print(json.dumps({'pages': Page.objects.count(), 'images': get_image_model().objects.count()}))"
)


def app_env():
    """원본 설정 그대로(manage.py의 기본값과 같다) — DB는 bakerydemo/bakerydemodb, 그림은 bakerydemo/bakerydemo/media."""
    return env_all(DJANGO_SETTINGS_MODULE="bakerydemo.settings.dev")


def data_counts():
    code, out, _ = run([vpython(REPO / ".venv"), "-W", "ignore", "manage.py", "shell", "-c", COUNT_CODE], cwd=REPO,
                       env=app_env(), quiet=True, timeout=300)
    try:
        return json.loads(out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        raise Fail(f"예제 데이터를 세지 못했다: {out.strip()[-200:]}", "app 단계를 --force로 다시 하고 이 단계를 --force로 다시 한다") from None


def phase_data(force):
    """4. 데이터: 작업본 DB bakerydemo/bakerydemodb에 예제 데이터를 넣는다(migrate + load_initial_data — 원본 설정 그대로)."""
    db = REPO / "bakerydemodb"
    info = is_done("data")
    if not force and info and db.exists():
        return f"작업본 DB 있음(건너뜀) — 페이지 {info.get('pages')} · 이미지 {info.get('images')}"
    if not vpython(REPO / ".venv").exists():
        raise Fail("원본 앱 가상환경이 없다", "app 단계를 먼저 한다")
    if db.exists():
        db.unlink()
    media = REPO / "bakerydemo" / "media"
    for sub in ("original_images", "images"):
        if (media / sub).exists():
            shutil.rmtree(media / sub)
    for args, label in ((["migrate", "--noinput", "-v", "0"], "migrate"), (["load_initial_data"], "load_initial_data")):
        code, out, secs = run([vpython(REPO / ".venv"), "manage.py", *args], cwd=REPO, env=app_env(), timeout=600)
        if code != 0:
            raise Fail(f"{label} 실패: {out.strip().splitlines()[-1][:150] if out.strip() else ''}",
                       "app 단계를 --force로 다시 하고 이 단계를 --force로 다시 한다")
        say(f"    {label} {secs:.0f}초")
    counts = data_counts()
    if not counts.get("pages"):
        raise Fail("예제 데이터가 비었다(페이지 0개)", "이 단계를 --force로 다시 한다. 다시 해도 같으면 사람에게 알린다")
    done("data", counts)
    return f"작업본 DB bakerydemodb — 페이지 {counts['pages']} · 이미지 {counts['images']}"


def phase_git(force):
    """5. git(저장소에만): Windows면 core.longpaths, 사용자 이름 · 메일이 어디에도 없으면 저장소에만."""
    lines = []

    def g(*args):
        return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")

    if WINDOWS:
        g("config", "core.longpaths", "true")
        lines.append("core.longpaths true")
    if not g("config", "user.name").stdout.strip() or not g("config", "user.email").stdout.strip():
        g("config", "user.name", "참여자")
        g("config", "user.email", "participant@example.invalid")
        lines.append("사용자: 참여자(저장소에만)")
    else:
        lines.append("사용자: 이미 있음")
    done("git", {"lines": lines})
    return " · ".join(lines)


def main():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except AttributeError:
            pass
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    if len(args) != 1 or args[0] not in PHASES + ["all"]:
        print(__doc__)
        return 2
    todo = PHASES if args[0] == "all" else [args[0]]
    for phase in todo:
        t0 = time.time()
        say(f"[단계 {phase}] {globals()['phase_' + phase].__doc__.strip().splitlines()[0]}")
        try:
            msg = globals()["phase_" + phase](force)
        except Fail as f:
            say(f"=> 실패 — {f.what} → {f.fix}")
            return 1
        except subprocess.TimeoutExpired as exc:
            say(f"=> 실패 — 시간 초과({exc.timeout}초): {' '.join(map(str, exc.cmd))[:120]} → 같은 단계를 다시 한다(받은 것은 캐시에 남는다)")
            return 1
        say(f"=> 완료 — {msg} ({time.time() - t0:.0f}초)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
