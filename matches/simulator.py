import random

from django.db import transaction
from django.db.models import Max

from .models import Match, Ball
from predictions.services import settle_predictions


def finish_match(match):

    match.status = 'completed'

    if match.runs >= match.target:

        match.winner = match.team_b

        remaining = 10 - match.wickets

        match.result = (
            f'{match.team_b} won by '
            f'{remaining} wickets'
        )

    elif match.runs == match.first_innings_runs:

        match.winner = 'Tie'
        match.result = 'Match tied'

    else:

        match.winner = match.team_a

        difference = (
            match.first_innings_runs - match.runs
        )

        match.result = (
            f'{match.team_a} won by '
            f'{difference} runs'
        )

    match.save()

    if match.cycle == 1:
        settle_predictions(match.id, match.winner)


@transaction.atomic
def simulate_ball(match_id):

    match = Match.objects.select_for_update().get(
        pk=match_id
    )

    if match.status == 'completed':
        return None

    if match.status == 'upcoming':

        match.status = 'live'
        match.engine_version = 2

    innings = match.innings

    batting_team = match.batting_team
    bowling_team = match.bowling_team

    over = match.legal_balls // 6

    ball_number = (
        match.legal_balls % 6
    ) + 1

    batsman = (
        f'{batting_team} Batter {match.striker}'
    )

    bowler_number = (over % 5) + 1

    bowler = (
        f'{bowling_team} Bowler {bowler_number}'
    )

    outcome = random.choices(
        [0, 1, 2, 3, 4, 6, 'W', 'WD'],
        weights=[25, 30, 12, 3, 15, 7, 5, 3],
        k=1
    )[0]

    runs = 0
    extras = 0

    is_wicket = False
    is_legal = True

    if outcome == 'W':

        is_wicket = True

        match.wickets += 1

        commentary = f'WICKET! {batsman} is out.'

        if match.wickets < 10:

            match.striker = match.next_batter

            match.next_batter += 1

    elif outcome == 'WD':

        extras = 1
        is_legal = False

        commentary = (
            f'Wide ball from {bowler}.'
        )

    else:

        runs = outcome

        if runs == 6:
            commentary = f'SIX! Brilliant shot by {batsman}.'

        elif runs == 4:
            commentary = f'FOUR! Boundary from {batsman}.'

        elif runs == 0:
            commentary = f'Dot ball from {bowler}.'

        else:
            commentary = f'{batsman} scores {runs} run(s).'

        if runs % 2 == 1:

            match.striker, match.non_striker = (
                match.non_striker,
                match.striker
            )

    match.runs += runs + extras

    if is_legal:

        match.legal_balls += 1

        if match.legal_balls % 6 == 0:

            match.striker, match.non_striker = (
                match.non_striker,
                match.striker
            )

    last_seq = match.balls.aggregate(
        maximum=Max('seq')
    )['maximum'] or 0

    ball = Ball.objects.create(
        match=match,
        seq=last_seq + 1,
        cycle=match.cycle,
        innings=innings,
        over=over,
        ball_number=ball_number,
        runs=runs,
        extras=extras,
        is_wicket=is_wicket,
        is_legal=is_legal,
        batsman=batsman,
        bowler=bowler,
        commentary=commentary
    )

    innings_finished = (
        match.legal_balls >= match.total_overs * 6
        or match.wickets >= 10
    )

    if match.engine_version == 1:

        if innings_finished:
            match.status = 'completed'

        match.save()

        return ball

    if match.innings == 1 and innings_finished:

        match.first_innings_runs = match.runs
        match.first_innings_wickets = match.wickets
        match.first_innings_balls = match.legal_balls

        match.target = match.runs + 1

        match.innings = 2

        match.runs = 0
        match.wickets = 0
        match.legal_balls = 0

        match.striker = 1
        match.non_striker = 2
        match.next_batter = 3

        match.save()

    elif match.innings == 2:

        if match.runs >= match.target or innings_finished:

            finish_match(match)

        else:

            match.save()

    else:

        match.save()

    return ball