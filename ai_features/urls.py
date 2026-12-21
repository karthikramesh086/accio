from django.urls import path

from . import views


urlpatterns = [

    path(
        'api/<slug:match_id>/',
        views.analytics_api,
        name='analytics_api'
    ),

    path(
        '<slug:match_id>/',
        views.analytics_dashboard,
        name='analytics_dashboard'
    ),

]