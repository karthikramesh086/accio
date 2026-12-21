from django.shortcuts import render, get_object_or_404

from rest_framework.decorators import (
    api_view,
    permission_classes
)

from rest_framework.permissions import AllowAny

from rest_framework.response import Response

from matches.models import Match

from .analytics import CricketAnalytics


@api_view(['GET'])
@permission_classes([AllowAny])
def analytics_api(request, match_id):

    match = get_object_or_404(
        Match,
        pk=match_id
    )

    engine = CricketAnalytics(match)

    report = engine.generate_report()

    return Response(report)


def analytics_dashboard(request, match_id):

    match = get_object_or_404(
        Match,
        pk=match_id
    )

    return render(
        request,
        'ai_features/analytics.html',
        {
            'match': match
        }
    )