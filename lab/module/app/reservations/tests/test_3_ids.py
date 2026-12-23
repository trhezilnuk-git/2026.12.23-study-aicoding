"""기능 매핑의 ID와 reservations 테스트가 맞는지 본다."""

from django.test import SimpleTestCase

from catalog.tests import ids


class ReservationFeatureIdTests(SimpleTestCase):
    def test_map_matches_reservation_tests(self):
        self.assertEqual(ids.problems("reservations"), [])
