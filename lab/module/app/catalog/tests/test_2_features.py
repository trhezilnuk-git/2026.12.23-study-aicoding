"""문제 2 회귀 테스트: 회원가의 지킬 기능(harness/CONTRACT-2.md). 고치기 전후 모두 통과해야 한다.

골드 4,350원의 장바구니 단가는 지금 알려진 버그라 여기서 보지 않는다(test_2_problem.py의 C1).
"""

import re

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from catalog.tests.pages import read_rows
from catalog.tests.pricing_flow import _rows, _text, screen_prices, set_tier


def make_priced(price):
    return make_product(f"빵{price}", make_category(f"종류{price}"), price=price).slug


class PriceTests(TestCase):
    # 기능: 일반 등급에는 모든 화면에서 정가가 보인다 (P1) · F-PRICING-001 · T-PRICING-001-FUNC-001
    def test_p1_basic_tier_sees_list_price(self):
        rows = [  # Given: 데이터셋 한 줄 = 한 행
            (4350, "basic", 1, {"list": "4,350원", "detail": "4,350원", "cart_unit": "4,350원", "order_unit": "4,350원"}),
            (4350, "gold", 1, {"list": "3,910원", "detail": "3,910원", "order_unit": "3,910원"}),
            (2995, "basic", 3, {"list": "2,995원", "detail": "2,995원", "cart_unit": "2,995원", "order_unit": "2,995원",
                                "cart_line": "8,985원", "cart_total": "8,985원", "order_total": "8,985원", "banner": ""}),
        ]
        slugs = {price: make_priced(price) for price in (4350, 2995)}
        for price, tier, quantity, expected in rows:
            with self.subTest(price=price, tier=tier):
                seen = screen_prices(self.client, slugs[price], quantity=quantity, tier=tier)  # When
                self.assertEqual({key: seen[key] for key in expected}, expected)  # Then

    # 기능: 골드 회원가는 정가에서 할인율만큼 깎고 10원 미만을 버린 값이다 (P2) · F-PRICING-002 · T-PRICING-002-FUNC-001
    def test_p2_gold_price_floors_to_10won(self):
        rows = [  # Given
            (4350, "3,910원", ("list", "detail", "order_unit")),
            (5000, "4,500원", ("list", "detail", "cart_unit", "order_unit")),
        ]
        for price, expected, screens in rows:
            with self.subTest(price=price):
                seen = screen_prices(self.client, make_priced(price), tier="gold")  # When
                self.assertEqual({key: seen[key] for key in screens}, dict.fromkeys(screens, expected))  # Then

    # 기능: 줄 금액은 단가 × 수량이고, 합계는 줄 금액을 더한 값이다 (P3) · F-PRICING-003 · T-PRICING-003-FUNC-001
    def test_p3_line_and_total_amounts(self):
        walnut, plain = make_priced(4350), make_priced(5000)  # Given: 회원가 3,910원 · 4,500원
        rows = [
            ([(walnut, 2)], {walnut: "7,820원"}, "7,820원"),
            ([(walnut, 2), (plain, 1)], {walnut: "7,820원", plain: "4,500원"}, "12,320원"),
        ]
        for items, lines, total in rows:
            with self.subTest(total=total):
                set_tier(self.client, "gold")
                for slug, quantity in items:
                    self.client.post(f"/cart/add/{slug}/", {"quantity": quantity})
                page = self.client.post("/order/", follow=True).content.decode("utf-8")  # When
                seen = {row["slug"]: row["line_total"] for row in _rows(page, "data-line")}
                self.assertEqual((seen, _text(page, "order-total")), (lines, total))  # Then

    # 기능: 골드 등급을 고르면 회원가 칸이 보이고, 일반 등급에는 없다 (C5) · F-PRICING-008 · T-PRICING-008-FUNC-002
    def test_c5_member_price_column_only_for_gold(self):
        make_priced(4350)  # Given
        for tier, expected in [("basic", None), ("gold", "3,910원")]:
            with self.subTest(tier=tier):
                set_tier(self.client, tier)
                row = read_rows(self.client.get("/products/").content)[0]  # When
                self.assertEqual(row.get("member_price"), expected)  # Then


class HeaderTests(TestCase):
    def page(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        return response.content.decode("utf-8")

    def selected_tier(self):
        return re.findall(r"<option value=\"(?:basic|gold)\"\s+selected>([^<]+)</option>", self.page("/products/"))

    # 기능: 헤더 배너의 할인율은 실제로 적용하는 할인율과 같다 (P4) · F-PRICING-004 · T-PRICING-004-FUNC-001
    def test_p4_banner_shows_applied_rate(self):
        set_tier(self.client, "gold")  # Given: 설정 10%인 골드 등급
        for url in ["/products/", "/reservations/new/"]:
            with self.subTest(url=url):
                html = self.page(url)  # When
                self.assertEqual(_text(html, "member-banner"), "골드 회원 10% 할인")  # Then

    # 기능: 머리글의 등급 선택에는 지금 등급이 골라져 있다 (P6) · F-PRICING-010 · T-PRICING-010-FUNC-001
    def test_p6_tier_select_shows_current_tier(self):
        for tier, expected in [(None, "일반"), ("gold", "골드")]:  # Given: 처음 접속 → 골드 적용
            with self.subTest(tier=tier):
                if tier:
                    set_tier(self.client, tier)
                selected = self.selected_tier()  # When
                self.assertEqual(selected, [expected])  # Then

    # 기능: 장바구니 제목에는 지금 등급 이름이 보인다 (P7) · F-PRICING-011 · T-PRICING-011-FUNC-001
    def test_p7_cart_title_shows_tier_name(self):
        for tier, expected in [("basic", "(일반 회원)"), ("gold", "(골드 회원)")]:  # Given
            with self.subTest(tier=tier):
                set_tier(self.client, tier)
                html = self.page("/cart/")  # When
                self.assertIn(expected, html)  # Then

    # 기능: 머리글의 장바구니 링크에는 담은 수량이 보인다 (P8) · F-PRICING-012 · T-PRICING-012-FUNC-001
    def test_p8_nav_cart_shows_quantity(self):
        slug = make_priced(4350)  # Given
        for added, expected in [(0, "장바구니 (0)"), (2, "장바구니 (2)")]:
            with self.subTest(added=added):
                if added:
                    self.client.post(f"/cart/add/{slug}/", {"quantity": added})
                html = self.page("/products/")  # When
                self.assertEqual(_text(html, "nav-cart"), expected)  # Then


class OrderTests(TestCase):
    # 기능: 주문하면 장바구니가 빈다 (P5) · F-PRICING-009 · T-PRICING-009-FUNC-001
    def test_p5_order_empties_cart(self):
        slug = make_priced(4350)  # Given
        self.client.post(f"/cart/add/{slug}/", {"quantity": 1})
        self.client.post("/order/")  # When
        html = self.client.get("/cart/").content.decode("utf-8")
        self.assertEqual(_text(html, "cart-empty"), "장바구니가 비어 있습니다.")  # Then
