from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Match
from .simulator import simulate_ball
from .broadcast import broadcast_ball
from .serializers import BallSerializer


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def simulate_match_api(request, match_id):

    if request.user.role != 'admin':
        return Response(
            {'error': 'Admin access required.'},
            status=403
        )

    match = get_object_or_404(Match, pk=match_id)

    if match.id == 'demo':
        return Response(
            {'error': 'Demo match is managed by the automatic simulator.'},
            status=409
        )

    if match.status == 'completed':
        return Response(
            {'error': 'Match is already completed.'},
            status=409
        )

    ball = simulate_ball(match.id)

    if ball is None:
        return Response(
            {'error': 'No delivery generated.'},
            status=409
        )

    broadcast_ball(ball)

    return Response({
        'status': 'ok',
        'ball': BallSerializer(ball).data
    })
