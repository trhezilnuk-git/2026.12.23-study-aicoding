# 문제 2 원인 분석 — 골드 회원 금액이 화면마다 다르다

## 되풀이할 명령
`.venv/bin/python harness/measure.py 2 --label analysis`
- 상세 3,910원 / 장바구니 단가 3,920원, 합계 7,840원 / 주문 7,820원
- 15%로 덮어쓰면 설정 반영 화면 2/5, 설정 참조 2곳, 하드코딩 3곳

## 원인
화면마다 회원가를 따로 계산한다.

| 화면 | 코드 | 계산 | 4,350원 (10%) | 15%일 때 |
|---|---|---|---|---|
| 목록 | `catalog/templatetags/member.py:16-18` | 설정, 10원 미만 버림 | 3,910 | 3,690 |
| 상세 | `catalog/shop_views.py:17-19` | 설정, 10원 미만 버림 | 3,910 | 3,690 |
| 장바구니 | `catalog/shop_views.py:70` | `Decimal(정가 × 0.9)`를 10원 단위 ROUND_HALF_UP | 3,920 | 3,920 (설정 무시) |
| 주문 | `catalog/shop_views.py:92` | `int(정가 × 0.9) // 10 * 10` | 3,910 | 3,910 (설정 무시) |
| 배너 | `templates/partials/header_extra.html:11` | 문구 「10%」 고정 | 10% | 10% (설정 무시) |

## 계산 검증
- 4,350 × 0.9 = 3915.0 → 10원 단위 반올림 3,920 (장바구니). 4,350 × 90 ÷ 100 = 3915 → 버림 3,910 (상세). 사람이 본 두 금액과 일치한다.
- db.sqlite3의 판매 중 상품 600개 중 293개에서 장바구니 계산값이 규칙값과 다르다.
- 주문 계산(10%)은 정가 1~200,000원에서 규칙값과 모두 같다. 부동소수 오차는 원인이 아니다.

## 가설 판정
1. 장바구니의 반올림: 맞음.
2. `정가 × 0.9`의 부동소수 오차: 아님 (3915.0).
3. 상세와 장바구니의 등급이 다름: 아님 (같은 세션 값을 읽음).
4. 장바구니에 옛 단가가 저장됨: 아님 (세션에는 수량만 저장, `catalog/shop_views.py:47-49`).

## 고칠 방법 비교
| 구분 | A: `member_price` 재사용 (추천) | B: 새 모듈 `catalog/pricing.py` |
|---|---|---|
| 내용 | `templatetags/member.py`에 할인율 읽기 함수를 두고, 뷰와 컨텍스트 프로세서가 import | 계산을 새 모듈로 옮기고 필터 · 뷰 · 컨텍스트 프로세서가 import |
| 파일 수 | 4 | 5 |
| 장점 | 새 파일 없음, 이미 맞게 계산하는 함수를 씀 | 업무 규칙이 템플릿 태그 밖에 놓임 |
| 단점 | 뷰가 templatetags를 import | 파일과 이동이 늘어남 |

공통 주의
- 일반 등급은 지금처럼 정가를 그대로 쓴다. `member_price`는 할인율 0에서도 10원 미만을 버리므로 뷰의 골드 분기를 남긴다(P1). 지금 seed에는 10원 단위가 아닌 정가가 없다.
- 컨텍스트 프로세서가 `settings.MEMBER_DISCOUNT_RATES`를 따로 읽으면 참조가 2곳이 되어 G2가 실패한다. 같은 함수를 거쳐야 한다.

## 수정 파일 (방법 A)
`catalog/templatetags/member.py` · `catalog/shop_views.py` · `catalog/context_processors.py` · `templates/partials/header_extra.html`

## 건드리지 않을 파일
`bakery/settings.py`, `catalog/models.py`, `catalog/views.py`, `catalog/urls.py`, `templates/base.html`, `templates/catalog/*`, `reservations/`, seed, `harness/*.py`

## 함께 영향받는 화면
상품 목록(회원가 칸), 상품 상세, 장바구니, 주문 완료(저장된 값), 머리글이 있는 모든 화면(배너, 컨텍스트 프로세서). 예약 화면(`templates/reservations/new.html` · `done.html`)도 `base.html`을 상속해 머리글 배너를 그린다.

## 영향을 받는 기능
- 일반 등급 정가 표시 (P1)
- 골드 회원가 계산 (P2): 목록, 상세, 장바구니, 주문
- 줄 금액 · 합계 (P3): 장바구니, 주문
- 헤더 배너 할인율 (P4)
- 새 기능: 골드일 때만 회원가 칸 표시(문제 1의 C5), 주문 후 장바구니 비움, 머리글의 등급 선택 표시

## 할인율을 15%로 바꿀 때 지금 코드로 고칠 곳: 4곳
1. `bakery/settings.py:69` (설정)
2. `catalog/shop_views.py:70` (장바구니)
3. `catalog/shop_views.py:92` (주문)
4. `templates/partials/header_extra.html:11` (배너)

`shop_views.py:69`, `:92`의 주석에도 「10%」가 있다(동작에는 영향 없음). 수정 뒤에는 설정 1곳이 된다(예상, 구현 전).

## 체크리스트(`notes/keep-2.md`)에 없는 기능
P2 · P3 · P4, 골드일 때만 회원가 칸 표시, 주문 후 장바구니 비움, 머리글의 등급 선택 표시. 지금은 P1만 있다.
