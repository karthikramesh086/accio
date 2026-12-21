from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Sum, Count

from accounts.models import User
from matches.models import Match

from .models import Prediction


@login_required(login_url='login_page')
def predict_match(request, match_id):

    match = get_object_or_404(
        Match,
        pk=match_id
    )

    if request.method == 'POST':

        with transaction.atomic():

            match = Match.objects.select_for_update().get(
                pk=match_id
            )

            if match.status != 'upcoming':

                messages.error(
                    request,
                    'Predictions are closed.'
                )

                return redirect(
                    'predict_match',
                    match_id=match_id
                )

            team = request.POST.get('team')

            if team not in [match.team_a, match.team_b]:

                messages.error(
                    request,
                    'Invalid team selection.'
                )

                return redirect(
                    'predict_match',
                    match_id=match_id
                )

            prediction, created = (
                Prediction.objects.get_or_create(
                    user=request.user,
                    match=match,
                    defaults={
                        'predicted_team': team
                    }
                )
            )

            if created:

                messages.success(
                    request,
                    'Prediction submitted successfully!'
                )

            else:

                messages.error(
                    request,
                    'You have already predicted this match.'
                )

        return redirect(
            'predict_match',
            match_id=match_id
        )

    existing = Prediction.objects.filter(
        user=request.user,
        match=match
    ).first()

    return render(
        request,
        'predictions/predict.html',
        {
            'match': match,
            'prediction': existing
        }
    )


def leaderboard(request):

    users = User.objects.filter(
        predictions__is_settled=True
    ).annotate(

        total_points=Sum(
            'predictions__points'
        ),

        total_predictions=Count(
            'predictions'
        )

    ).order_by(
        '-total_points',
        'id'
    )

    return render(
        request,
        'predictions/leaderboard.html',
        {
            'players': users
        }
    )


@login_required(login_url='login_page')
def prediction_history(request):

    predictions = Prediction.objects.filter(
        user=request.user
    ).select_related('match')

    total_points = predictions.aggregate(
        total=Sum('points')
    )['total'] or 0

    return render(
        request,
        'predictions/history.html',
        {
            'predictions': predictions,
            'total_points': total_points
        }
    )