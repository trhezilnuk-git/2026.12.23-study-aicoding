# 기능 매핑 — 기능 · 코드 · 테스트

바뀐 파일에서 돌릴 테스트를 고르는 표다. 고르는 법과 고쳐 적는 법은 `CLAUDE.md` 「공통 규칙」, ID는 「이름 규칙」의 「ID 규칙」에 있다.

- 「공용」 = 모든 화면이 실행하는 파일이다. 아래 「공용 파일」 목록과 「코드」 칸에 표시한다.
- 「테스트」 칸의 라벨은 `manage.py test`에 그대로 붙인다. 「기능」 칸은 테스트 바로 위 주석의 기능 이름과 같은 말이다.
- 문제 2 행은 고친 뒤 코드 기준이다. `catalog/templatetags/member.py:discount_rate`는 컨텍스트 프로세서가 불러 모든 화면이 실행한다(F-PRICING-001~007).

## 공용 파일

`catalog/templatetags/member.py`(공용) · `bakery/settings.py`(공용) · `bakery/urls.py`(공용) · `bakery/diagnostics.py`(공용) · `catalog/urls.py`(공용) · `catalog/models.py`(공용) · `catalog/context_processors.py`(공용) · `templates/base.html`(공용) · `templates/partials/header_extra.html`(공용) · `templates/partials/nav_extra.html`(공용)

## 매핑

