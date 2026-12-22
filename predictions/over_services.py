from django.db import transaction

from matches.models import Ball
from .models import OverPrediction


BUCKETS = ['0-5', '6-10', '11+']


def get_bucket(runs):

    if runs <= 5:
        return '0-5'

    if runs <= 10:
        return '6-10'

    return '11+'


def calculate_points(predicted, actual):

    difference = abs(
        BUCKETS.index(predicted) -
        BUCKETS.index(actual)
    )

    if difference == 0:
        return 10

    if difference == 1:
        return 3

    return 0


@transaction.atomic
def settle_over_predictions(match_id, innings, over, cycle=1):

    balls = Ball.objects.filter(
        match_id=match_id,
        cycle=cycle,
        innings=innings,
        over=over
    )

    total_runs = sum(
        ball.runs + ball.extras
        for ball in balls
    )

    actual_bucket = get_bucket(total_runs)

    predictions = OverPrediction.objects.select_for_update().filter(
        match_id=match_id,
        cycle=cycle,
        innings=innings,
        over=over,
        is_settled=False
    )

    for prediction in predictions:

        prediction.actual_runs = total_runs

        prediction.points = calculate_points(
            prediction.bucket,
            actual_bucket
        )

        prediction.is_settled = True

        prediction.save(
            update_fields=[
                'actual_runs',
                'points',
                'is_settled'
            ]
        )

    return total_runs
