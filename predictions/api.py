from django.db import transaction
from django.db.models import Sum, Count
from django.shortcuts import get_object_or_404

from rest_framework.decorators import (
    api_view,
    permission_classes
)

from rest_framework.permissions import (
    IsAuthenticated,
    AllowAny
)

from rest_framework.response import Response

from matches.models import Match, Ball

from .models import OverPrediction


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_over_prediction(request, match_id):

    if request.user.role != 'fan':

        return Response(
            {'error': 'Only fans can submit predictions.'},
            status=403
        )

    try:

        innings = int(request.data.get('innings'))

        over = int(request.data.get('over'))

    except (TypeError, ValueError):

        return Response(
            {'error': 'Invalid innings or over.'},
            status=400
        )

    bucket = request.data.get('bucket')

    if bucket not in ['0-5', '6-10', '11+']:

        return Response(
            {'error': 'Invalid prediction bucket.'},
            status=400
        )

    with transaction.atomic():

        match = get_object_or_404(
            Match.objects.select_for_update(),
            pk=match_id
        )

        if match.status == 'completed':

            return Response(
                {'error': 'Match already completed.'},
                status=400
            )

        if innings != match.innings:

            return Response(
                {'error': 'Invalid innings.'},
                status=400
            )

        current_over = match.legal_balls // 6

        if over < current_over or over >= match.total_overs:

            return Response(
                {'error': 'Invalid over.'},
                status=400
            )

        if over > current_over + 1:

            return Response(
                {'error': 'Predict only the upcoming over.'},
                status=400
            )

        if Ball.objects.filter(
            match=match,
            cycle=match.cycle,
            innings=innings,
            over=over
        ).exists():

            return Response(
                {'error': 'Predictions are locked.'},
                status=400
            )

        prediction, created = OverPrediction.objects.get_or_create(
            user=request.user,
            match=match,
            cycle=match.cycle,
            innings=innings,
            over=over,
            defaults={'bucket': bucket}
        )

        if not created:

            return Response(
                {'error': 'Prediction already submitted.'},
                status=409
            )

    return Response(
        {
            'id': prediction.id,
            'match_id': match_id,
            'innings': innings,
            'over': over,
            'bucket': bucket,
            'points': 0,
            'is_settled': False
        },
        status=201
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def over_leaderboard(request, match_id):

    match = get_object_or_404(
        Match,
        pk=match_id
    )

    players = OverPrediction.objects.filter(
        match=match,
        is_settled=True
    ).values(
        'user_id',
        'user__name'
    ).annotate(
        points=Sum('points'),
        predictions=Count('id')
    ).order_by(
        '-points',
        'user_id'
    )

    leaderboard = []

    for rank, player in enumerate(players, start=1):

        leaderboard.append({
            'rank': rank,
            'user_id': player['user_id'],
            'name': player['user__name'],
            'points': player['points'],
            'predictions': player['predictions']
        })

    return Response({
        'match_id': match_id,
        'leaderboard': leaderboard
    })