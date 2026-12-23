"""문제 2 재현 테스트(harness/CONTRACT-2.md). 고치기 전에는 실패가 정상, 고친 뒤 통과한다."""

from django.test import SimpleTestCase, TestCase, override_settings

from catalog.tests.factories import make_category, make_product
from catalog.tests.pricing_flow import screen_prices
from harness.problems.p2_member_price import describe_follow, follow_report, source_report


class MemberPriceScreenTests(TestCase):
    def setUp(self):
        make_product("호두 깜빠뉴", make_category("식빵·하드빵"), price=4350, slug="walnut-campagne")

    # 기능: 장바구니 단가도 상세 화면의 회원가와 같다 (C1) · F-PRICING-005 · T-PRICING-005-REG-001
    def test_c1_cart_price_matches_detail(self):
        seen = screen_prices(self.client, "walnut-campagne", quantity=2, tier="gold")  # Given · When
        shown = tuple(seen[key] for key in ("cart_unit", "detail", "cart_total", "order_total"))
        self.assertEqual(shown, ("3,910원", "3,910원", "7,820원", "7,820원"))  # Then

    # 기능: 할인율 설정만 바꾸면 다섯 화면이 모두 따라간다 (G1) · F-PRICING-006 · T-PRICING-006-REG-001
    def test_g1_all_screens_follow_setting(self):
        with override_settings(MEMBER_DISCOUNT_RATES={"basic": 0, "gold": 15}):  # Given
            report = follow_report(screen_prices(self.client, "walnut-campagne", quantity=2, tier="gold"))  # When
        self.assertTrue(all(ok for ok, _ in report.values()), describe_follow(report))  # Then


class MemberPriceSourceTests(SimpleTestCase):
    # 기능: 할인율은 설정 한 곳에서만 읽고, 화면 코드에 숫자를 적지 않는다 (G2) · F-PRICING-007 · T-PRICING-007-REG-001
    def test_g2_rate_is_read_in_one_place(self):
        found = source_report()  # Given · When: 검증 기준이 소스 확인을 요구한다
        self.assertEqual((len(found["setting_reads"]), found["literals"]), (1, []), found)  # Then
