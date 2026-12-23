# 문제 1 상품 목록 — 원인 분석

코드는 고치지 않았다. 근거는 코드의 파일:줄과 `harness/CONTRACT-1.md` 「문제 기록」의 측정값이다.

## 1. 요청이 지나가는 길

1. `catalog/urls.py:9` `/products/` → `views.product_list`
2. `catalog/views.py:29` 상품을 `order_by("category__display_order", "name")`로 읽는다. `select_related` · `prefetch_related`가 없다.
3. `templates/catalog/product_list.html:17-28` 상품마다 종류 · 재료 · 재고 · 별점을 읽는다.
4. `catalog/models.py:51-72` 재료 · 재고 · 별점 속성이 부를 때마다 DB에 묻는다.

## 2. 원인

상품 한 줄을 그릴 때마다 쿼리 5개가 나간다(N+1).

| 상품마다 나가는 쿼리 | 근거 | 개수 |
|---|---|---|
| 종류 이름 | `product_list.html:20` + `views.py:29`에 `select_related` 없음 | 1 |
| 재료 이름 | `product_list.html:23` → `models.py:54` `order_by` | 1 |
| 영업 매장 재고 합 | `product_list.html:24` → `models.py:62` `aggregate` | 1 |
| 별점 (muted 클래스 판단) | `product_list.html:27` 첫 번째 `rating_summary` → `models.py:68` | 1 |
| 별점 (칸 글자) | `product_list.html:27` 두 번째 `rating_summary` → `models.py:68` | 1 |

고정 쿼리는 상품 목록 1개(`views.py:29`), 종류 필터 1개(`views.py:37` → `:9-13`), 종류를 고르면 종류 조회 1개(`views.py:33`)다.

| 화면 | 계산 | 계산값 | 측정값 |
|---|---|---|---|
| 케이크 | 20 × 5 + 3 | 103 | 103 |
| 식빵·하드빵 | 120 × 5 + 3 | 603 | 603 |
| 전체 | 600 × 5 + 2 | 3,002 | 3,002 |

세 화면 모두 일치한다. 시간 증가의 대부분이 이 쿼리 때문이라는 것은 추측이다(쿼리 시간과 화면 그리기 시간을 나눠 재지 않았다).

## 3. 방법 비교

| | A. 미리 불러오기 (추천) | B. 뷰에서 집계해 템플릿에 넘기기 |
|---|---|---|
| 내용 | 뷰에서 `select_related("category")` + `prefetch_related`(재료, 영업 매장 재고, 보이는 리뷰). 속성은 미리 불러온 값이 있으면 그것으로 계산 | 뷰에서 재고 · 별점을 `Subquery`로 집계해 새 이름으로 넘기고 템플릿을 고침 |
| 바꾸는 파일 | 2개: `catalog/views.py` · `catalog/models.py` | 3개: 위 2개(별점 표시 계산을 함께 쓰려면) + `product_list.html` |
| 예상 쿼리 수 (계산, 미측정) | 전체 5개, 종류 선택 6개 | 전체 3개, 종류 선택 4개 |
| 장점 | 템플릿 그대로. 표시 계산식(R3~R5)이 한 곳에 남음 | 쿼리가 더 적고 리뷰 행을 메모리에 올리지 않음 |
| 단점 | 보이는 리뷰 행을 모두 메모리에 올림 | 코드가 복잡하고, 조인 집계를 잘못 쓰면 값이 부풀 수 있음 |

추천은 A다. 바꾸는 파일이 적고, G1의 8개 이하를 만족할 것으로 계산된다.

A에서 지킬 점:

- 미리 불러온 재고 · 리뷰는 `to_attr`로 따로 담는다. 속성이 `.all()`을 그냥 쓰면 미리 불러오지 않는 상세 화면에서 숨김 리뷰가 평균에 섞인다.
- 재료는 Python에서 정렬한다. `.order_by()`를 부르면 미리 불러온 값을 쓰지 않고 다시 묻는다.
- 반올림은 지금의 `Decimal` + `ROUND_HALF_UP`을 그대로 쓴다.
- 캐시와 페이지 나누기는 쓰지 않는다(제약 1 · 2).

## 4. 영향 범위

| 바꿀 코드 | 영향을 받는 화면과 기능 |
|---|---|
| `views.py:product_list` | 상품 목록(전체 · 종류 선택): 판매 중 상품만(R1), 순서(R2), 종류 · 정가 · 회원가 칸, 상품 수 표시, 상세 링크(R6), 없는 종류 404 |
| `models.py:Product.ingredient_names` | 상품 목록의 재료 칸(R3) |
| `models.py:Product.stock_total` | 상품 목록의 재고 칸(R4, R7) |
| `models.py:Product.rating_summary` | 상품 목록의 별점 칸(R5, R7), 상품 상세의 리뷰 제목 옆 별점(`product_detail.html:21`) |

영향받지 않는 곳:

- 홈: `category_nav`(`views.py:9`)를 함께 쓰지만 고치지 않는다.
- 상품 상세의 재료 · 재고 · 리뷰 목록: `shop_views.py:24-26`에서 따로 조회한다.
- 장바구니 · 주문 · 픽업 예약: 바꿀 속성을 쓰지 않는다.

## 5. 건드리지 않을 파일

`templates/catalog/product_list.html` · `templates/catalog/product_detail.html` · `catalog/shop_views.py` · `catalog/templatetags/` · `catalog/context_processors.py` · `catalog/seeding.py` · `bakery/` · `reservations/` · `harness/`의 `.py` · `docs/`

## 6. 지킬 기능 후보

`notes/keep-1.md`에는 지금 예시(「품절」) 한 줄만 있다. 「품절」을 뺀 아래 항목은 아직 없다.

- R1 판매 중 상품만 보인다
- R2 종류 순서, 같은 종류는 상품명 가나다순
- R3 재료 3개까지와 「외 N개」 (3개와 4개 경계)
- R4 영업 매장 재고만 합산 (휴업 매장 제외)
- R5 숨김 리뷰를 뺀 별점과 「리뷰 없음」 (목록과 상세 둘 다)
- R6 상품명 상세 링크
- R7 바뀐 재고 · 리뷰가 다음 요청에 보인다
- 새 기능: 종류 · 정가 칸, 골드 회원의 회원가 칸, 상품 수 표시, 없는 종류 주소는 404
