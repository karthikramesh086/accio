from django.urls import path
from . import views


urlpatterns = [

    path(
        'leaderboard/',
        views.leaderboard,
        name='leaderboard'
    ),

    path(
        'history/',
        views.prediction_history,
        name='prediction_history'
    ),

    path(
        '<slug:match_id>/',
        views.predict_match,
        name='predict_match'
    ),

]