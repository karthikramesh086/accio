from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from matches.models import Match

from .models import Prediction
from .services import settle_predictions


class PredictionTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='fan@example.com',
            email='fan@example.com',
            name='Cricket Fan',
            password='SecureFan@12345'
        )

        self.match = Match.objects.create(
            id='prediction-test',
            team_a='India',
            team_b='England',
            venue='Mumbai',
            status='upcoming'
        )

        self.client.force_login(self.user)

        self.url = reverse(
            'predict_match',
            args=[self.match.id]
        )

    def test_create_prediction(self):

        self.client.post(
            self.url,
            {'team': 'India'}
        )

        self.assertEqual(
            Prediction.objects.count(),
            1
        )

    def test_duplicate_prediction(self):

        self.client.post(
            self.url,
            {'team': 'India'}
        )

        self.client.post(
            self.url,
            {'team': 'England'}
        )

        self.assertEqual(
            Prediction.objects.count(),
            1
        )

        self.assertEqual(
            Prediction.objects.first().predicted_team,
            'India'
        )

    def test_invalid_team(self):

        self.client.post(
            self.url,
            {'team': 'Australia'}
        )

        self.assertEqual(
            Prediction.objects.count(),
            0
        )

    def test_live_match_prediction_closed(self):

        self.match.status = 'live'
        self.match.save()

        self.client.post(
            self.url,
            {'team': 'India'}
        )

        self.assertEqual(
            Prediction.objects.count(),
            0
        )

    def test_correct_prediction_points(self):

        prediction = Prediction.objects.create(
            user=self.user,
            match=self.match,
            predicted_team='India'
        )

        self.match.status = 'completed'
        self.match.save()

        settle_predictions(
            self.match.id,
            'India'
        )

        prediction.refresh_from_db()

        self.assertEqual(
            prediction.points,
            100
        )

        self.assertTrue(
            prediction.is_settled
        )

    def test_incorrect_prediction_points(self):

        prediction = Prediction.objects.create(
            user=self.user,
            match=self.match,
            predicted_team='England'
        )

        self.match.status = 'completed'
        self.match.save()

        settle_predictions(
            self.match.id,
            'India'
        )

        prediction.refresh_from_db()

        self.assertEqual(
            prediction.points,
            0
        )

        self.assertTrue(
            prediction.is_settled
        )

    def test_duplicate_settlement(self):

        self.match.status = 'completed'
        self.match.save()

        settle_predictions(
            self.match.id,
            'India'
        )

        with self.assertRaises(ValueError):

            settle_predictions(
                self.match.id,
                'India'
            )

    def test_guest_prediction_blocked(self):

        self.client.logout()

        response = self.client.get(
            self.url
        )

        self.assertEqual(
            response.status_code,
            302
        )

    def test_leaderboard(self):

        response = self.client.get(
            reverse('leaderboard')
        )

        self.assertEqual(
            response.status_code,
            200
        )