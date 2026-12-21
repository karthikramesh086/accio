from django.urls import path
from .consumers import ChatConsumer


websocket_urlpatterns = [

    path(
        'ws/chat/<slug:match_id>/',
        ChatConsumer.as_asgi()
    ),

]