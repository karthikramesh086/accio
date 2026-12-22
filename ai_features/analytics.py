from matches.models import Match


class CricketAnalytics:

    def __init__(self, match):

        self.match = match

        self.balls = list(
            match.balls.filter(
                cycle=match.cycle,
                innings=match.innings
            ).order_by('seq')
        )

        self.total_balls = match.total_overs * 6

        self.remaining_balls = max(
            0,
            self.total_balls - match.legal_balls
        )


    def score_projection(self):

        if self.match.status == 'completed':
            return self.match.runs

        if self.match.legal_balls == 0:
            return None

        if self.match.wickets >= 10:
            return self.match.runs

        runs_per_ball = (
            self.match.runs /
            self.match.legal_balls
        )

        projected = (
            self.match.runs +
            runs_per_ball * self.remaining_balls
        )

        return round(projected)


    def batting_analysis(self):

        legal_balls = [
            ball for ball in self.balls
            if ball.is_legal
        ]

        fours = sum(
            1 for ball in self.balls
            if ball.runs == 4
        )

        sixes = sum(
            1 for ball in self.balls
            if ball.runs == 6
        )

        dot_balls = sum(
            1 for ball in legal_balls
            if ball.runs == 0 and ball.extras == 0
        )

        boundary_runs = fours * 4 + sixes * 6

        dot_percentage = (
            dot_balls / len(legal_balls) * 100
            if legal_balls else 0
        )

        return {

            'fours': fours,

            'sixes': sixes,

            'dot_balls': dot_balls,

            'boundary_runs': boundary_runs,

            'dot_ball_percentage': round(
                dot_percentage, 2
            ),

            'wickets_remaining': max(
                0, 10 - self.match.wickets
            ),

            'balls_remaining': self.remaining_balls

        }


    def momentum_analysis(self):

        recent_balls = []

        legal_count = 0

        for ball in reversed(self.balls):

            recent_balls.append(ball)

            if ball.is_legal:
                legal_count += 1

            if legal_count >= 12:
                break

        runs = sum(
            ball.runs + ball.extras
            for ball in recent_balls
        )

        wickets = sum(
            1 for ball in recent_balls
            if ball.is_wicket
        )

        recent_rate = (
            runs * 6 / legal_count
            if legal_count else 0
        )

        if not recent_balls:

            momentum = 'Waiting for match data'

        elif wickets >= 2:

            momentum = 'Bowling side dominant'

        elif recent_rate >= 10 and wickets == 0:

            momentum = 'Strong batting momentum'

        elif recent_rate >= 7:

            momentum = 'Positive batting momentum'

        elif recent_rate < 5:

            momentum = 'Bowling side in control'

        else:

            momentum = 'Balanced contest'

        return {

            'recent_runs': runs,

            'recent_wickets': wickets,

            'recent_legal_balls': legal_count,

            'recent_run_rate': round(
                recent_rate, 2
            ),

            'momentum': momentum

        }


    def win_probability(self):

        match = self.match

        result = getattr(match, 'prediction_result', None)

        winner = match.winner or (
            result.winner if result and match.cycle == 1 else ''
        )

        if winner == 'Tie':
            return {
                'team_a': 50,
                'team_b': 50,
                'method': 'Match tied'
            }

        if winner in [match.team_a, match.team_b]:

            probability = 100 if winner == match.team_a else 0

            return {
                'team_a': probability,
                'team_b': 100 - probability,
                'method': 'Final match result'
            }

        if match.status == 'completed':

            return {
                'team_a': None,
                'team_b': None,
                'method': 'Awaiting match result'
            }

        if match.innings == 2:

            required = match.runs_required
            remaining = match.balls_remaining

            if required == 0:
                chance = 100

            elif remaining == 0 or match.wickets >= 10:
                chance = 0

            else:

                required_rate = required * 6 / remaining

                current_rate = (
                    match.run_rate
                    if match.legal_balls >= 6
                    else 7.0
                )

                pressure = required_rate - current_rate

                chance = 50 - pressure * 5 - match.wickets * 2

                chance = round(
                    max(1, min(99, chance)),
                    1
                )

            return {
                'team_a': round(100 - chance, 1),
                'team_b': chance,
                'method': 'Experimental chase heuristic'
            }

        if match.legal_balls == 0:

            return {
                'team_a': 50,
                'team_b': 50,
                'method': 'Neutral starting estimate'
            }

        progress = min(
            1,
            match.legal_balls / max(1, self.total_balls)
        )

        estimate = 50 + (
            (match.run_rate - 7) * 4
            - match.wickets * 3
        ) * progress

        probability = round(
            max(5, min(95, estimate)),
            1
        )

        return {
            'team_a': probability,
            'team_b': round(100 - probability, 1),
            'method': 'Experimental first-innings heuristic'
        }


    def intelligent_commentary(self):

        if not self.balls:

            return 'Waiting for the first delivery.'

        ball = self.balls[-1]

        if ball.is_wicket:

            return (
                'Major breakthrough! '
                'The bowling side has taken a wicket.'
            )

        if ball.runs == 6:

            return (
                'Maximum! A powerful six increases '
                'the batting momentum.'
            )

        if ball.runs == 4:

            return (
                'Excellent boundary! '
                'Four valuable runs added.'
            )

        if ball.extras > 0:

            return (
                'Extra runs conceded. '
                'The bowling side needs more discipline.'
            )

        if ball.runs == 0:

            return (
                'Dot ball. The bowling side '
                'builds pressure.'
            )

        return (
            f'{ball.runs} run(s) scored. '
            'The batting side keeps the scoreboard moving.'
        )


    def match_insights(self):

        insights = []

        match = self.match

        batting = self.batting_analysis()

        if match.legal_balls == 0:

            return [
                'Waiting for sufficient match data.'
            ]

        if match.run_rate >= 10:

            insights.append(
                'The batting side is scoring aggressively.'
            )

        elif match.run_rate < 5:

            insights.append(
                'The bowling side is restricting the scoring rate.'
            )

        if match.wickets >= 5:

            insights.append(
                'The batting side has lost several wickets.'
            )

        if batting['dot_ball_percentage'] >= 40:

            insights.append(
                'A high dot-ball percentage is creating pressure.'
            )

        if batting['boundary_runs'] > match.runs / 2:

            insights.append(
                'Boundaries are contributing heavily to the total.'
            )

        projected = self.score_projection()

        if projected is not None:

            insights.append(
                f'Estimated innings total: {projected} runs.'
            )

        if not insights:

            insights.append(
                'The match is progressing steadily.'
            )

        return insights


    def generate_report(self):

        return {

            'match_id': self.match.id,

            'team_a': self.match.team_a,

            'team_b': self.match.team_b,

            'status': self.match.status,

            'runs': self.match.runs,

            'wickets': self.match.wickets,

            'overs': self.match.overs,

            'run_rate': self.match.run_rate,

            'projected_score': self.score_projection(),

            'batting': self.batting_analysis(),

            'momentum': self.momentum_analysis(),

            'win_probability': self.win_probability(),

            'intelligent_commentary':
                self.intelligent_commentary(),

            'insights': self.match_insights()

        }