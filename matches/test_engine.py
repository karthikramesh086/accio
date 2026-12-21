from unittest.mock import patch

from django.test import TestCase

from accounts.models import User
from matches.models import Match
from matches.simulator import simulate_ball
from predictions.models import Prediction, MatchResult


class AdvancedMatchEngineTests(TestCase):

    def setUp(self):

        self.match = Match.objects.create(
            id='engine-test',
            team_a='India',
            team_b='Australia',
            venue='Mumbai',
            total_overs=1
        )

    def play_ball(self, outcome):

        with patch(
            'matches.simulator.random.choices',
            return_value=[outcome]
        ):

            return simulate_ball(self.match.id)

    def test_innings_switch(self):

        for _ in range(6):
            self.play_ball(1)

        self.match.refresh_from_db()

        self.assertEqual(self.match.innings, 2)

        self.assertEqual(self.match.target, 7)

        self.assertEqual(self.match.runs, 0)

        self.assertEqual(self.match.first_innings_runs, 6)

    def test_successful_chase(self):

        for _ in range(6):
            self.play_ball(1)

        self.play_ball(6)
        self.play_ball(1)

        self.match.refresh_from_db()

        self.assertEqual(
            self.match.status,
            'completed'
        )

        self.assertEqual(
            self.match.winner,
            'Australia'
        )

    def test_first_team_wins(self):

        for _ in range(6):
            self.play_ball(4)

        for _ in range(6):
            self.play_ball(0)

        self.match.refresh_from_db()

        self.assertEqual(
            self.match.winner,
            'India'
        )

    def test_tied_match(self):

        for _ in range(12):
            self.play_ball(1)

        self.match.refresh_from_db()

        self.assertEqual(
            self.match.winner,
            'Tie'
        )

        self.assertEqual(
            self.match.result,
            'Match tied'
        )

    def test_wide_ball(self):

        self.play_ball('WD')

        self.match.refresh_from_db()

        self.assertEqual(self.match.runs, 1)

        self.assertEqual(self.match.legal_balls, 0)

    def test_automatic_prediction_settlement(self):

        user = User.objects.create_user(
            username='enginefan@example.com',
            email='enginefan@example.com',
            name='Engine Fan',
            password='TestPassword123!'
        )

        prediction = Prediction.objects.create(
            user=user,
            match=self.match,
            predicted_team='India'
        )

        for _ in range(6):
            self.play_ball(4)

        for _ in range(6):
            self.play_ball(0)

        prediction.refresh_from_db()

        self.assertTrue(prediction.is_settled)

        self.assertEqual(prediction.points, 100)

        self.assertTrue(
            MatchResult.objects.filter(
                match=self.match,
                winner='India'
            ).exists()
        )

    def test_completed_match_cannot_continue(self):

        for _ in range(12):
            self.play_ball(0)

        self.assertIsNone(
            simulate_ball(self.match.id)
        )

    def test_unique_ball_sequence(self):

        for _ in range(12):
            self.play_ball(1)

        sequences = list(
            self.match.balls.values_list(
                'seq',
                flat=True
            )
        )

        self.assertEqual(
            sequences,
            list(range(1, 13))
        )