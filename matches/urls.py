from .simulation_api import simulate_match_api
from django.urls import path

from . import views

from predictions.api import (
    create_over_prediction,
    over_leaderboard
)

from ai_features.api import ask_match_api
from fanchat.api import chat_api


urlpatterns = [
    path('<str:match_id>/simulate', simulate_match_api),

    path('', views.match_list, name='match_list'),

    path('live/', views.live_score, name='live_score'),

    path(
        '<str:match_id>/scorecard/',
        views.scorecard_page,
        name='scorecard_page'
    ),

    path(
        '<str:match_id>/scorecard/data/',
        views.scorecard_api,
        name='scorecard_api'
    ),

    path(
        '<str:match_id>/balls',
        views.ball_history,
        name='ball_history'
    ),

    path(
        '<str:match_id>/predictions',
        create_over_prediction,
        name='create_over_prediction'
    ),

    path(
        '<str:match_id>/leaderboard',
        over_leaderboard,
        name='over_leaderboard'
    ),

    path(
        '<str:match_id>/ask',
        ask_match_api,
        name='ask_match'
    ),

    path(
        '<str:match_id>/chat',
        chat_api,
        name='chat_api'
    ),

    path(
        '<str:match_id>',
        views.match_detail,
        name='match_detail'
    ),
]