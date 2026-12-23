"""문제 3 회귀 테스트: 픽업 예약의 지킬 기능(harness/CONTRACT-3.md). 고치기 전후 모두 통과해야 한다."""

import re

from django.test import TestCase

from catalog.tests.factories import make_category, make_product
from reservations.models import DailyCapacity, Reservation
from reservations.tests.flow import frozen_now, make_pickup_store, reserve, saved_counts

NOW = "2026-12-01 14:00"  # 화요일
DONE = "예약 완료"
MSG_QUANTITY = "한 번에 1~10개까지 예약할 수 있습니다."
MSG_DAYS = "픽업은 오늘부터 7일 이내로만 예약할 수 있습니다."
MSG_HOURS = "픽업 시각은 08:00~19:30 사이여야 합니다."
MSG_LEAD = "픽업은 지금부터 2시간 뒤부터 예약할 수 있습니다."
MSG_OVER = "선택한 날의 예약 가능 수량을 넘었습니다(남은 수량 2개)."


class PickupTestCase(TestCase):
    """본점 08:00~20:00 · 월요일 휴무, 호두 깜빠뉴. 지금 = NOW. 날짜가 없으면 12-02(수)."""

    def setUp(self):
        self.store = make_pickup_store("본점", opens=8, closes=20, closed_weekday=0)
        self.product = make_product("호두 깜빠뉴", make_category(), slug="walnut-campagne")
        clock = frozen_now(NOW)
        clock.__enter__()
        self.addCleanup(clock.__exit__, None, None, None)

    def book(self, quantity, date="2026-12-02", time="11:00"):
        return reserve(self.client, self.store, "walnut-campagne", quantity, date, time)

    def limit(self, daily_limit):
        DailyCapacity.objects.create(store=self.store, product=self.product, daily_limit=daily_limit)

    def assert_result(self, result, expected, saved_before):
        """expected = DONE이면 1건씩 늘고, 안내 문구면 그 문구만 보이고 아무것도 저장하지 않는다."""
        added = 1 if expected == DONE else 0
        if expected == DONE:
            self.assertTrue(result["ok"], result["message"])
        else:
            self.assertEqual(result["message"], expected)
        self.assertEqual(saved_counts(), {key: value + added for key, value in saved_before.items()})

    def assert_rows(self, rows):
        """rows: (수량, 날짜, 시각, 기대 결과). 행마다 예약이 없는 상태에서 시작한다."""
        for quantity, date, time, expected in rows:
            with self.subTest(date=date, time=time, quantity=quantity):
                Reservation.objects.all().delete()  # Given
                before = saved_counts()
                result = self.book(quantity, date, time)  # When
                self.assert_result(result, expected, before)  # Then


class ReservationAcceptTests(PickupTestCase):
    # 기능: 규칙을 모두 지킨 예약은 받고, 예약 1건과 매장 알림 1건을 저장한다 (OK) · F-PICKUP-001 · T-PICKUP-001-FUNC-001
    def test_ok_saves_reservation_and_notification(self):
        for quantity, message, count in [(2, "예약 완료: 확인 번호 P00001", 1), (11, MSG_QUANTITY, 0)]:
            with self.subTest(quantity=quantity):
                Reservation.objects.all().delete()  # Given
                result = self.book(quantity)  # When
                self.assertEqual(result["message"], message)  # Then
                self.assertEqual(saved_counts(), {"reservations": count, "notifications": count})


