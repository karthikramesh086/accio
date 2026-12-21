from django.shortcuts import render, get_object_or_404

from rest_framework.decorators import (
    api_view,
    permission_classes
)

from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import Match
from .serializers import MatchSerializer, BallSerializer
from .scorecard import CricketScorecard


@api_view(['GET'])
@permission_classes([AllowAny])
def match_list(request):

    matches = Match.objects.all().order_by('-created_at')

    return Response(
        MatchSerializer(matches, many=True).data
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def match_detail(request, match_id):

    match = get_object_or_404(Match, pk=match_id)

    return Response(
        MatchSerializer(match).data
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def ball_history(request, match_id):

    match = get_object_or_404(Match, pk=match_id)

    try:
        since = int(request.query_params.get('since', 0))

        if since < 0:
            raise ValueError

    except ValueError:

        return Response(
            {'error': 'since must be a non-negative integer'},
            status=400
        )

    balls = match.balls.filter(
        seq__gt=since
    ).order_by('seq')

    data = BallSerializer(balls, many=True).data

    # Preserve compatibility with the existing dashboard.
    if 'since' not in request.query_params:
        return Response(data)

    return Response({
        'balls': data
    })


def live_score(request):

    return render(
        request,
        'matches/live_score.html'
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def scorecard_api(request, match_id):

    match = get_object_or_404(Match, pk=match_id)

    return Response(
        CricketScorecard(match).generate()
    )


def scorecard_page(request, match_id):

    match = get_object_or_404(Match, pk=match_id)

    return render(
        request,
        'matches/scorecard.html',
        {'match': match}
    )