"""문제 3 재현 테스트: 받으면 안 되는 픽업 예약(harness/CONTRACT-3.md). 고치기 전에는 실패가 정상이다."""

from reservations.models import Reservation
from reservations.tests.flow import saved_counts
from reservations.tests.test_3_features import DONE, MSG_OVER, PickupTestCase

MSG_CLOSED = "선택한 날(월요일)은 본점 휴무일입니다."


class ClosedWeekdayTests(PickupTestCase):
    # 기능: 휴무 요일에는 거절하고, 휴무가 아닌 요일에는 받는다 (C1) · F-PICKUP-008 · T-PICKUP-008-REG-001
    def test_c1_closed_weekday(self):
        # Given · When · Then: 월요일(휴무)은 거절 · 저장 0건, 일요일은 접수
        self.assert_rows([(2, "2026-12-07", "11:00", MSG_CLOSED), (2, "2026-12-06", "11:00", DONE)])


class DailyLimitTests(PickupTestCase):
    # 기능: 하루 한도는 시각이 달라도 그날 합계로 센다 (C2) · F-PICKUP-009 · T-PICKUP-009-REG-001
    def test_c2_daily_limit_counts_whole_day(self):
        self.limit(12)
        rows = [
            ("2026-12-02", 3, MSG_OVER),
            ("2026-12-02", 2, DONE),
            ("2026-12-03", 10, DONE),  # 먼저 있던 10개가 다른 날이면 세지 않는다
        ]
        for prior_date, quantity, expected in rows:
            with self.subTest(prior_date=prior_date, quantity=quantity):
                Reservation.objects.all().delete()  # Given: prior_date 11:00에 10개
                self.assertTrue(self.book(10, prior_date, "11:00")["ok"])
                before = saved_counts()
                result = self.book(quantity, "2026-12-02", "12:00")  # When
                self.assert_result(result, expected, before)  # Then
