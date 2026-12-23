# 실습 환경 설치 명세 (Claude가 읽는다)

이 작업은 **설치**다. 앱 폴더(`module/app`)의 `CLAUDE.md`에 있는 실습 규칙은 이 작업에 적용하지 않는다.
이 파일이 있는 폴더(실습 폴더)에서 아래 목표 상태를 만들고, `check_setup.py`가 「실패 0」을 낼 때까지 고친다. 명령은 이 PC의 OS와 셸에 맞게 쓴다.
중간 설명과 마지막 보고는 한국어로 쓴다.

## 목표 상태

| 실습 환경 | 폴더 | 만들 것 | 확인 |
|---|---|---|---|
| module | `module/app` | 가상환경 `.venv` → `requirements.txt` 설치(먼저 `--no-index --find-links ../wheels`로, 안 되면 온라인) → `manage.py migrate` → `manage.py seed --size large` | 데이터 해시(DB 데이터 전체를 정해진 순서로 줄여 계산한 12자리 값 — `check_setup.py`가 계산한다) `c9df21e765bd` · 포트 8001이 비어 있음 |
| 레거시 현대화(modernize) | `modernize` | `modernize/setup.md`의 「목표 상태」 표 전부(도구 · 원본 앱 · 데이터 · 저장소 · OS) | 원본 앱 서버의 첫 화면 응답 200 · 「OS 무변경」 |

- module은 가상환경을 활성화하지 않는다. 가상환경의 Python을 직접 부른다: Windows `.venv\Scripts\python.exe`, macOS · Linux `.venv/bin/python`.
- module 명령은 `module/app` 안에서, modernize 명령은 `modernize` 안에서 실행한다.
- 설치 중에는 서버를 켜지 않는다. 포트 8001은 수업 때 module 서버가 쓰고, 점검은 그 포트가 비어 있는지 본다.

## 순서

0. 설치 전 점검: `<python> check_setup.py --before`(Windows는 `py`나 `python`, macOS · Linux는 `python3`).
   실패나 주의가 경로 문제이면 아래처럼 **제안하고 사람에게 묻는다**. 길이 · 동기화 폴더: 실습 폴더를 짧은 경로(Windows `%USERPROFILE%\lab`, macOS · Linux `~/lab`)로 옮기자. 압축이 덜 풀림: 그 짧은 경로에 `lab.zip`을 새로 풀자(폴더를 옮겨도 빠진 파일은 생기지 않는다). 하기로 하면 VS Code와 Claude를 닫고 옮기거나 새로 푼 뒤, 그 폴더를 다시 열어 Claude에게 이 설치를 다시 맡기라고 안내한 뒤 멈춘다.
1. Python 3.12 이상 찾기: Windows `py -3.13` → `py -3.12` → `python`, macOS · Linux `python3.13` → `python3.12` → `python3`. `--version`이 3.12 이상인 첫 번째로 module 가상환경을 만든다. 없으면 멈추고 설치를 사람에게 묻는다.
2. module 설치(위 표).
3. module git: Windows면 `module/app`에만 `git config core.longpaths true`. `git config user.name`이 어디에도 없으면 `module/app`에만 `git config user.name 참여자` · `git config user.email participant@example.invalid`.
4. modernize 설치: `modernize/setup.md`를 읽고 그 「순서」 0~6을 그대로 한다. 그 파일의 「해도 되는 것 · 하지 말 것 · 멈출 때」도 따른다.
   - 2 · 3단계(module)를 끝낸 뒤에 시작한다. modernize의 0단계가 설치 전 OS 상태를 적고 마지막 점검이 그것과 비교하므로, module 설치가 그 뒤에 일어나면 「OS 무변경」이 실패한다.
   - 그 파일의 명령은 `modernize` 폴더에서 실행한다(예: `cd modernize` 뒤 `py -3.12 setup/bootstrap.py tools`). 그 파일의 「키트 폴더」 · 「키트 루트」는 `modernize` 폴더다. 경로 문제로 옮기자고 할 때는 `modernize`만이 아니라 실습 폴더(`lab`) 전체를 옮기자고 제안한다.
   - 그 파일의 「마지막 보고」는 쓰지 않는다. 이 파일의 「마지막 보고」를 쓴다.
5. 점검: 실습 폴더에서 `<python> check_setup.py`. module 줄과 `modernize · ` 줄(modernize의 점검 `modernize/setup/check_setup.py`를 불러 함께 센다)이 함께 나온다. `[실패]` 줄의 「→」 뒤 방법대로 고치고 다시 점검한다. `modernize · ` 줄의 「→ `bootstrap.py <단계>`」는 `modernize` 폴더에서 `<python> setup/bootstrap.py <단계>`를 실행한다는 뜻이다.

## 해도 되는 것

- Python 실행 파일 고르기, 명령을 이 OS · 셸의 표기로 바꿔 쓰기
- pip의 프록시 · 인증서 옵션(`--proxy` · `--trusted-host` · `--cert`)
- 인터넷이 막혔을 때 module을 `--no-index --find-links ../wheels`로 설치
- `modernize/setup.md`의 「해도 되는 것」

## 하지 말 것

- 앱 코드 · `requirements.txt` · 버전 · seed · `modernize/setup/` 파일 고치기, 커밋 · 태그, 이 실습 폴더 밖의 파일 바꾸기
- 먼저 사람에게 묻는다: Python 설치, 전역 설정(전역 git 설정 · 환경 변수 · 레지스트리), 관리자 권한이 필요한 명령(예: `sudo apt install python3.12-venv`), 오프라인 묶음이 필요할 때

## 멈출 때

- module 데이터 해시가 점검의 「→」 방법(`manage.py seed --size large`)으로 한 번 다시 만든 뒤에도 위 값과 다르다
- `modernize/setup.md`의 「멈출 때」에 해당한다
- 같은 실패가 세 번 되풀이된다

멈추면 한 일과 실패한 명령 · 출력 끝부분을 보고한다. 점검의 `[실패]` · `[주의]` 줄은 「→」 뒤까지 그대로 붙인다.

## 마지막 보고

표 하나(항목 | 결과): OS · Python(명령과 버전) · module(데이터 해시) · git(longpaths · 사용자) · modernize(키트 Python 두 벌 · 원본 앱 버전 · 작업본 DB · 원본 앱 서버 · OS 무변경) · 점검(`check_setup.py`의 마지막 줄 그대로). 점검에 `[실패]` · `[주의]` 줄이 있으면 표 아래에 그 줄을 「→」 뒤까지 그대로 붙인다.
그 아래 한 줄(점검의 마지막 줄이 「실패 0」일 때만): 「다음: 이 Claude를 끝낸다(`/exit`). 같은 터미널에서 `cd module/app` → `claude`(레거시 현대화 챌린지의 Claude는 오후에 `modernize/bakerydemo`에서 켠다 — 교안 묶음의 챌린지 교안 `modernize-챌린지.html`이 알려 준다)」
실패가 남았으면 「다음:」 줄을 쓰지 않는다. 「→」 뒤가 사람에게 묻는 것이면 그 물음을 쓰고, 아니면 「멈출 때」대로 보고한다.
