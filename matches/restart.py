from django.db import transaction

from matches.models import Match


@transaction.atomic
def restart_match(match_id):

    match = Match.objects.select_for_update().get(
        pk=match_id
    )

    if match.status != 'completed':
        return match

    match.cycle += 1

    match.innings = 1
    match.runs = 0
    match.wickets = 0
    match.legal_balls = 0

    match.first_innings_runs = 0
    match.first_innings_wickets = 0
    match.first_innings_balls = 0

    match.target = 0
    match.winner = ''
    match.result = ''

    match.striker = 1
    match.non_striker = 2
    match.next_batter = 3

    match.engine_version = 2
    match.status = 'upcoming'

    match.save()

    return match
