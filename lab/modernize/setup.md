# 현대화 실습 키트 설치 명세 (Claude가 읽는다)

이 작업은 **설치**다. 이 파일이 있는 폴더(키트 루트)에서 아래 목표 상태를 만들고, `setup/check_setup.py`가 「실패 0」을 낼 때까지 고친다.
명령은 이 PC의 OS와 셸에 맞게 쓴다. 중간 설명과 마지막 보고는 한국어로 쓴다.

## 목표 상태

| 항목 | 만들 것 | 확인 |
|---|---|---|
| 도구 | 키트 안 `.tools/`: uv(고정 버전) · CPython 3.10.22 · 3.12.16 | `check_setup.py` |
| 원본 앱 | 가상환경 `bakerydemo/.venv`(Python 3.10.22) ← `setup/lock-2022.txt`(2022년 원본 그대로) | Wagtail 2.16.3 · Django 4.0.10 |
| 데이터 | 작업본 DB `bakerydemo/bakerydemodb`(예제 데이터 — `load_initial_data`) | 원본 앱 서버의 첫 화면 `/` 응답 200 |
| 저장소 | `bakerydemo/`의 파일은 그대로 둔다(셋업이 만드는 것은 git이 무시한다) | 태그 `legacy-start` · 바뀐 파일 없음 |
| OS | 키트 밖을 바꾸지 않는다 | 「OS 무변경 — 설치 전과 같다」 |

## 순서

단계마다 아래 명령 하나를 실행한다. 단계마다 5분 안에 끝나고(처음 받는 단계는 인터넷 속도에 따라 더 걸릴 수 있다), 다시 돌려도 같다.
`<python>`은 시스템 Python 3.12 이상이다: Windows `py -3.12`(또는 `py -3.13` · `python`), macOS · Linux `python3`.
셸 명령의 시간 제한은 10분으로 준다.

0. 설치 전 점검: `<python> setup/check_setup.py --before`
   - `[실패]` · `[주의]`가 경로(길이 · 동기화 폴더)이면, 실습 폴더(`lab` — 키트 폴더 `modernize`가 든 폴더)를 짧은 경로(Windows `%USERPROFILE%\lab`, macOS · Linux `~/lab`)로 옮기자고 **제안하고 사람에게 묻는다**. 옮기기로 하면 VS Code와 Claude를 닫고 옮긴 뒤 옮긴 폴더에서 이 설치를 다시 맡기라고 안내하고 멈춘다.
   - 이 단계가 설치 전 OS 상태를 `.tools/os-before.json`에 적는다(마지막 점검이 비교한다). Python 3.12 이상이 없으면 적지 않는다. 사람에게 설치를 묻고, 사람이 설치했다고 하면 이 단계를 다시 해서 적은 뒤 1단계로 간다.
1. `<python> setup/bootstrap.py tools` — `.tools/bootstrap` 가상환경 + uv(시스템 Python으로 가상환경을 만드는 것은 이 단계뿐이다. 단계 명령은 모두 `<python>`으로 친다)
2. `<python> setup/bootstrap.py python` — CPython 3.10.22 · 3.12.16을 `.tools/python`에(레지스트리 · PATH 등록 없음)
3. `<python> setup/bootstrap.py app` — 원본 앱 가상환경 `bakerydemo/.venv`
4. `<python> setup/bootstrap.py data` — 작업본 DB `bakerydemo/bakerydemodb`에 예제 데이터(원본 설정 그대로)
5. `<python> setup/bootstrap.py git` — 저장소에만: Windows면 `core.longpaths`, 사용자 이름이 없으면 저장소에만
6. 점검: `<python> setup/check_setup.py`. `[실패]` 줄의 「→」 뒤 방법대로 고치고 다시 점검한다.

- 단계가 `=> 실패 — … → 고치는 법`으로 끝나면 그 방법대로 하고 같은 단계를 다시 실행한다.
- 인터넷이 막혔으면 오프라인 묶음(Windows x64)을 쓸지 사람에게 묻는다. 쓰기로 하면 사람이 푼다: 오프라인 묶음 `modernize-offline-win-x64.zip`(강사가 `lab.zip`과 함께 나눠 주는 별도 zip)을 실습 폴더 `lab`(키트 폴더 `modernize`가 있는 폴더)에 푼다 — `lab\modernize\offline\`이 생긴다. 그 뒤 `bootstrap.py`는 패키지를 그 폴더에서만 받는다(인터넷을 쓰지 않는다). Python을 받을 때도 그 폴더에 있으면 그것을 쓰고, 없으면 인터넷에서 받는다.

## 해도 되는 것

- 시스템 Python 실행 파일 고르기, 명령을 이 OS · 셸의 표기로 바꿔 쓰기
- 같은 단계를 다시 실행하기, 실패한 단계에 `--force` 붙이기
- 회사망: pip 설정(pip.ini · pip.conf)의 index · 인증서는 `tools` 단계가 uv 설정으로 옮긴다. 인증서 오류면 `python` 단계가 시스템 인증서 저장소로 한 번 다시 받는다

## 하지 말 것

- 키트 폴더 밖의 파일 바꾸기 — 사용자 · 시스템 환경 변수, 레지스트리, 전역 git 설정, 시스템 Python, `~/.local/bin`, 사용자 캐시 폴더
- 관리자 권한(`sudo` · 관리자 PowerShell), 시스템 패키지 설치
- 앱 코드 · `setup/` 파일 · 버전 고치기, `bakerydemo/`에 파일 더하기(CLAUDE.md · `.claude/` 포함 — 하네스는 실습에서 사람이 만든다), 커밋 · 태그
- 서버를 0.0.0.0에 띄우기
- 먼저 사람에게 묻는다: 위가 필요해 보일 때(예: Python 3.12가 없다), 오프라인 묶음이 필요할 때

## 멈출 때

- 같은 실패가 세 번 되풀이된다
- 「OS 무변경」이 실패한다(무엇이 바뀌었는지 그대로 보고한다)

멈추면 한 일과 실패한 명령 · 출력 끝부분을 보고한다. 점검의 `[실패]` · `[주의]` 줄은 「→」 뒤까지 그대로 붙인다.

## 마지막 보고

표 하나(항목 | 결과): OS · 시스템 Python · uv · 키트 Python 두 벌 · 원본 앱(버전) · 작업본 DB(예제 데이터) · 원본 앱 서버 · OS 무변경 · 점검(`check_setup.py`의 마지막 줄 그대로). 점검에 `[실패]` · `[주의]` 줄이 있으면 표 아래에 그 줄을 「→」 뒤까지 그대로 붙인다.
그 아래 한 줄(점검의 마지막 줄이 「실패 0」일 때만): 「다음: 이 Claude를 끝낸다(`/exit`). 교안 묶음의 챌린지 교안 `modernize-챌린지.html`의 「시작 전 확인」 장부터 본다. 실습 Claude는 `bakerydemo` 폴더에서 켠다.」
실패가 남았으면 「다음:」 줄을 쓰지 않는다. 「→」 뒤가 사람에게 묻는 것이면 그 물음을 쓰고, 아니면 「멈출 때」대로 보고한다.
