# 실습 폴더 — 처음 할 일 세 가지

이 폴더에는 실습 둘이 들어 있습니다: 통합 모듈 실습(`module/`)과 레거시 현대화 실습(`modernize/` — 15:30 종합 실습). 두 실습의 설치는 Claude에게 한 번에 맡깁니다. 교안은 이 폴더에 없습니다 — 따로 받은 교안 묶음 `lab-교안.zip`에 있습니다(아래 「교안」).

1. **풀기**: `lab.zip`을 원하는 곳에 풉니다.
   - Windows: 탐색기에서 `lab.zip`을 오른쪽 클릭 → 「압축 풀기」 → 풀 곳을 고릅니다(예: `C:\Users\<이름>\lab`). PowerShell이면 `Expand-Archive lab.zip -DestinationPath lab`
   - macOS · Linux: `unzip lab.zip -d lab`
   - OneDrive · iCloud 같은 동기화 폴더 밖이 좋습니다(설치 뒤 약 3GB — 가상환경 · DB 파일이 동기화로 잠길 수 있습니다). 경로가 너무 길면 설치 전 점검이 알려 줍니다.
   - 인터넷이 막힌 Windows x64 PC에서만: 강사가 따로 주는 오프라인 묶음 `modernize-offline-win-x64.zip`도 같은 폴더(`lab`)에 풉니다. `lab\modernize\offline\`이 생기고, 레거시 현대화 실습의 설치가 인터넷 대신 이 폴더를 씁니다.
2. **터미널에서 `claude`**: VS Code로 풀린 폴더(`lab`)를 열고, 터미널(`` Ctrl+` ``)에서 `claude`를 실행합니다. 신뢰를 묻는 창이 두 번 뜰 수 있습니다.
   - VS Code가 폴더를 열 때 묻는 창(「Do you trust the authors …」): `Yes, I trust the authors`
   - 터미널에서 `claude`를 켰을 때 Claude가 묻는 폴더 신뢰 창: `Yes, I trust this folder`
   - VS Code 없이: Windows는 탐색기에서 그 폴더를 오른쪽 클릭 → 「터미널에서 열기」, macOS는 Finder에서 폴더를 오른쪽 클릭 → 「폴더에서 새로운 터미널」
3. **설치 맡기기**: Claude 창(바로 앞에서 `claude`를 켠 그 터미널)에 아래 한 줄을 보냅니다. 빠른 망에서 약 10분 걸립니다(실측: auto mode 약 8분)(레거시 현대화 실습이 Python 두 벌 · 원본 앱 패키지 · 예제 데이터를 받습니다).

```text
setup.md를 읽고 두 실습 환경을 설치한 뒤 점검까지 해 줘
```

- 실행 확인 창(Claude가 명령을 실행하기 전에 Claude 창 안에 뜨는 허락 창)이 뜨면 명령을 읽고 고릅니다.
  - Yes: 실습 폴더 안의 일. 예: `.venv\Scripts\python.exe -m pip install …`, `py -3.12 setup/bootstrap.py tools`(`modernize` 폴더에서 도는 설치 단계), 저장소 안 설정 `git config core.longpaths true`
  - No: 실습 폴더 밖을 바꾸거나 관리자 권한을 쓰는 명령. 예: `git config --global user.name 참여자`(전역 설정), `setx`(환경 변수), `sudo`, 관리자 PowerShell
  - 전역 설정(`git config --global …` · `setx …`)에 No를 골랐으면 그 명령을 나도 치지 않습니다. Claude 창에 `전역 설정 없이 실습 폴더 안에서 해 줘`를 보냅니다.
  - Claude가 실습 폴더 밖의 설치나 관리자 권한이 필요한 일(예: Python 3.12 설치, `claude update`, `sudo` 명령)을 하자고 물으면 Claude에게 맡기지 않고 내가 직접 합니다(명령이면 새 터미널에서). 끝나면 Claude 창에 `설치했어. 이어서 해 줘`를 보냅니다.
