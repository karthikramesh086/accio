from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from matches.models import Match
from matches.serializers import MatchSerializer, BallSerializer
from .gemini_service import ask_match


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def ask_match_api(request, match_id):

    match = get_object_or_404(Match, pk=match_id)
    question = request.data.get('question', '')

    if not isinstance(question, str):
        return Response({'error': 'Invalid question'}, status=400)

    question = question.strip()

    if not question or len(question) > 500:
        return Response(
            {'error': 'Question must contain 1 to 500 characters'},
            status=400
        )

    balls = list(match.balls.filter(cycle=match.cycle).order_by('-seq')[:120])

    match_data = {
        'match': MatchSerializer(match).data,
        'recent_balls': BallSerializer(
            list(reversed(balls)), many=True
        ).data
    }

    return Response({
        'answer': ask_match(question, match_data)
    })