| 기능 ID | 기능 | 코드(파일:함수) | 테스트(ID → 이름) | 검증 기준 번호 |
|---|---|---|---|---|
| F-CATALOG-001 | 판매 중인 상품만 목록에 보인다 | `catalog/views.py:product_list` · `templates/catalog/product_list.html` | T-CATALOG-001-FUNC-001 → `catalog.tests.test_1_features.VisibleProductTests.test_r1_inactive_product_is_hidden` | R1 |
| F-CATALOG-002 | 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다 | `catalog/views.py:product_list` | T-CATALOG-002-FUNC-001 → `catalog.tests.test_1_features.VisibleProductTests.test_r2_ordered_by_category_then_name` | R2 |
| F-CATALOG-003 | 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다 | `catalog/models.py:Product.ingredient_names`(공용) · `catalog/views.py:product_list` | T-CATALOG-003-FUNC-001 → `catalog.tests.test_1_features.IngredientTests.test_r3_three_ingredients_boundary` | R3 |
| F-CATALOG-004 | 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다 | `catalog/models.py:Product.stock_total`(공용) · `catalog/views.py:product_list` | T-CATALOG-004-FUNC-001 → `catalog.tests.test_1_features.StockTests.test_r4_only_open_stores_are_summed` | R4 |
| F-CATALOG-005 | 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다 | `catalog/models.py:Product.rating_summary`(공용) · `catalog/views.py:product_list` · `catalog/shop_views.py:product_detail` · `templates/catalog/product_detail.html` | T-CATALOG-005-FUNC-001 → `catalog.tests.test_1_features.RatingTests.test_r5_rating_in_list` · T-CATALOG-005-FUNC-002 → `catalog.tests.test_1_features.RatingTests.test_r5_rating_in_detail` | R5 |
| F-CATALOG-006 | 상품명을 누르면 그 상품의 상세 화면으로 간다 | `templates/catalog/product_list.html` · `catalog/urls.py`(공용) | T-CATALOG-006-FUNC-001 → `catalog.tests.test_1_features.VisibleProductTests.test_r6_name_links_to_detail` | R6 |
| F-CATALOG-007 | 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다 | `catalog/views.py:product_list` · `catalog/models.py:Product.stock_total`(공용) · `catalog/models.py:Product.rating_summary`(공용) | T-CATALOG-007-FUNC-001 → `catalog.tests.test_1_features.FreshnessTests.test_r7_stock_change_shows_on_next_request` · T-CATALOG-007-FUNC-002 → `catalog.tests.test_1_features.FreshnessTests.test_r7_review_change_shows_on_next_request` | R7 |
| F-CATALOG-008 | 종류를 고르면 그 종류의 상품만 보이고, 없는 종류 주소는 404다 | `catalog/views.py:product_list` | T-CATALOG-008-FUNC-001 → `catalog.tests.test_1_features.NewFeatureTests.test_c1_category_filter` | C1 |
| F-CATALOG-009 | 상품 수는 목록의 줄 수와 같고, 상품이 없으면 안내 문구가 보인다 | `catalog/views.py:product_list` · `templates/catalog/product_list.html` | T-CATALOG-009-FUNC-001 → `catalog.tests.test_1_features.NewFeatureTests.test_c2_count_and_empty_message` | C2 |
| F-CATALOG-010 | 종류 칸에는 그 상품의 종류 이름이 보인다 | `catalog/views.py:product_list` · `templates/catalog/product_list.html` | T-CATALOG-010-FUNC-001 → `catalog.tests.test_1_features.NewFeatureTests.test_c3_category_name` | C3 |
| F-CATALOG-011 | 정가 칸은 세 자리마다 쉼표를 찍고 「원」을 붙여 보인다 | `catalog/templatetags/member.py:won` · `templates/catalog/product_list.html` | T-CATALOG-011-FUNC-001 → `catalog.tests.test_1_features.NewFeatureTests.test_c4_price_format` | C4 |
| F-CATALOG-012 | 목록을 여는 쿼리 수가 상품 수와 무관하다 | `catalog/views.py:product_list` · `catalog/models.py:Product`(공용) | T-CATALOG-012-REG-001 → `catalog.tests.test_1_problem.ProductListQueryCountTests.test_g1_query_count_does_not_grow` | G1 |
| F-PRICING-008 | 골드 등급을 고르면 회원가 칸이 보이고, 일반 등급에는 없다 | `catalog/templatetags/member.py:member_price` · `catalog/shop_views.py:set_tier` · `templates/catalog/product_list.html` · `catalog/context_processors.py:member`(공용) | T-PRICING-008-FUNC-001 → `catalog.tests.test_1_features.NewFeatureTests.test_c5_member_price_column` · T-PRICING-008-FUNC-002 → `catalog.tests.test_2_features.PriceTests.test_c5_member_price_column_only_for_gold` | C5 |
| F-PRICING-001 | 일반 등급에는 모든 화면에서 정가가 보인다 | `catalog/shop_views.py:product_detail` · `catalog/shop_views.py:cart_view` · `catalog/shop_views.py:order_create` · `catalog/context_processors.py:member`(공용) · `templates/catalog/product_list.html` | T-PRICING-001-FUNC-001 → `catalog.tests.test_2_features.PriceTests.test_p1_basic_tier_sees_list_price` | P1 |
| F-PRICING-002 | 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다 | `catalog/templatetags/member.py:member_price` · `catalog/shop_views.py:product_detail` · `catalog/shop_views.py:cart_view` · `catalog/shop_views.py:order_create` | T-PRICING-002-FUNC-001 → `catalog.tests.test_2_features.PriceTests.test_p2_gold_price_floors_to_10won` | P2 |
| F-PRICING-003 | 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 | `catalog/shop_views.py:cart_view` · `catalog/shop_views.py:order_create` · `templates/catalog/cart.html` · `templates/catalog/order_complete.html` | T-PRICING-003-FUNC-001 → `catalog.tests.test_2_features.PriceTests.test_p3_line_and_total_amounts` | P3 |
| F-PRICING-004 | 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다 | `templates/partials/header_extra.html`(공용) · `catalog/context_processors.py:member`(공용) | T-PRICING-004-FUNC-001 → `catalog.tests.test_2_features.HeaderTests.test_p4_banner_shows_applied_rate` | P4 |
| F-PRICING-005 | 장바구니 단가도 상세 화면의 회원가와 같다 | `catalog/shop_views.py:cart_view` · `catalog/shop_views.py:product_detail` | T-PRICING-005-REG-001 → `catalog.tests.test_2_problem.MemberPriceScreenTests.test_c1_cart_price_matches_detail` | C1 |
| F-PRICING-006 | 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다 | `bakery/settings.py`(공용) · `catalog/templatetags/member.py:member_price` · `catalog/shop_views.py:product_detail` · `catalog/shop_views.py:cart_view` · `catalog/shop_views.py:order_create` · `templates/partials/header_extra.html`(공용) | T-PRICING-006-REG-001 → `catalog.tests.test_2_problem.MemberPriceScreenTests.test_g1_all_screens_follow_setting` | G1 |
| F-PRICING-007 | 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다 | `catalog/templatetags/member.py:member_price` · `catalog/shop_views.py:product_detail` · `catalog/shop_views.py:cart_view` · `catalog/shop_views.py:order_create` · `templates/partials/header_extra.html`(공용) | T-PRICING-007-REG-001 → `catalog.tests.test_2_problem.MemberPriceSourceTests.test_g2_rate_is_read_in_one_place` | G2 |
| F-PRICING-009 | 주문하면 장바구니가 빈다 | `catalog/shop_views.py:order_create` | T-PRICING-009-FUNC-001 → `catalog.tests.test_2_features.OrderTests.test_p5_order_empties_cart` | P5 |
| F-PRICING-010 | 머리글의 등급 선택에는 지금 등급이 골라져 있다 | `catalog/context_processors.py:member`(공용) · `templates/partials/header_extra.html`(공용) | T-PRICING-010-FUNC-001 → `catalog.tests.test_2_features.HeaderTests.test_p6_tier_select_shows_current_tier` | P6 |
| F-PRICING-011 | 장바구니 제목에는 지금 등급 이름이 보인다 | `catalog/context_processors.py:member`(공용) · `catalog/shop_views.py:cart_view` · `templates/catalog/cart.html` | T-PRICING-011-FUNC-001 → `catalog.tests.test_2_features.HeaderTests.test_p7_cart_title_shows_tier_name` | P7 |
| F-PRICING-012 | 머리글의 장바구니 링크에는 담은 수량이 보인다 | `catalog/context_processors.py:member`(공용) · `templates/partials/nav_extra.html`(공용) · `templates/base.html`(공용) | T-PRICING-012-FUNC-001 → `catalog.tests.test_2_features.HeaderTests.test_p8_nav_cart_shows_quantity` | P8 |
| F-PICKUP-010 | 받은 예약은 「예약 현황」 표에 날짜별 합계로 쌓인다 | `reservations/views.py:reservation_new` · `reservations/status.py:daily_status` · `templates/reservations/_status.html` | T-PICKUP-010-FUNC-001 → `reservations.tests.test_3_features.ReservationStatusTests.test_stat_daily_total_accumulates` | STAT |
| F-PICKUP-001 | 규칙을 모두 지킨 예약은 받고, 예약 1건과 매장 알림 1건을 저장한다 | `reservations/views.py:reservation_new` · `templates/reservations/done.html` | T-PICKUP-001-FUNC-001 → `reservations.tests.test_3_features.ReservationAcceptTests.test_ok_saves_reservation_and_notification` | OK |
| F-PICKUP-002 | 픽업 시각은 영업시간 안, 마감 30분 전까지만 받는다 | `reservations/views.py:reservation_new` | T-PICKUP-002-FUNC-001 → `reservations.tests.test_3_features.PickupRuleTests.test_rp2_business_hours_boundaries` | RP2 |
| F-PICKUP-003 | 픽업은 지금부터 2시간 뒤부터 받는다 | `reservations/views.py:reservation_new` | T-PICKUP-003-FUNC-001 → `reservations.tests.test_3_features.PickupRuleTests.test_rp3_lead_time_boundary` | RP3 |
| F-PICKUP-004 | 픽업 날짜는 오늘부터 7일 이내만 받는다 | `reservations/views.py:reservation_new` | T-PICKUP-004-FUNC-001 → `reservations.tests.test_3_features.PickupRuleTests.test_rp4_date_range_boundary` | RP4 |
| F-PICKUP-005 | 한 번에 1~10개만 받는다 | `reservations/views.py:reservation_new` | T-PICKUP-005-FUNC-001 → `reservations.tests.test_3_features.PickupRuleTests.test_rp5_quantity_boundaries` | RP5 |
| F-PICKUP-006 | 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내하고 거절한다 | `reservations/views.py:reservation_new` | T-PICKUP-006-FUNC-001 → `reservations.tests.test_3_features.PickupRuleTests.test_rp6_same_time_over_daily_limit` | RP6 |
| F-PICKUP-007 | 여러 규칙을 함께 어기면 우선순위가 가장 높은 안내 하나만 보인다 | `reservations/views.py:reservation_new` | T-PICKUP-007-FUNC-001 → `reservations.tests.test_3_features.PickupRuleTests.test_prio_first_broken_rule_only` | PRIO |
| F-PICKUP-008 | 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다 | `reservations/views.py:reservation_new` · `reservations/models.py:PickupSetting` | T-PICKUP-008-REG-001 → `reservations.tests.test_3_problem.ClosedWeekdayTests.test_c1_closed_weekday` | C1 |
| F-PICKUP-009 | 하루 한도는 시각이 달라도 그날 합계로 센다 | `reservations/views.py:reservation_new` · `reservations/models.py:DailyCapacity` | T-PICKUP-009-REG-001 → `reservations.tests.test_3_problem.DailyLimitTests.test_c2_daily_limit_counts_whole_day` | C2 |
