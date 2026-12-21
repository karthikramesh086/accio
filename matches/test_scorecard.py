from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from matches.models import Match
from matches.simulator import simulate_ball
from matches.scorecard import CricketScorecard


class ScorecardTests(TestCase):

    def setUp(self):

        self.match = Match.objects.create(
            id='scorecard-test',
            team_a='India',
            team_b='Australia',
            venue='Mumbai',
            total_overs=1
        )

    def play(self, outcome):

        with patch(
            'matches.simulator.random.choices',
            return_value=[outcome]
        ):

            return simulate_ball(self.match.id)

    def test_batting_statistics(self):

        self.play(4)
        self.play(6)

        self.match.refresh_from_db()

        stats = CricketScorecard(
            self.match
        ).batting_stats(1)

        self.assertEqual(stats[0]['runs'], 10)

        self.assertEqual(stats[0]['balls'], 2)

        self.assertEqual(stats[0]['fours'], 1)

        self.assertEqual(stats[0]['sixes'], 1)

        self.assertEqual(
            stats[0]['strike_rate'],
            500
        )

    def test_bowling_statistics(self):

        self.play(4)
        self.play('W')

        self.match.refresh_from_db()

        stats = CricketScorecard(
            self.match
        ).bowling_stats(1)

        self.assertEqual(stats[0]['runs'], 4)

        self.assertEqual(stats[0]['wickets'], 1)

        self.assertEqual(stats[0]['balls'], 2)

    def test_wide_ball_statistics(self):

        self.play('WD')

        self.match.refresh_from_db()

        summary = CricketScorecard(
            self.match
        ).innings_summary(1)

        self.assertEqual(summary['runs'], 1)

        self.assertEqual(summary['extras'], 1)

        self.assertEqual(summary['overs'], '0.0')

    def test_two_innings_scorecard(self):

        for _ in range(6):
            self.play(4)

        for _ in range(6):
            self.play(0)

        self.match.refresh_from_db()

        data = CricketScorecard(
            self.match
        ).generate()

        self.assertEqual(
            len(data['innings']),
            2
        )

        self.assertEqual(
            data['innings'][0]['runs'],
            24
        )

        self.assertEqual(
            data['innings'][1]['runs'],
            0
        )

        self.assertEqual(
            data['winner'],
            'India'
        )

    def test_scorecard_api(self):

        response = self.client.get(
            reverse(
                'scorecard_api',
                args=[self.match.id]
            )
        )

        self.assertEqual(
            response.status_code,
            200
        )

    def test_scorecard_page(self):

        response = self.client.get(
            reverse(
                'scorecard_page',
                args=[self.match.id]
            )
        )

        self.assertEqual(
            response.status_code,
            200
        )