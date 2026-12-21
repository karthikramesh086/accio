from django.test import SimpleTestCase

from .over_services import get_bucket, calculate_points


class OverPredictionTests(SimpleTestCase):

    def test_low_bucket(self):
        self.assertEqual(get_bucket(5), '0-5')

    def test_middle_bucket(self):
        self.assertEqual(get_bucket(10), '6-10')

    def test_high_bucket(self):
        self.assertEqual(get_bucket(11), '11+')

    def test_correct_prediction(self):
        self.assertEqual(
            calculate_points('0-5', '0-5'),
            10
        )

    def test_adjacent_prediction(self):
        self.assertEqual(
            calculate_points('0-5', '6-10'),
            3
        )

    def test_incorrect_prediction(self):
        self.assertEqual(
            calculate_points('0-5', '11+'),
            0
        )

    def test_reverse_adjacent_prediction(self):
        self.assertEqual(
            calculate_points('11+', '6-10'),
            3
        )