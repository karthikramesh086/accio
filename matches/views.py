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

    matches = Match.objects.all().order_by(
        '-created_at'
    )

    return Response(
        MatchSerializer(matches, many=True).data
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def match_detail(request, match_id):

    match = get_object_or_404(
        Match,
        pk=match_id
    )

    return Response(
        MatchSerializer(match).data
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def ball_history(request, match_id):

    match = get_object_or_404(
        Match,
        pk=match_id
    )

    balls = match.balls.all().order_by('seq')

    return Response(
        BallSerializer(balls, many=True).data
    )


def live_score(request):

    return render(
        request,
        'matches/live_score.html'
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def scorecard_api(request, match_id):

    match = get_object_or_404(
        Match,
        pk=match_id
    )

    return Response(
        CricketScorecard(match).generate()
    )


def scorecard_page(request, match_id):

    match = get_object_or_404(
        Match,
        pk=match_id
    )

    return render(
        request,
        'matches/scorecard.html',
        {'match': match}
    )