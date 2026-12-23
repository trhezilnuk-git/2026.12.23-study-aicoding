"""문제 1 회귀 테스트: 상품 목록의 지킬 기능(harness/CONTRACT-1.md). 고치기 전후 모두 통과해야 한다."""

import re

from django.test import TestCase

from catalog.models import Review, Stock
from catalog.tests.factories import make_category, make_product, make_store
from catalog.tests.pages import by_name, names, read_rows


class ListTestCase(TestCase):
    def setUp(self):
        self.cake = make_category("케이크", "cake", display_order=1)

    def page(self, url="/products/"):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        return response.content.decode("utf-8")

    def rows(self, url="/products/"):
        return read_rows(self.page(url))

    def cells(self, column):
        return {name: row[column] for name, row in by_name(self.rows()).items()}

    def detail_rating(self, product):
        html = self.page(f"/products/{product.slug}/")
        found = re.search(r"<h2>리뷰\s*<span[^>]*>(.*?)</span>", html, re.S)
        return " ".join(found.group(1).split())


class VisibleProductTests(ListTestCase):
    # 판매 중인 상품만 목록에 보인다
    def test_r1_inactive_product_is_hidden(self):
        for name in ["가", "나", "다"]:
            make_product(name, self.cake)
        make_product("라", self.cake, is_active=False)
        self.assertEqual(names(self.rows()), ["가", "나", "다"])

    # 종류 순서대로, 같은 종류 안에서는 상품명 가나다순으로 나열한다
    def test_r2_ordered_by_category_then_name(self):
        bread = make_category("식빵", "bread", display_order=2)
        make_product("우유 식빵", bread)
        make_product("호두 롤", self.cake)
        make_product("녹차 롤", self.cake)
        self.assertEqual(names(self.rows()), ["녹차 롤", "호두 롤", "우유 식빵"])

    # 상품명을 누르면 그 상품의 상세 화면으로 간다
    def test_r6_name_links_to_detail(self):
        make_product("가", self.cake, slug="cake-001")
        make_product("나", self.cake, slug="cake-002")
        self.assertEqual(self.cells("href"), {"가": "/products/cake-001/", "나": "/products/cake-002/"})


class IngredientTests(ListTestCase):
    # 주요 재료는 가나다순 3개까지 보이고, 더 있으면 「외 N개」로 줄인다
    def test_r3_three_ingredients_boundary(self):
        make_product("없음", self.cake)
        make_product("셋", self.cake, ingredients=["호두", "버터", "밀가루"])
        make_product("넷", self.cake, ingredients=["호두", "버터", "밀가루", "설탕"])
        make_product("다섯", self.cake, ingredients=["호두", "버터", "밀가루", "설탕", "달걀"])
        self.assertEqual(
            self.cells("ingredients"),
            {
                "없음": "",
                "셋": "밀가루, 버터, 호두",
                "넷": "밀가루, 버터, 설탕 외 1개",
                "다섯": "달걀, 밀가루, 버터 외 2개",
            },
        )


class StockTests(ListTestCase):
    # 재고는 영업 중인 매장만 더하고, 0이면 「품절」로 보인다
    def test_r4_only_open_stores_are_summed(self):
        main, gangnam = make_store("본점"), make_store("강남점")
        closed = make_store("수원점", is_open=False)
        make_product("합산", self.cake, stocks=[(main, 3), (gangnam, 4), (closed, 10)], reviews=[4, 5, 3])
        make_product("영업 0", self.cake, stocks=[(main, 0), (closed, 5)])
        make_product("휴업만", self.cake, stocks=[(closed, 5)])
        make_product("하나", self.cake, stocks=[(main, 1)])
        self.assertEqual(self.cells("stock"), {"합산": "7개", "영업 0": "품절", "휴업만": "품절", "하나": "1개"})


