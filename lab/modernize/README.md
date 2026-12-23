# 레거시 현대화 챌린지 키트 — bakerydemo 2022 → 현행

2022년에 멈춘 Wagtail 사이트(jQuery 1.12 · Bootstrap 3.3 · Wagtail 2.16 · Django 4.0 · Python 3.10, 테스트 0개)를
유저가 쓰는 기능은 그대로 둔 채 현행(Wagtail 8.1 · Django 6 · Python 3.12)으로 올리는 챌린지다.
정답 코드나 미리 만든 하네스는 없다(단계마다 견줘 볼 정답 프롬프트는 교안 부록에 있다). 오전 모듈에서 익힌 방법으로 문제를 찾고, 하네스를 설계하고, 테스트로 기능을 지키며 목표 판으로 올린다.

## 1. 시작

- 교안: 이 폴더에 없다. 따로 받은 교안 묶음 `lab-교안.zip`의 `modernize-챌린지.html`을 브라우저로 연다(같은 내용이 `.pdf` · `.md`에도 있다). 「시작 전 확인」 장부터 본다.
- 실습 저장소: `bakerydemo/` — 2022년 원본 그대로다(커밋 하나, 태그 `legacy-start`). CLAUDE.md · 권한 파일 · 스킬 · 테스트는 없다. 하네스(CLAUDE.md · 권한 파일 · 스킬)는 교안 3부에서, 테스트는 4부에서 내가 만든다.
- 실습 Claude는 `bakerydemo` 폴더에서 켠다.
- 원본 서버: `bakerydemo` 폴더의 명령 창에서 `.\.venv\Scripts\python.exe manage.py runserver 8040`을 친다(macOS · Linux `.venv/bin/python manage.py runserver 8040`). 유저 화면은 http://127.0.0.1:8040/ 이다. 끄려면 그 창에서 Ctrl+C.

## 2. 이 폴더의 자리

- 이 폴더(`modernize`)는 실습 묶음 `lab.zip`을 풀면 실습 폴더 `lab` 안에 생긴다(`lab\modernize`). `lab`은 짧은 경로에 둔다 — Windows `%USERPROFILE%\lab`, macOS · Linux `~/lab`.
- OneDrive · iCloud · Dropbox 같은 동기화 폴더 안은 피한다(가상환경 · DB가 동기화로 잠긴다).

## 3. Claude로 셋업(다시 할 때)

셋업은 보통 오전 환경 세팅에서 module과 함께 끝난다. 실습 폴더(`lab`)의 `setup.md`가 이 폴더의 `setup.md`를 부르고, 점검의 `modernize · ` 줄이 이 셋업의 결과다. 아래는 이 폴더만 다시 셋업할 때다(오전 점검의 `modernize · ` 줄에 `[실패]`가 남았을 때).

1. 이 폴더(`modernize`)에서 터미널을 열고 `claude`를 켠다. 이 터미널이 Claude 창이다. 폴더 신뢰 창에서 「Yes, I trust this folder」.
2. 아래 한 줄을 보낸다.

   ```
   setup.md를 읽고 실습 환경을 설치한 뒤 점검까지 해 줘
   ```

   셋업 명령(`setup/bootstrap.py` · `setup/check_setup.py`)은 미리 허용해 두어 묻지 않고 돈다. 그 밖의 명령에 실행 확인 창(Claude가 명령을 실행하기 전에 Claude 창 안에 뜨는 허락 창)이 뜨면 명령을 읽고 고른다.
   - Yes: 키트 폴더 안의 일(예: `setup/…` 실행, `.tools\…` 지우기)
   - No: 키트 밖을 바꾸는 명령, 관리자 권한을 쓰는 명령(예: `sudo`, 관리자 PowerShell)
   - Claude가 키트 밖의 일(예: Python 3.12 설치, `claude update`)을 하자고 물으면 Claude에게 맡기지 않고 내가 직접 한다(명령이면 새 터미널을 키트 폴더 `modernize`에서 열고 친다). 끝나면 Claude 창에 `설치했어. 이어서 해 줘`를 보낸다.

3. 마지막 보고의 점검 줄이 `결과: 통과 N · 실패 0 · 주의 M`이면 끝이다.
   - 실패가 남으면 `[실패]` 줄의 「→」 뒤(고치는 법)를 읽는다. 「→」 뒤가 「사람에게 묻는다」나 「사람에게 묻고 …」이면 Claude가 나에게 묻는 것이다. 내가 정해 Claude 창에 답한다(예: 오프라인 묶음을 쓸지). 그래도 남으면 Claude의 보고(실패한 명령 · 출력 끝부분)를 강사에게 보여 준다.
   - 점검의 「→ `bootstrap.py <단계>`」는 키트 폴더에서 `<시스템 Python> setup/bootstrap.py <단계>`를 실행한다는 뜻이다(Windows 예: `py -3.12 setup/bootstrap.py app --force`, macOS · Linux 예: `python3 setup/bootstrap.py app --force`). 셋업을 맡긴 동안에는 Claude가 실행하니 나는 치지 않는다. Claude 없이 손으로 고칠 때만 새 터미널에서 친다.

- 셋업은 키트 폴더 밖을 바꾸지 않는다: Python과 캐시가 모두 `.tools/` 안에 들어가고, 레지스트리 · PATH · 전역 설정은 그대로다(점검의 「OS 무변경」 줄).
- 필요한 것: 시스템 Python 3.12 이상(셋업 명령을 돌린다 — 원본 앱 가상환경은 셋업이 키트 안에 받은 Python 3.10으로 만든다), git, Claude Code 2.1.295 이상, 인터넷(PyPI · GitHub).
- 망이 막힌 곳(Windows x64): 오프라인 묶음 `modernize-offline-win-x64.zip`(강사가 `lab.zip`과 함께 나눠 주는 별도 zip)을 실습 폴더 `lab`(키트 폴더 `modernize`가 있는 폴더)에 푼다 — `lab\modernize\offline\`이 생긴다. 이 폴더가 있으면 셋업은 패키지를 이 폴더에서만 받는다(인터넷을 쓰지 않는다). Python을 받을 때도 이 폴더에 있으면 그것을 쓴다.

## 폴더

| 폴더 | 내용 |
|---|---|
| `bakerydemo/` | 실습 저장소(git, 태그 `legacy-start` — 2022년 원본) |
| `setup/` · `setup.md` | 셋업(표준 라이브러리 파이썬) · Claude가 읽는 설치 명세. `setup/kituv.py`는 캐시를 키트 안에 두고 uv를 부르는 도구다(골라 쓴다 — 쓰는 법은 파일 머리에) |
| `optional-skills/` | 선택: 오픈 소스 스킬(Wagtail 공식 upgrade-wagtail · mattpocock/skills 다섯) |
| `.tools/` | 셋업이 만든다(uv · Python 두 벌 · 캐시) |

선택 스킬을 쓰려면 `bakerydemo`에서 켠 Claude 창에 `optional-skills/install.md`의 글을 붙이고, 「내가 고른 스킬:」 뒤에 스킬 이름을 적어 보낸다. 출처와 쓸 때 알아 둘 점은 `optional-skills/SOURCE.md`에 있다.
