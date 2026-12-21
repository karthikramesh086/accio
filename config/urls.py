from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

from matches.views import live_score, match_list


def health(request):
    return JsonResponse({'status': 'ok'})


urlpatterns = [
    path('', live_score, name='home'),

    path('admin/', admin.site.urls),

    path('api/health', health, name='health'),

    path('api/auth/', include('accounts.urls')),

    path('api/matches', match_list),

    path('api/matches/', include('matches.urls')),

    path('chat/', include('fanchat.urls')),

    path('predictions/', include('predictions.urls')),

    path('analytics/', include('ai_features.urls')),
]