class RatingTests(ListTestCase):
    def setUp(self):
        super().setUp()
        self.products = {
            "반올림": make_product("반올림", self.cake, reviews=[4, 4, 5, 4, (1, True)]),
            "없음": make_product("없음", self.cake),
            "하나": make_product("하나", self.cake, reviews=[5]),
            "숨김만": make_product("숨김만", self.cake, reviews=[(5, True)]),
        }
        self.expected = {"반올림": "4.3 (4)", "없음": "리뷰 없음", "하나": "5.0 (1)", "숨김만": "리뷰 없음"}

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_rating_in_list(self):
        self.assertEqual(self.cells("rating"), self.expected)

    # 별점은 숨김 리뷰를 뺀 평균과 리뷰 수로 보이고, 없으면 「리뷰 없음」이다
    def test_r5_rating_in_detail(self):
        shown = {name: self.detail_rating(product) for name, product in self.products.items()}
        self.assertEqual(shown, self.expected)


class FreshnessTests(ListTestCase):
    # 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다
    def test_r7_stock_change_shows_on_next_request(self):
        main, gangnam = make_store("본점"), make_store("강남점")
        product = make_product("가", self.cake, stocks=[(main, 3), (gangnam, 4)])
        self.assertEqual(self.cells("stock"), {"가": "7개"})
        Stock.objects.filter(product=product, store=main).update(quantity=8)
        self.assertEqual(self.cells("stock"), {"가": "12개"})

    # 재고 · 리뷰를 바꾸면 다음 요청에 바로 보인다
    def test_r7_review_change_shows_on_next_request(self):
        product = make_product("가", self.cake, reviews=[4])
        self.assertEqual(self.cells("rating"), {"가": "4.0 (1)"})
        Review.objects.create(product=product, rating=5)
        self.assertEqual(self.cells("rating"), {"가": "4.5 (2)"})


class NewFeatureTests(ListTestCase):
    def row_count(self, html):
        return re.search(r'id="row-count">(.*?)</span>', html).group(1)

    # 종류를 고르면 그 종류의 상품만 보이고, 없는 종류 주소는 404다
    def test_c1_category_filter(self):
        bread = make_category("식빵", "bread", display_order=2)
        make_product("가", self.cake)
        make_product("나", self.cake)
        make_product("다", bread)
        self.assertEqual(names(self.rows("/products/?category=cake")), ["가", "나"])
        self.assertEqual(self.client.get("/products/?category=nothing").status_code, 404)

    # 상품 수는 목록의 줄 수와 같고, 상품이 없으면 안내 문구가 보인다
    def test_c2_count_and_empty_message(self):
        empty = self.page()
        self.assertEqual(self.row_count(empty), "0개")
        self.assertIn("판매 중인 상품이 없습니다.", empty)
        for name in ["가", "나", "다"]:
            make_product(name, self.cake)
        make_product("라", self.cake, is_active=False)
        filled = self.page()
        self.assertEqual(self.row_count(filled), "3개")
        self.assertNotIn("판매 중인 상품이 없습니다.", filled)

    # 종류 칸에는 그 상품의 종류 이름이 보인다
    def test_c3_category_name(self):
        bread = make_category("식빵", "bread", display_order=2)
        make_product("가", self.cake)
        make_product("나", bread)
        self.assertEqual(self.cells("category"), {"가": "케이크", "나": "식빵"})

    # 정가 칸은 세 자리마다 쉼표를 찍고 「원」을 붙여 보인다
    def test_c4_price_format(self):
        make_product("가", self.cake, price=999)
        make_product("나", self.cake, price=1000)
        make_product("다", self.cake, price=4350)
        self.assertEqual(self.cells("price"), {"가": "999원", "나": "1,000원", "다": "4,350원"})

    # 골드 등급을 고르면 회원가 칸이 보이고, 일반 등급에는 없다
    def test_c5_member_price_column(self):
        make_product("가", self.cake, price=4350)
        make_product("나", self.cake, price=5000)
        self.assertNotIn("member_price", self.rows()[0])
        self.client.post("/member/tier/", {"tier": "gold"})
        self.assertEqual(self.cells("member_price"), {"가": "3,910원", "나": "4,500원"})
