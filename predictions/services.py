from django.db import transaction

from matches.models import Match
from .models import Prediction, MatchResult


POINTS_PER_WIN = 100


@transaction.atomic
def settle_predictions(match_id, winner):

    match = Match.objects.select_for_update().get(
        pk=match_id
    )

    if match.status != 'completed':
        raise ValueError(
            'Match must be completed first.'
        )

    if winner not in [match.team_a, match.team_b, 'Tie']:
        raise ValueError(
            'Invalid match winner.'
        )

    if MatchResult.objects.filter(match=match).exists():
        raise ValueError(
            'This match is already settled.'
        )

    if match.engine_version == 2 and match.winner != winner:
        raise ValueError(
            'Winner must match the automatic result.'
        )

    MatchResult.objects.create(
        match=match,
        winner=winner
    )

    predictions = Prediction.objects.filter(
        match=match,
        is_settled=False
    )

    if winner == 'Tie':

        tied = predictions.update(
            points=0,
            is_settled=True
        )

        return {
            'correct': 0,
            'incorrect': 0,
            'tied': tied,
            'points_awarded': 0
        }

    correct = predictions.filter(
        predicted_team=winner
    ).update(
        points=POINTS_PER_WIN,
        is_settled=True
    )

    incorrect = predictions.exclude(
        predicted_team=winner
    ).update(
        points=0,
        is_settled=True
    )

    return {
        'correct': correct,
        'incorrect': incorrect,
        'points_awarded': correct * POINTS_PER_WIN
    }