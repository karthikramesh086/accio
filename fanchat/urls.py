from django.urls import path
from . import views


urlpatterns = [

    path(
        '<slug:match_id>/',
        views.chat_room,
        name='chat_room'
    ),

]