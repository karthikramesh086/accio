from django.urls import path

from .consumers import MatchConsumer


websocket_urlpatterns = [

    path(
        'ws',
        MatchConsumer.as_asgi()
    ),

    path(
        'ws/',
        MatchConsumer.as_asgi()
    ),

    path(
        'ws/matches/<slug:match_id>/',
        MatchConsumer.as_asgi()
    ),

]