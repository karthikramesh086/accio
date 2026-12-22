from unittest.mock import patch

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from matches.models import Match, Ball


class SimulationAPITests(APITestCase):

    def setUp(self):

        User = get_user_model()

        self.fan = User.objects.create_user(
            username='testfan',
            email='fan@example.com',
            password='TestPassword123!',
            role='fan'
        )

        self.admin = User.objects.create_user(
            username='testadmin',
            email='admin@example.com',
            password='TestPassword123!',
            role='admin'
        )

        self.match = Match.objects.create(
            id='api-test',
            team_a='India',
            team_b='Australia',
            venue='Mumbai',
            total_overs=20
        )

        self.url = '/api/matches/api-test/simulate'

    def test_anonymous_user_blocked(self):

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 401)

    def test_fan_blocked(self):

        self.client.force_authenticate(user=self.fan)

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 403)

        self.assertEqual(
            Ball.objects.filter(match=self.match).count(),
            0
        )

    @patch('matches.simulation_api.broadcast_ball')
    def test_admin_can_simulate(self, broadcast):

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            Ball.objects.filter(match=self.match).count(),
            1
        )

        broadcast.assert_called_once()

    def test_completed_match_blocked(self):

        self.match.status = 'completed'
        self.match.save()

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 409)

    def test_demo_match_protected(self):

        Match.objects.create(
            id='demo',
            team_a='India',
            team_b='Australia',
            venue='Mumbai'
        )

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            '/api/matches/demo/simulate'
        )

        self.assertEqual(response.status_code, 409)

    def test_unknown_match(self):

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            '/api/matches/unknown/simulate'
        )

        self.assertEqual(response.status_code, 404)
