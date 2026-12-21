from django.test import TestCase
from django.urls import reverse

from matches.models import Match

from predictions.models import MatchResult

from .analytics import CricketAnalytics


class CricketAnalyticsTests(TestCase):

    def setUp(self):

        self.match = Match.objects.create(

            id='analytics-test',

            team_a='India',

            team_b='Australia',

            venue='Mumbai',

            total_overs=20,

            runs=80,

            wickets=2,

            legal_balls=60,

            status='live'

        )


    def test_score_projection(self):

        engine = CricketAnalytics(self.match)

        self.assertEqual(
            engine.score_projection(),
            160
        )


    def test_remaining_balls(self):

        engine = CricketAnalytics(self.match)

        self.assertEqual(
            engine.remaining_balls,
            60
        )


    def test_probability_total(self):

        engine = CricketAnalytics(self.match)

        result = engine.win_probability()

        self.assertAlmostEqual(
            result['team_a'] + result['team_b'],
            100
        )


    def test_batting_analysis(self):

        engine = CricketAnalytics(self.match)

        result = engine.batting_analysis()

        self.assertEqual(
            result['wickets_remaining'],
            8
        )


    def test_upcoming_match(self):

        self.match.runs = 0

        self.match.wickets = 0

        self.match.legal_balls = 0

        self.match.status = 'upcoming'

        engine = CricketAnalytics(self.match)

        self.assertIsNone(
            engine.score_projection()
        )

        self.assertEqual(
            engine.win_probability()['team_a'],
            50
        )


    def test_completed_projection(self):

        self.match.status = 'completed'

        engine = CricketAnalytics(self.match)

        self.assertEqual(
            engine.score_projection(),
            80
        )


    def test_declared_result(self):

        self.match.status = 'completed'

        self.match.save()

        MatchResult.objects.create(
            match=self.match,
            winner='India'
        )

        engine = CricketAnalytics(self.match)

        result = engine.win_probability()

        self.assertEqual(
            result['team_a'],
            100
        )

        self.assertEqual(
            result['team_b'],
            0
        )


    def test_analytics_api(self):

        response = self.client.get(
            reverse(
                'analytics_api',
                args=[self.match.id]
            )
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()['projected_score'],
            160
        )


    def test_analytics_dashboard(self):

        response = self.client.get(
            reverse(
                'analytics_dashboard',
                args=[self.match.id]
            )
        )

        self.assertEqual(
            response.status_code,
            200
        )


    def test_invalid_match(self):

        response = self.client.get(
            reverse(
                'analytics_api',
                args=['invalid-match']
            )
        )

        self.assertEqual(
            response.status_code,
            404
        )