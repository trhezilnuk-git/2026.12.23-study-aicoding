"""기능 매핑의 ID와 catalog 테스트가 맞는지 본다."""

from django.test import SimpleTestCase

from catalog.tests import ids


class CatalogFeatureIdTests(SimpleTestCase):
    def test_map_matches_catalog_tests(self):
        self.assertEqual(ids.problems("catalog"), [])