- 마지막 보고의 점검 결과가 「실패 0」이면 끝입니다. 끝난 뒤 「Teach auto mode …」 창이 뜨면 `Not now`를 고릅니다.
- 보고에 `[주의]` 줄이 있어도 설치는 끝났습니다. 다만 「→」 뒤에 내가 할 일이 있으면 수업 전에 합니다(예: `[주의] module · 포트 8001 사용 중`이면 그 포트를 쓰는 프로그램을 끕니다).
- 보고 표의 데이터 해시(DB 데이터 전체를 정해진 순서로 줄여 계산한 12자리 값)는 `check_setup.py`가 계산해 기대값과 맞춰 봅니다. 같으면 모든 참여자의 데이터가 같습니다.
- `modernize · ` 로 시작하는 줄은 레거시 현대화 실습의 점검(`modernize/setup/check_setup.py`) 결과입니다. 그중 「OS 무변경」은 그 실습의 설치가 실습 폴더 밖(레지스트리 · PATH · 전역 설정 · 사용자 캐시)을 바꾸지 않았다는 뜻입니다.
- 「실패 0」이 아니면 보고에서 `[실패]` 줄과 그 뒤 「→」(고치는 법)를 읽습니다. 「→」 뒤가 「사람에게 묻고 …」이면 Claude가 나에게 묻습니다. 내가 정해 Claude 창에 답합니다(예: 「짧은 경로로 옮기자」). 그래도 실패가 남으면 보고를 강사에게 보여 줍니다.

| 경로 | 내용 |
|---|---|
| `module/` | 통합 모듈: 실습 앱 `app/` · 인터넷 없이 설치할 때 쓰는 패키지 `wheels/` |
| `modernize/` | 레거시 현대화 챌린지: 실습 저장소 `bakerydemo/`(2022년 원본 그대로) · 설치 `setup/` · `setup.md` — 통합 모듈 문제 2 · 3이 복사할 오픈 소스 스킬 고정본도 여기(`optional-skills/`) 있다 |
| `setup.md` | Claude가 읽는 설치 명세(목표 상태 · 순서 · 하지 말 것) |
| `check_setup.py` | 설치 점검(표준 라이브러리만 씀): `--before`(설치 전) · 인자 없이(설치 뒤) — Windows `py check_setup.py`, macOS · Linux `python3 check_setup.py` |
| `NOTICE.md` | 출처와 라이선스 |

## 교안

교안은 이 폴더에 없습니다. 따로 받은 교안 묶음 `lab-교안.zip`을 실습 폴더 밖 아무 곳에나 풀고, HTML을 브라우저로 엽니다. 파일 이름의 앞머리(`module-` · `modernize-`)가 그 교안으로 하는 실습 폴더입니다.

| 교안 | 실습 폴더(Claude를 켜는 곳) | 언제 |
|---|---|---|
| `module-문제1.html` | `module/app` | 문제 1 — 모두 함께 |
| `module-문제2-3.html` | `module/app` | 문제 2 · 3 — 두 문제를 병렬로(단계마다 스킬을 고른다). 오픈 소스 스킬 소개 · 설치부터, 끝에 정답 부록 |
| `modernize-챌린지.html` | `modernize/bakerydemo` | 종합 실습 — 레거시 현대화 챌린지, 끝에 정답 프롬프트 부록 |

통합 모듈은 문제 1 교안을 마친 뒤 문제 2 · 3 교안을 엽니다. 단계마다 쓸 스킬(문제 1에서 만든 스킬 또는 오픈 소스 스킬)은 그 교안에서 고릅니다 — 지금 할 일은 없습니다.

## 손으로 설치할 때

Claude 없이 설치하려면 `setup.md`의 「목표 상태」 표와 「순서」를 따릅니다. module 명령 예는 `module/app/HELP.md`의 「1. 손으로 설치 (이 폴더 `app`에서)」 절에, 레거시 현대화 실습의 단계 명령은 `modernize/setup.md`의 「순서」에 있습니다(`modernize` 폴더에서 실행).
module 가상환경 Python은 Windows `.venv\Scripts\python.exe`, macOS · Linux `.venv/bin/python`입니다. 끝나면 실습 폴더(`lab`)로 돌아와 `py check_setup.py`(macOS · Linux는 `python3 check_setup.py`)로 점검합니다.