class PickupRuleTests(PickupTestCase):
    # 기능: 픽업 시각은 영업시간 안, 마감 30분 전까지만 받는다 (RP2) · F-PICKUP-002 · T-PICKUP-002-FUNC-001
    def test_rp2_business_hours_boundaries(self):
        # Given · When · Then: 데이터셋 한 줄 = 한 행
        self.assert_rows(
            [
                (1, "2026-12-02", "19:30", DONE),
                (1, "2026-12-02", "19:31", MSG_HOURS),
                (1, "2026-12-02", "08:00", DONE),
                (1, "2026-12-02", "07:59", MSG_HOURS),
            ]
        )

    # 기능: 픽업은 지금부터 2시간 뒤부터 받는다 (RP3) · F-PICKUP-003 · T-PICKUP-003-FUNC-001
    def test_rp3_lead_time_boundary(self):
        # Given · When · Then
        self.assert_rows([(1, "2026-12-01", "16:00", DONE), (1, "2026-12-01", "15:59", MSG_LEAD)])

    # 기능: 픽업 날짜는 오늘부터 7일 이내만 받는다 (RP4) · F-PICKUP-004 · T-PICKUP-004-FUNC-001
    def test_rp4_date_range_boundary(self):
        # Given · When · Then
        self.assert_rows([(1, "2026-12-08", "11:00", DONE), (1, "2026-12-09", "11:00", MSG_DAYS)])

    # 기능: 한 번에 1~10개만 받는다 (RP5) · F-PICKUP-005 · T-PICKUP-005-FUNC-001
    def test_rp5_quantity_boundaries(self):
        # Given · When · Then
        self.assert_rows(
            [
                (1, "2026-12-02", "11:00", DONE),
                (10, "2026-12-02", "11:00", DONE),
                (0, "2026-12-02", "11:00", MSG_QUANTITY),
                (11, "2026-12-02", "11:00", MSG_QUANTITY),
            ]
        )

    # 기능: 같은 시각에 몰린 예약이 하루 한도를 넘으면 남은 수량을 안내하고 거절한다 (RP6) · F-PICKUP-006 · T-PICKUP-006-FUNC-001
    def test_rp6_same_time_over_daily_limit(self):
        self.limit(12)
        for quantity, expected in [(2, DONE), (3, MSG_OVER)]:
            with self.subTest(quantity=quantity):
                Reservation.objects.all().delete()  # Given: 11:00에 10개
                self.assertTrue(self.book(10)["ok"])
                before = saved_counts()
                result = self.book(quantity)  # When
                self.assert_result(result, expected, before)  # Then

    # 기능: 여러 규칙을 함께 어기면 우선순위가 가장 높은 안내 하나만 보인다 (PRIO) · F-PICKUP-007 · T-PICKUP-007-FUNC-001
    def test_prio_first_broken_rule_only(self):
        # Given · When · Then
        self.assert_rows(
            [
                (11, "2026-12-09", "11:00", MSG_QUANTITY),
                (11, "2026-12-07", "11:00", MSG_QUANTITY),
                (1, "2026-12-14", "11:00", MSG_DAYS),
                (1, "2026-12-09", "07:00", MSG_DAYS),
                (1, "2026-12-01", "07:00", MSG_HOURS),
            ]
        )
        with self.subTest("2시간 뒤 안내가 한도 안내보다 먼저"):
            # Given: 14:00에는 15:00 픽업을 받을 수 없으므로, 오전 10:00에 화면으로 미리 받아 둔 10개
            Reservation.objects.all().delete()
            self.limit(12)
            with frozen_now("2026-12-01 10:00"):
                self.assertTrue(self.book(10, "2026-12-01", "15:00")["ok"])
            before = saved_counts()
            result = self.book(3, "2026-12-01", "15:00")  # When
            self.assert_result(result, MSG_LEAD, before)  # Then


class ReservationStatusTests(PickupTestCase):
    # 기능: 받은 예약은 「예약 현황」 표에 날짜별 합계로 쌓인다 (STAT) · F-PICKUP-010 · T-PICKUP-010-FUNC-001
    def test_stat_daily_total_accumulates(self):
        self.limit(12)  # Given
        self.assertTrue(self.book(2)["ok"])
        self.assertTrue(self.book(3)["ok"])
        html = self.client.get("/reservations/new/").content.decode("utf-8")  # When
        table = re.search(r'id="reservation-status">(.*?)</table>', html, re.S).group(1)
        rows = [
            {column: re.sub(r"<[^>]+>", "", text).strip() for column, text in re.findall(r'data-col="(\w+)">(.*?)</td>', row, re.S)}
            for row in re.findall(r"<tr>(.*?)</tr>", table, re.S)
        ]
        seen = [(r["date"], r["total"], r["limit"], r["state"]) for r in rows if r]
        self.assertEqual(seen, [("12-02(수)", "5개", "12개", "정상")])  # Then
