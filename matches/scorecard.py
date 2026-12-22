class CricketScorecard:

    def __init__(self, match):

        self.match = match

        self.balls = list(
            match.balls.filter(cycle=match.cycle).order_by('seq')
        )

    def batting_stats(self, innings):

        players = {}

        for ball in self.balls:

            if ball.innings != innings:
                continue

            name = ball.batsman

            if name not in players:

                players[name] = {
                    'name': name,
                    'runs': 0,
                    'balls': 0,
                    'fours': 0,
                    'sixes': 0,
                    'dismissed': False,
                    'strike_rate': 0
                }

            player = players[name]

            player['runs'] += ball.runs

            if ball.is_legal:
                player['balls'] += 1

            if ball.runs == 4:
                player['fours'] += 1

            if ball.runs == 6:
                player['sixes'] += 1

            if ball.is_wicket:
                player['dismissed'] = True

        for player in players.values():

            if player['balls'] > 0:

                player['strike_rate'] = round(
                    player['runs'] * 100 /
                    player['balls'],
                    2
                )

        return list(players.values())

    def bowling_stats(self, innings):

        players = {}

        for ball in self.balls:

            if ball.innings != innings:
                continue

            name = ball.bowler

            if name not in players:

                players[name] = {
                    'name': name,
                    'balls': 0,
                    'runs': 0,
                    'wickets': 0,
                    'overs': '0.0',
                    'economy': 0
                }

            player = players[name]

            player['runs'] += ball.runs + ball.extras

            if ball.is_legal:
                player['balls'] += 1

            if ball.is_wicket:
                player['wickets'] += 1

        for player in players.values():

            balls = player['balls']

            player['overs'] = (
                f'{balls // 6}.{balls % 6}'
            )

            if balls > 0:

                player['economy'] = round(
                    player['runs'] * 6 / balls,
                    2
                )

        return list(players.values())

    def innings_summary(self, innings):

        balls = [
            ball for ball in self.balls
            if ball.innings == innings
        ]

        runs = sum(
            ball.runs + ball.extras
            for ball in balls
        )

        wickets = sum(
            1 for ball in balls
            if ball.is_wicket
        )

        legal_balls = sum(
            1 for ball in balls
            if ball.is_legal
        )

        extras = sum(
            ball.extras for ball in balls
        )

        team = (
            self.match.team_a
            if innings == 1
            else self.match.team_b
        )

        return {
            'innings': innings,
            'team': team,
            'runs': runs,
            'wickets': wickets,
            'extras': extras,
            'overs': (
                f'{legal_balls // 6}.'
                f'{legal_balls % 6}'
            ),
            'run_rate': round(
                runs * 6 / legal_balls, 2
            ) if legal_balls else 0,

            'batting': self.batting_stats(
                innings
            ),

            'bowling': self.bowling_stats(
                innings
            )
        }

    def generate(self):

        match = self.match

        innings = [
            self.innings_summary(1)
        ]

        if match.innings == 2:

            innings.append(
                self.innings_summary(2)
            )

        return {
            'match_id': match.id,
            'team_a': match.team_a,
            'team_b': match.team_b,
            'venue': match.venue,
            'status': match.status,
            'current_innings': match.innings,
            'batting_team': match.batting_team,
            'runs': match.runs,
            'wickets': match.wickets,
            'overs': match.overs,
            'run_rate': match.run_rate,
            'target': match.target,
            'runs_required': match.runs_required,
            'balls_remaining': match.balls_remaining,
            'required_run_rate': match.required_run_rate,
            'winner': match.winner,
            'result': match.result,
            'innings': innings
        }