# 문제 3 원인 분석 — 받으면 안 되는 픽업 예약이 들어온다

되풀이 명령: `.venv/bin/python harness/measure.py 3 --label analysis` — 규칙과 같은 경우 2/5 (월요일 접수 · 일요일 거절 · 같은 날 다른 시각 10 + 3 접수)

## 원인
1. 휴무 요일(RP1): `reservations/views.py:51`이 `int(pickup_date.strftime("%w"))`(0=일 … 6=토)를 `closed_weekday`(0=월 … 6=일, `reservations/models.py:14`)와 비교한다.
2. 하루 한도(RP6): `reservations/views.py:66`이 `pickup_at=pickup_at`으로 날짜와 시각이 모두 같은 예약만 더한다.

## 세 결과가 코드에서 나오는 계산 (본점 closed_weekday=0, 호두 깜빠뉴 한도 12)
| 본 것 | 계산 | 결과 |
|---|---|---|
| 12-28(월) 11:00, 2개 | `%w` = 1, 1 == 0 거짓 → 휴무 통과, 영업시간 · 2시간 · 한도도 통과 | 예약 완료 |
| 12-27(일) 11:00, 2개 | `%w` = 0, 0 == 0 참 → `WEEKDAYS[0]` = "월" | 「선택한 날(월요일)은 본점 휴무일입니다.」 |
| 12-24(목) 11:00 10개, 이어서 12:00 10개 | 둘째의 `already` = 12:00 정각 예약 합 = 0, 0 + 10 > 12 거짓 | 둘 다 예약 완료, 합계 20 |

「예약 현황」 표는 `status.py:25-26`에서 날짜로 묶으므로 20/12 「한도 초과」가 보인다(코드로 확인, 화면은 열지 않음). 접수 판단과 표의 집계 기준이 다르다.

## 한 원인인가
아니다. 두 원인이다. 51줄은 예약 데이터를 읽지 않고, 66줄은 요일을 읽지 않는다. 하나를 고쳐도 다른 증상은 남는다. 공통점은 같은 함수 `reservation_new` 안에 있다는 것뿐이다.

검토한 다른 가설
- 매장 휴무 설정 데이터가 틀림: 아니다. `reservations/seeding.py`의 본점은 0(월)이다.
- UTC 변환으로 날짜가 밀림: 아니다. 휴무 판단은 입력한 날짜(`pickup_date`)를 그대로 쓴다.
- 한도 행을 못 찾아 기본값 20을 씀: 아니다. 사람이 본 20개는 한도 12에서도 `already`=0이면 나온다. 재현의 「10 + 2 접수」는 맞는 결과지만 `already`=0이라 우연히 맞는다.

## 고칠 방법 비교
| | A. 두 줄 수정 (추천) | B. 하루 합계를 공용 함수로 빼서 접수와 「예약 현황」이 함께 쓰기 |
|---|---|---|
| 내용 | `views.py:51` → `pickup_date.weekday()`, `views.py:66` → `pickup_at__date=pickup_date` | 요일은 A와 같고, 날짜별 합계 함수를 만들어 `views.py`와 `status.py`가 호출 |
| 수정 파일 | `reservations/views.py` | `reservations/views.py`, `reservations/status.py` |
| 장점 | 가장 작다. 순서 · 문구 · 표시 코드 그대로 | 판단과 표시의 집계 기준이 한 곳 |
| 단점 | 집계 기준이 두 곳에 남는다 | 정상 동작하는 현황 표까지 건드려 영향 범위가 커진다 |

`pickup_at__date`는 현재 시간대(`TIME_ZONE = "Asia/Seoul"`, `USE_TZ = True`, `bakery/settings.py:59,61`) 날짜로 비교하므로 UTC 저장에도 서울 날짜 기준이다.

## 수정 파일
`reservations/views.py`

## 건드리지 않을 파일
`reservations/models.py` · `reservations/status.py` · `reservations/seeding.py` · `bakery/settings.py` · `templates/reservations/`

## 함께 영향받는 화면
`reservation_new`를 쓰는 곳은 `/reservations/new/`뿐이다(`reservations/urls.py:8`). 접수 결과와 아래 「예약 현황」 누적이 달라진다.

## 영향을 받는 기능
C1, C2, RP2, RP3, RP4, RP5, PRIO, RP6, OK(저장 · 알림), 「예약 현황」 표 누적(새 기능).

## 참고
- 휴무 판단은 모든 매장에 적용된다. 지금 코드에서는 강남점(설정 일)은 토요일을, 판교점(설정 화)은 월요일을, 일산점(설정 수)은 화요일을 거절한다(코드와 seed 값으로 계산, 측정 안 함). 같은 한 줄로 고쳐진다.
- 이미 잘못 저장된 예약은 코드를 고쳐도 남는다.
- 추측: 동시에 들어온 두 요청은 합계 확인과 저장 사이에 잠금이 없어 한도를 넘길 수 있다. 확인하지 않았고 이번 증상(순차 입력)의 원인은 아니다.

## 체크리스트(`notes/keep-3.md`)에 없는 기능
OK, RP3, RP4, RP5, RP6, PRIO, 「예약 현황」 표 누적. 지금은 RP2만 있다. C1 · C2는 이번에 고칠 문제라 적지 않는다.
