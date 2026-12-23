"""키트 uv(골라 쓰는 도구) — 캐시 · Python 설치 경로 · 오프라인 묶음을 셋업과 같게(키트 안으로) 맞춰 uv를 부른다.
아래 예는 bakerydemo 폴더의 명령 창에서 친다. 시스템 Python 3.12 이상이면 된다(셋업 명령과 같다).

    py -3.12 ..\\setup\\kituv.py pip list -p .venv
    py -3.12 ..\\setup\\kituv.py pip check -p .venv
    macOS · Linux: python3 ../setup/kituv.py pip list -p .venv

uv.exe(..\\.tools\\bootstrap\\Scripts\\uv.exe)를 바로 부르면 사용자 캐시(%LOCALAPPDATA%\\uv)에 쓴다. 이 도구는 키트 안(.tools\\uv-cache)에 쓴다.
"""
import subprocess
import sys

from bootstrap import kit_env, uv


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except AttributeError:
        pass
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    import os

    env = dict(os.environ)
    env.update(kit_env())
    return subprocess.run([str(uv()), *sys.argv[1:]], env=env).returncode


if __name__ == "__main__":
    sys.exit(main())
